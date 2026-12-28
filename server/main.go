// Command furbyserver is the Furby Boom Revived server. It answers the calls that
// Furby Boom! 1.9.0 made to the servers of Hasbro and Relentless Software.
//
// The protocol was worked out from the game's own code; see docs/SERVER.md.
// The server keeps no player data: every answer depends only on the request and
// on the files in the content folder.
package main

import (
	"context"
	"embed"
	"errors"
	"flag"
	"io/fs"
	"log"
	"net/http"
	"os"
	"os/signal"
	"syscall"
	"time"
)

//go:embed content
var embedded embed.FS

func main() {
	addr := flag.String("addr", "127.0.0.1:8080", "address to listen on")
	contentDir := flag.String("content", "", "folder to use instead of the built-in content")
	furMail := flag.String("furmail", "", "FurMail file to use instead of the one in the content folder")
	countryHeader := flag.String("country-header", "CF-IPCountry", "request header in which the proxy puts the visitor's country")
	defaultCountry := flag.String("default-country", "US", "country code to answer when the proxy doesn't give one")
	obbDir := flag.String("obb-dir", "", "folder with Android .obb files (empty: none are served)")
	flag.Parse()

	files, err := fs.Sub(embedded, "content")
	if err != nil {
		log.Fatal(err)
	}
	if *contentDir != "" {
		files = os.DirFS(*contentDir)
	}
	content, err := loadContent(files)
	if err != nil {
		log.Fatalf("content: %v", err)
	}
	if *furMail != "" {
		raw, err := os.ReadFile(*furMail)
		if err != nil {
			log.Fatalf("-furmail: %v", err)
		}
		if content.messages, err = parseFurMail(raw); err != nil {
			log.Fatalf("%s: %v", *furMail, err)
		}
	}
	if countryCode(*defaultCountry) == "" {
		log.Fatalf("-default-country: %q is not a two-letter country code", *defaultCountry)
	}
	s := &server{
		content:        content,
		countryHeader:  *countryHeader,
		defaultCountry: countryCode(*defaultCountry),
		now:            time.Now,
	}
	if *obbDir != "" {
		root, err := os.OpenRoot(*obbDir)
		if err != nil {
			log.Fatalf("-obb-dir: %v", err)
		}
		s.obb = root.FS()
	}

	srv := &http.Server{
		Addr:              *addr,
		Handler:           logRequests(s.routes()),
		ReadHeaderTimeout: 10 * time.Second,
		ReadTimeout:       30 * time.Second,
		IdleTimeout:       2 * time.Minute,
	}
	ctx, stop := signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)
	defer stop()
	go func() {
		<-ctx.Done()
		shutdown, cancel := context.WithTimeout(context.Background(), 10*time.Second)
		defer cancel()
		srv.Shutdown(shutdown)
	}()
	log.Printf("Furby Boom Revived: listening on %s, %d products, %d messages, %d banners",
		*addr, len(content.products), len(content.messages), len(content.banners))
	if err := srv.ListenAndServe(); !errors.Is(err, http.ErrServerClosed) {
		log.Fatal(err)
	}
}

type statusRecorder struct {
	http.ResponseWriter
	status int
}

func (r *statusRecorder) WriteHeader(status int) {
	r.status = status
	r.ResponseWriter.WriteHeader(status)
}

func (r *statusRecorder) Unwrap() http.ResponseWriter { return r.ResponseWriter }

// logRequests logs what was asked, not who asked: no addresses and no device IDs.
func logRequests(next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		start := time.Now()
		rec := &statusRecorder{ResponseWriter: w, status: http.StatusOK}
		next.ServeHTTP(rec, r)
		log.Printf("%s %q %d %s", r.Method, r.URL.Path, rec.status, time.Since(start).Round(time.Microsecond))
	})
}
