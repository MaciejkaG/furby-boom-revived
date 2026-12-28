package main

import (
	"encoding/base64"
	"encoding/json"
	"io/fs"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
	"testing/fstest"
	"time"
)

func testServer(t *testing.T) *server {
	t.Helper()
	files, err := fs.Sub(embedded, "content")
	if err != nil {
		t.Fatal(err)
	}
	c, err := loadContent(files)
	if err != nil {
		t.Fatalf("built-in content: %v", err)
	}
	return &server{
		content:        c,
		countryHeader:  "CF-IPCountry",
		defaultCountry: "US",
		now:            func() time.Time { return time.Date(2026, 12, 28, 9, 5, 7, 40e6, time.FixedZone("CET", 3600)) },
	}
}

func do(s *server, method, path, body string, headers ...string) *httptest.ResponseRecorder {
	r := httptest.NewRequest(method, path, strings.NewReader(body))
	for i := 0; i+1 < len(headers); i += 2 {
		r.Header.Set(headers[i], headers[i+1])
	}
	w := httptest.NewRecorder()
	s.routes().ServeHTTP(w, r)
	return w
}

func post[T any](t *testing.T, s *server, path, body string) T {
	t.Helper()
	w := do(s, "POST", path, body)
	if w.Code != http.StatusOK {
		t.Fatalf("POST %s: %d %s", path, w.Code, w.Body)
	}
	var v T
	if err := json.Unmarshal(w.Body.Bytes(), &v); err != nil {
		t.Fatalf("POST %s: %v", path, err)
	}
	return v
}

func unbase64(t *testing.T, s string) string {
	t.Helper()
	b, err := base64.StdEncoding.DecodeString(s)
	if err != nil {
		t.Fatal(err)
	}
	return string(b)
}

func TestTime(t *testing.T) {
	got := post[map[string]string](t, testServer(t), "/api/v1/time", `"UtfNow"`)
	if got["UtcNow"] != "2026-12-28T08:05:07.040Z" {
		t.Errorf("UtcNow = %q", got["UtcNow"])
	}
}

func TestCountry(t *testing.T) {
	s := testServer(t)
	for header, want := range map[string]string{"PL": "PL", " gb ": "GB", "XX": "US", "T1": "US", "": "US", "USA": "US", "<b": "US"} {
		if got := do(s, "GET", "/", "", "CF-IPCountry", header).Body.String(); got != want {
			t.Errorf("header %q: got %q, want %q", header, got, want)
		}
	}
	if w := do(s, "GET", "/", "", "Accept", "text/html"); w.Code != http.StatusFound {
		t.Errorf("a browser got %d", w.Code)
	}
	if page := do(s, "GET", "/about", "").Body.String(); !strings.Contains(page, "https://github.com/MaciejkaG/furby-boom-revived") {
		t.Error("the about page has no link to the project")
	}
}

func TestGameConfig(t *testing.T) {
	s := testServer(t)
	got := post[blobResponse](t, s, "/api/v1/gameconfig/1/iOS/27/gameconfig/GameConfig_v1.9.0_iOS.txt", `{"RequestId":"abc"}`)
	if got.RequestID != "abc" {
		t.Errorf("RequestId = %q", got.RequestID)
	}
	var cfg gameConfig
	if err := json.Unmarshal([]byte(unbase64(t, got.Data)), &cfg); err != nil {
		t.Fatal(err)
	}
	if n := len(cfg.IncubatorTimings.Levels); n != 8 {
		t.Errorf("%d incubator levels, want 8", n)
	}
	for _, b := range []banner{cfg.Banner320x50, cfg.Banner768x66} {
		pic := post[blobResponse](t, s, "/api/v1/gameconfig/1/iOS/27/gameconfig/"+b.Ident, `{"RequestId":"abc"}`)
		if png := unbase64(t, unbase64(t, pic.Data)); !strings.HasPrefix(png, "\x89PNG\r\n") {
			t.Errorf("%s is not a PNG", b.Ident)
		}
	}
	if w := do(s, "POST", "/api/v1/gameconfig/1/iOS/27/gameconfig/products.json", `{"RequestId":"abc"}`); w.Code != http.StatusNotFound {
		t.Errorf("unknown file: %d", w.Code)
	}
}

func TestShop(t *testing.T) {
	s := testServer(t)
	// kepler had the same API under /FurbyServer.
	for _, prefix := range []string{"", "/FurbyServer"} {
		got := post[productsResponse](t, s, prefix+"/api/v1/products/1/AppStore/iOS/27", `{"RequestId":"abc"}`)
		if got.RequestID != "abc" || got.Store != "AppStore" || len(got.ProductDetails) != 4 {
			t.Errorf("%q: %+v", prefix, got)
		}
	}

	receipt := func(s string) string { return base64.StdEncoding.EncodeToString([]byte(s)) }
	const id = "com.hasbro.FurbyBoom.FurbyIAPBundle1"
	for _, c := range []struct {
		name, product, storeID, receipt string
		want                            bool
	}{
		{"good", "FurbyIAPBundle1", id, receipt("furbyboomrevived:" + id + ":1"), true},
		{"other product's receipt", "FurbyIAPBundle1", id, receipt("furbyboomrevived:" + id + "2:1"), false},
		{"unknown product", "Nothing", id, receipt("furbyboomrevived:" + id + ":1"), false},
		{"not base64", "FurbyIAPBundle1", id, "%%%", false},
		{"empty", "FurbyIAPBundle1", id, "", false},
	} {
		body, _ := json.Marshal(map[string]string{"RequestId": "abc", "ProductId": c.product, "StoreSpecificProductId": c.storeID, "StoreReceipt": c.receipt})
		got := post[validateResponse](t, s, "/api/v1/validateproduct/1/AppStore/iOS/27/false", string(body))
		if got.IsValidReceipt != c.want || (len(got.ProductDetails) == 1) != c.want {
			t.Errorf("%s: valid=%v products=%d", c.name, got.IsValidReceipt, len(got.ProductDetails))
		}
	}
}

func TestFurMail(t *testing.T) {
	s := testServer(t)
	get := func(body string) []furMailMessage {
		return post[furMailResponse](t, s, "/api/v1/message/get/1/iOS/27", body).Messages
	}
	fresh := get(`{"RequestId":"abc","LanguageCode":"ENG"}`)
	all := get(`{"RequestId":"abc","LanguageCode":"POL","TargetGroupInformation":{"NumberOfUniqueBabies":3,"HasGoldenBaby":true}}`)
	if len(fresh) == 0 || len(all) <= len(fresh) {
		t.Fatalf("new player got %d messages, experienced player %d", len(fresh), len(all))
	}
	if all[0].LanguageCode != "ENG" || unbase64(t, all[0].Subject) == "" {
		t.Errorf("no fallback to English: %+v", all[0])
	}

	s.content.messages = nil
	if w := do(s, "POST", "/api/v1/message/get/1/iOS/27", `{"RequestId":"abc"}`); !strings.Contains(w.Body.String(), `"Messages":[]`) {
		t.Errorf("an empty inbox must be a list, got %s", w.Body)
	}
}

func TestFurMailFile(t *testing.T) {
	const start = "- id: hello\n  from: BEE-BOH\n  date: 2027-01-01\n  subject: Hi\n"
	const good = start + "  body: |\n    One\n    Two\n"
	messages, err := parseFurMail([]byte(good + "  only_if: {has_furby: false}\n  translations:\n    POL: {subject: Cześć, body: Hej}\n"))
	if err != nil {
		t.Fatal(err)
	}
	c := &content{messages: messages}
	if got := c.messagesFor("ENG", targetGroup{IsFurbyUser: true}); len(got) != 0 {
		t.Errorf("a toy owner got %+v", got)
	}
	pol := c.messagesFor("POL", targetGroup{IsNonFurbyUser: true})
	deu := c.messagesFor("DEU", targetGroup{IsNonFurbyUser: true})
	if len(pol) != 1 || pol[0].LanguageCode != "POL" || unbase64(t, pol[0].Subject) != "Cześć" {
		t.Errorf("Polish: %+v", pol)
	}
	if len(deu) != 1 || deu[0].LanguageCode != "ENG" || unbase64(t, deu[0].Body) != "One\nTwo" || deu[0].Created != "2027-01-01T00:00:00.000Z" {
		t.Errorf("German: %+v", deu)
	}
	// A different result would mark every read message as new.
	if id := pol[0].MessageID; id != "74ccd3e7-aa7c-5dd7-8e35-5431a2476263" || !guid.MatchString(id) {
		t.Errorf("MessageId = %s", id)
	}

	if m, err := parseFurMail([]byte("# nothing\n")); err != nil || len(m) != 0 {
		t.Errorf("only comments: %v, %v", m, err)
	}
	for name, bad := range map[string]string{
		"no body":          start,
		"same id twice":    good + good,
		"id with a space":  strings.Replace(good, "hello", "hello you", 1),
		"no date":          strings.Replace(good, "  date: 2027-01-01\n", "", 1),
		"unknown language": good + "  translations:\n    PLN: {subject: a, body: b}\n",
		"half translated":  good + "  translations:\n    POL: {subject: a}\n",
		"second document":  good + "---\n" + good,
	} {
		if _, err := parseFurMail([]byte(bad)); err == nil {
			t.Errorf("%s was accepted", name)
		}
	}
}

func TestUnusedByFurbyBoom(t *testing.T) {
	s := testServer(t)
	data := post[map[string]string](t, s, "/api/v1/gamedata/1/iOS/27/box/file.json", `{"RequestId":"abc"}`)
	if data["RequestId"] != "abc" || unbase64(t, data["Data"]) != `{"PayWallEpisodes":[]}` {
		t.Errorf("gamedata: %v", data)
	}
	post[map[string]string](t, s, "/api/v1/telemetry/1", `{"RequestId":"abc","TelemeteryDataBase64":"e30="}`)
}

func TestBadRequests(t *testing.T) {
	s := testServer(t)
	for _, body := range []string{"", "{", "{}", `"text"`, `{"RequestId":"` + strings.Repeat("a", maxBody) + `"}`} {
		if w := do(s, "POST", "/api/v1/products/1/AppStore/iOS/27", body); w.Code != http.StatusBadRequest {
			t.Errorf("body of %d bytes: %d", len(body), w.Code)
		}
	}
	if w := do(s, "GET", "/api/v1/time", ""); w.Code != http.StatusMethodNotAllowed {
		t.Errorf("GET time: %d", w.Code)
	}
}

func TestAndroidOBB(t *testing.T) {
	s := testServer(t)
	const good = "/deploy/Store/Furby/Game/Main/Android/CL_123/main.123.com.hasbro.furbyboom.obb"
	if w := do(s, "GET", good, ""); w.Code != http.StatusNotFound {
		t.Errorf("without a folder: %d", w.Code)
	}
	s.obb = fstest.MapFS{
		"Main/main.123.com.hasbro.furbyboom.obb": {Data: []byte("data")},
		"secret.txt":                             {Data: []byte("no")},
	}
	if w := do(s, "GET", good, ""); w.Code != http.StatusOK || w.Body.String() != "data" {
		t.Errorf("good: %d %q", w.Code, w.Body)
	}
	for _, p := range []string{
		"/deploy/Store/Furby/Game/Main/Android/CL_124/main.123.com.hasbro.furbyboom.obb",
		"/deploy/Store/Furby/Game/%2e%2e/Android/CL_123/main.123.com.hasbro.furbyboom.obb",
		"/deploy/Store/Furby/Game/Main/Android/CL_123/..%2fsecret.txt",
	} {
		if w := do(s, "GET", p, ""); w.Code == http.StatusOK {
			t.Errorf("%s was served", p)
		}
	}
}

func TestContentMistakesAreRefused(t *testing.T) {
	files, _ := fs.Sub(embedded, "content")
	for _, c := range []struct{ file, old, new string }{
		{"gameconfig.json", `"m_IncubatorConsumables"`, `"m_Consumables"`},
		{"gameconfig.json", `"IncubationTime": 30,`, `"IncubationTime": 5,`},
		{"gameconfig.json", `revived_320x50.png`, `missing.png`},
		{"gameconfig.json", `FurbyIAPBundle4`, `FurbyIAPBundle5`},
		{"products.json", `com.hasbro.FurbyBoom.FurbyIAPBundle1`, `com.example.FurbyIAPBundle1`},
		{"products.json", `"USD": 0`, `"USD": 1`},
		{"furmail.yaml", `from: NOO-BOO`, `from: NOBODY`},
		{"furmail.yaml", `min_babies: 1`, `min_babys: 1`},
	} {
		m := fstest.MapFS{}
		fs.WalkDir(files, ".", func(p string, d fs.DirEntry, err error) error {
			if err == nil && !d.IsDir() {
				b, _ := fs.ReadFile(files, p)
				m[p] = &fstest.MapFile{Data: b}
			}
			return err
		})
		changed := strings.Replace(string(m[c.file].Data), c.old, c.new, 1)
		if changed == string(m[c.file].Data) {
			t.Errorf("%s: %q not found, the test is out of date", c.file, c.old)
			continue
		}
		m[c.file].Data = []byte(changed)
		if _, err := loadContent(m); err == nil {
			t.Errorf("%s with %q was accepted", c.file, c.new)
		}
	}
}
