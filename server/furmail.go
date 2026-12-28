package main

import (
	"bytes"
	"crypto/sha1"
	"encoding/base64"
	"errors"
	"fmt"
	"io"
	"regexp"
	"strings"
	"time"

	"go.yaml.in/yaml/v3"
)

// targetGroup mirrors Furby/Scripts/FurMail/TargetGroupInformation.cs.
type targetGroup struct {
	Language                string
	NumberOfUniqueBabies    int
	NumberOfTribesCompleted int
	HasGoldenBaby           bool
	IsFurbyUser             bool
	IsNonFurbyUser          bool
}

// message is one entry of furmail.yaml. The file itself explains the fields.
type message struct {
	ID           string `yaml:"id"`
	From         string `yaml:"from"`
	Date         time.Time
	text         `yaml:",inline"`
	OnlyIf       conditions      `yaml:"only_if"`
	Translations map[string]text // by the game's language code
}

type text struct {
	Subject string
	Body    string
}

// conditions must all hold. A nil pointer means that it doesn't matter.
type conditions struct {
	MinBabies  int   `yaml:"min_babies"`
	MinTribes  int   `yaml:"min_tribes"`
	GoldenBaby *bool `yaml:"golden_baby"`
	HasFurby   *bool `yaml:"has_furby"`
}

// senders are the Furbies the inbox has portraits for (FurMailMediator in the FurMail scene).
var senders = map[string]bool{
	"NOO-BOO": true, "BEE-BOH": true, "DAY-BOO": true, "TOH-DOH": true, "LOO-DAH": true,
	"WAY-TOH": true, "AH-DOO": true, "DOO-KAH": true, "KEE-DAH": true, "MAY-TAH": true,
}

// languages are the codes from NetworkHelper.GetLanguageCode_FromLocale, without ENG.
var languages = map[string]bool{
	"DEU": true, "DNK": true, "ESP": true, "FIN": true, "FRA": true, "ITA": true, "NLD": true,
	"NOR": true, "POL": true, "PRT": true, "BRP": true, "RUS": true, "SWE": true, "TUR": true,
}

var messageName = regexp.MustCompile(`^[0-9a-z]+(-[0-9a-z]+)*$`)

// parseFurMail reads furmail.yaml. A file with only comments is an empty inbox.
func parseFurMail(raw []byte) ([]message, error) {
	var messages []message
	d := yaml.NewDecoder(bytes.NewReader(raw))
	d.KnownFields(true)
	if err := d.Decode(&messages); err != nil && err != io.EOF {
		return nil, err
	}
	if err := d.Decode(new(any)); err != io.EOF {
		return nil, errors.New("extra data after the list of messages")
	}
	ids := map[string]bool{}
	for i := range messages {
		m := &messages[i]
		m.text = m.text.trimmed()
		for code, t := range m.Translations {
			m.Translations[code] = t.trimmed()
		}
		if err := m.check(); err != nil {
			return nil, fmt.Errorf("message %d (%q): %w", i+1, m.ID, err)
		}
		if ids[m.ID] {
			return nil, fmt.Errorf("message %d: the id %q is used twice", i+1, m.ID)
		}
		ids[m.ID] = true
	}
	return messages, nil
}

// trimmed drops the line break that YAML's | and > leave at the end.
func (t text) trimmed() text {
	return text{strings.TrimSpace(t.Subject), strings.TrimSpace(t.Body)}
}

func (m message) check() error {
	switch {
	case !messageName.MatchString(m.ID):
		return errors.New("id must be small letters, digits and single dashes")
	case !senders[m.From]:
		return fmt.Errorf("the game has no sender %q", m.From)
	case m.Date.IsZero():
		return errors.New("date is required")
	case m.Subject == "" || m.Body == "":
		return errors.New("subject and body are required")
	}
	for code, t := range m.Translations {
		if !languages[code] {
			return fmt.Errorf("the game has no language %q", code)
		}
		if t.Subject == "" || t.Body == "" {
			return fmt.Errorf("%s needs both a subject and a body", code)
		}
	}
	return nil
}

// guid is the ID the game sees. It only accepts GUIDs, so a name is turned into one,
// always the same for the same name.
func (m message) guid() string {
	if guid.MatchString(m.ID) {
		return m.ID
	}
	h := sha1.Sum([]byte("furmail:" + m.ID))
	h[6] = h[6]&0x0f | 0x50 // version 5: made from a name
	h[8] = h[8]&0x3f | 0x80
	return fmt.Sprintf("%x-%x-%x-%x-%x", h[:4], h[4:6], h[6:8], h[8:10], h[10:16])
}

func (c conditions) match(t targetGroup) bool {
	return t.NumberOfUniqueBabies >= c.MinBabies &&
		t.NumberOfTribesCompleted >= c.MinTribes &&
		(c.GoldenBaby == nil || *c.GoldenBaby == t.HasGoldenBaby) &&
		(c.HasFurby == nil || *c.HasFurby && t.IsFurbyUser || !*c.HasFurby && t.IsNonFurbyUser)
}

// furMailMessage mirrors Furby/Scripts/FurMail/FurMailServerMessage.cs.
type furMailMessage struct {
	MessageID    string `json:"MessageId"`
	Subject      string `json:"MessageSubject_Base64_UTF8"`
	Body         string `json:"MessageBody_Base64_UTF8"`
	LanguageCode string
	TemplateName string
	Created      string
	LastModified string
	Priority     int
}

func (c *content) messagesFor(language string, t targetGroup) []furMailMessage {
	out := []furMailMessage{} // never nil: the game can't handle null here
	for i, m := range c.messages {
		if !m.OnlyIf.match(t) {
			continue
		}
		lang, txt := "ENG", m.text
		if tr, ok := m.Translations[language]; ok {
			lang, txt = language, tr
		}
		date := m.Date.UTC().Format(dateFormat)
		out = append(out, furMailMessage{
			MessageID:    m.guid(),
			Subject:      base64.StdEncoding.EncodeToString([]byte(txt.Subject)),
			Body:         base64.StdEncoding.EncodeToString([]byte(txt.Body)),
			LanguageCode: lang,
			TemplateName: m.From,
			Created:      date,
			LastModified: date, // the game stores it but never uses it
			Priority:     i + 1,
		})
	}
	return out
}
