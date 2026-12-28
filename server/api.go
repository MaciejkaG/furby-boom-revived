package main

import (
	"encoding/base64"
	"encoding/json"
	"fmt"
	"io"
	"io/fs"
	"log"
	"net/http"
	"regexp"
	"strings"
	"time"
)

const maxBody = 1 << 20

// The game reads dates with a format that wants the fraction and the Z.
const dateFormat = "2006-01-02T15:04:05.000Z"

type server struct {
	content        *content
	countryHeader  string
	defaultCountry string
	obb            fs.FS // nil when no Android files are served
	now            func() time.Time
}

func (s *server) routes() http.Handler {
	api := http.NewServeMux()
	// {game} is the server-side game version (1), {osver} the major OS version.
	api.HandleFunc("POST /api/v1/time", s.time)
	api.HandleFunc("POST /api/v1/gameconfig/{game}/{os}/{osver}/gameconfig/{name}", s.gameConfig)
	api.HandleFunc("POST /api/v1/products/{game}/{store}/{os}/{osver}", s.products)
	api.HandleFunc("POST /api/v1/validateproduct/{game}/{store}/{os}/{osver}/{sandbox}", s.validateProduct)
	api.HandleFunc("POST /api/v1/message/get/{game}/{os}/{osver}", s.furMail)
	api.HandleFunc("POST /api/v1/gamedata/{game}/{os}/{osver}/{container}/{file}", s.gameData)
	api.HandleFunc("POST /api/v1/telemetry/{game}", s.telemetry)

	mux := http.NewServeMux()
	mux.Handle("/api/", api)                                               // furbyserver and furbystaging
	mux.Handle("/FurbyServer/api/", http.StripPrefix("/FurbyServer", api)) // kepler
	mux.HandleFunc("GET /{$}", s.country)                                  // furbymobilemsg
	mux.HandleFunc("GET /deploy/Store/Furby/Game/{branch}/Android/{cl}/{file}", s.androidOBB)
	mux.HandleFunc("GET /about", s.about)
	mux.HandleFunc("GET /healthz", func(w http.ResponseWriter, r *http.Request) { io.WriteString(w, "ok\n") })
	return mux
}

// request holds the fields the server uses. The game sends more, including a device ID
// and hardware details, which are ignored on purpose.
type request struct {
	RequestID              string `json:"RequestId"`
	LanguageCode           string
	StoreReceipt           string
	ProductID              string `json:"ProductId"`
	StoreSpecificProductID string `json:"StoreSpecificProductId"`
	TargetGroupInformation targetGroup
}

// readRequest decodes the body. The game throws away any answer that doesn't repeat its RequestId.
func readRequest(w http.ResponseWriter, r *http.Request) (request, bool) {
	var req request
	err := json.NewDecoder(http.MaxBytesReader(w, r.Body, maxBody)).Decode(&req)
	if err != nil || req.RequestID == "" {
		http.Error(w, "expected a JSON object with a RequestId", http.StatusBadRequest)
		return req, false
	}
	return req, true
}

func writeJSON(w http.ResponseWriter, v any) {
	body, err := json.Marshal(v)
	if err != nil {
		log.Printf("encoding answer: %v", err)
		http.Error(w, "internal error", http.StatusInternalServerError)
		return
	}
	w.Header().Set("Content-Type", "application/json")
	w.Header().Set("Cache-Control", "no-store")
	w.Write(body)
}

// time answers the clock check, which is also how the game decides that it is online.
// Its body is only the string "UtfNow".
func (s *server) time(w http.ResponseWriter, r *http.Request) {
	writeJSON(w, map[string]string{"UtcNow": s.now().UTC().Format(dateFormat)})
}

var gameConfigName = regexp.MustCompile(`^GameConfig_v[0-9A-Za-z._]+\.txt$`)

type blobResponse struct {
	RequestID string `json:"RequestId"`
	Data      string
}

// gameConfig serves two kinds of file from one address, as the original did:
// the game settings and the banner pictures.
func (s *server) gameConfig(w http.ResponseWriter, r *http.Request) {
	req, ok := readRequest(w, r)
	if !ok {
		return
	}
	name := r.PathValue("name")
	if gameConfigName.MatchString(name) {
		writeJSON(w, blobResponse{req.RequestID, base64.StdEncoding.EncodeToString(s.content.gameConfig)})
		return
	}
	if png, ok := s.content.banners[name]; ok {
		// The game decodes pictures twice.
		once := base64.StdEncoding.EncodeToString(png)
		writeJSON(w, blobResponse{req.RequestID, base64.StdEncoding.EncodeToString([]byte(once))})
		return
	}
	http.NotFound(w, r)
}

type productsResponse struct {
	RequestID      string `json:"RequestId"`
	Store          string
	ProductDetails []product
}

func (s *server) products(w http.ResponseWriter, r *http.Request) {
	req, ok := readRequest(w, r)
	if !ok {
		return
	}
	writeJSON(w, productsResponse{req.RequestID, r.PathValue("store"), s.content.products})
}

type validateResponse struct {
	productsResponse
	IsValidReceipt bool
}

// validateProduct approves receipts made by the game's own free store (FurbyFreeStore.cs).
// Nothing is sold, so there is nothing to protect: the check only catches mistakes.
func (s *server) validateProduct(w http.ResponseWriter, r *http.Request) {
	req, ok := readRequest(w, r)
	if !ok {
		return
	}
	resp := validateResponse{productsResponse: productsResponse{req.RequestID, r.PathValue("store"), []product{}}}
	receipt, err := base64.StdEncoding.DecodeString(req.StoreReceipt)
	for _, p := range s.content.products {
		if err == nil && p.Name == req.ProductID && p.StoreSpecificProductID == req.StoreSpecificProductID &&
			p.IsAvailable && !p.IsComingSoon &&
			strings.HasPrefix(string(receipt), "furbyboomrevived:"+p.StoreSpecificProductID+":") {
			resp.IsValidReceipt = true
			resp.ProductDetails = append(resp.ProductDetails, p)
		}
	}
	writeJSON(w, resp)
}

type furMailResponse struct {
	RequestID string `json:"RequestId"`
	Messages  []furMailMessage
}

// The game keeps no message that is missing from this list, so it always gets the full set.
func (s *server) furMail(w http.ResponseWriter, r *http.Request) {
	req, ok := readRequest(w, r)
	if !ok {
		return
	}
	writeJSON(w, furMailResponse{req.RequestID, s.content.messagesFor(req.LanguageCode, req.TargetGroupInformation)})
}

// gameData belongs to the studio's shared framework (a paywall for another game's episodes).
// Furby Boom has the code but no scene uses it, so the answer is an empty paywall.
func (s *server) gameData(w http.ResponseWriter, r *http.Request) {
	req, ok := readRequest(w, r)
	if !ok {
		return
	}
	writeJSON(w, map[string]any{
		"RequestId": req.RequestID,
		"DataType":  "application/json",
		"Data":      base64.StdEncoding.EncodeToString([]byte(`{"PayWallEpisodes":[]}`)),
	})
}

// telemetry accepts events so that a client empties its queue, and throws them away.
func (s *server) telemetry(w http.ResponseWriter, r *http.Request) {
	if _, ok := readRequest(w, r); ok {
		writeJSON(w, map[string]string{})
	}
}

// countryCode returns a clean two-letter code, or "". Cloudflare uses XX for "unknown" and T1 for Tor.
func countryCode(s string) string {
	s = strings.ToUpper(strings.TrimSpace(s))
	if len(s) != 2 || s == "XX" || s[0] < 'A' || s[0] > 'Z' || s[1] < 'A' || s[1] > 'Z' {
		return ""
	}
	return s
}

// country replaces furbymobilemsg.hosting-hasbro.com, whose front page was just the visitor's country.
func (s *server) country(w http.ResponseWriter, r *http.Request) {
	w.Header().Set("Cache-Control", "no-store")
	w.Header().Set("Vary", "Accept")
	if strings.Contains(r.Header.Get("Accept"), "text/html") {
		http.Redirect(w, r, "/about", http.StatusFound)
		return
	}
	code := countryCode(r.Header.Get(s.countryHeader))
	if code == "" {
		code = s.defaultCountry
	}
	w.Header().Set("Content-Type", "text/plain; charset=utf-8")
	io.WriteString(w, code)
}

var (
	obbBranch = regexp.MustCompile(`^[0-9A-Za-z_-][0-9A-Za-z._-]*$`)
	obbCL     = regexp.MustCompile(`^CL_([0-9]+)$`)
)

// androidOBB replaces the studio's build server, testapp.relentless.co.uk:8090. Test versions of
// the Android game fetched their data file from it. Files are laid out as <branch>/<file>.
func (s *server) androidOBB(w http.ResponseWriter, r *http.Request) {
	branch, cl := r.PathValue("branch"), obbCL.FindStringSubmatch(r.PathValue("cl"))
	if s.obb == nil || cl == nil || !obbBranch.MatchString(branch) ||
		r.PathValue("file") != fmt.Sprintf("main.%s.com.hasbro.furbyboom.obb", cl[1]) {
		http.NotFound(w, r)
		return
	}
	w.Header().Set("Content-Type", "application/octet-stream")
	http.ServeFileFS(w, r, s.obb, branch+"/"+r.PathValue("file"))
}

func (s *server) about(w http.ResponseWriter, r *http.Request) {
	w.Header().Set("Content-Type", "text/html; charset=utf-8")
	io.WriteString(w, aboutPage)
}

const aboutPage = `<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Furby Boom Revived</title>
<style>body{font:18px/1.5 system-ui,sans-serif;max-width:34em;margin:3em auto;padding:0 1em;color-scheme:light dark}</style>
<h1>Furby Boom Revived</h1>
<p>This server keeps the online parts of a 2014 mobile game working after its own servers were shut down.</p>
<p>Everything here is free. The server stores no player data.</p>
<p><a href="https://github.com/MaciejkaG/furby-boom-revived">Source code and instructions on GitHub</a></p>
<p>This is an unofficial fan project. It is not made or approved by Hasbro or Relentless Software.</p>
</html>
`
