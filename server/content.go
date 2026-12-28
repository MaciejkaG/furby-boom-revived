package main

import (
	"bytes"
	"encoding/base64"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"io/fs"
	"path"
	"regexp"
	"strings"
	"time"
)

// content is everything the server can be asked for. It is read and checked once, at start,
// so a mistake in a file stops the server instead of reaching the game.
type content struct {
	gameConfig []byte
	products   []product
	messages   []message
	banners    map[string][]byte
}

func loadContent(files fs.FS) (*content, error) {
	c := &content{banners: map[string][]byte{}}

	raw, err := fs.ReadFile(files, "gameconfig.json")
	if err != nil {
		return nil, err
	}
	var cfg gameConfig
	if err := decodeStrict(raw, &cfg); err != nil {
		return nil, fmt.Errorf("gameconfig.json: %w", err)
	}
	c.gameConfig = raw

	if err := readJSON(files, "products.json", &c.products); err != nil {
		return nil, err
	}
	names := map[string]bool{}
	for _, p := range c.products {
		if err := p.check(); err != nil {
			return nil, fmt.Errorf("products.json: %w", err)
		}
		if names[p.Name] {
			return nil, fmt.Errorf("products.json: %s is listed twice", p.Name)
		}
		names[p.Name] = true
	}

	if err := readJSON(files, "messages.json", &c.messages); err != nil {
		return nil, err
	}
	ids := map[string]bool{}
	for _, m := range c.messages {
		if err := m.check(); err != nil {
			return nil, fmt.Errorf("messages.json: %w", err)
		}
		if ids[m.ID] {
			return nil, fmt.Errorf("messages.json: %s is used twice", m.ID)
		}
		ids[m.ID] = true
	}

	pictures, err := fs.Glob(files, "banners/*.png")
	if err != nil {
		return nil, err
	}
	for _, p := range pictures {
		if c.banners[path.Base(p)], err = fs.ReadFile(files, p); err != nil {
			return nil, err
		}
	}
	return c, cfg.check(names, c.banners)
}

func readJSON(files fs.FS, name string, v any) error {
	raw, err := fs.ReadFile(files, name)
	if err != nil {
		return err
	}
	if err := decodeStrict(raw, v); err != nil {
		return fmt.Errorf("%s: %w", name, err)
	}
	return nil
}

// decodeStrict refuses unknown fields, because the game silently ignores a misspelt one.
func decodeStrict(raw []byte, v any) error {
	d := json.NewDecoder(bytes.NewReader(raw))
	d.DisallowUnknownFields()
	if err := d.Decode(v); err != nil {
		return err
	}
	if _, err := d.Token(); err != io.EOF {
		return errors.New("extra data after the end")
	}
	return nil
}

// gameConfig mirrors Furby/GameConfigBlob.cs. The misspelt "Lockling" is the game's own.
type gameConfig struct {
	IncubatorTimings             timings       `json:"m_IncubatorTimings"`
	FurbyIncubatorTimings        timings       `json:"m_FurbyIncubatorTimings"`
	IncubatorTimingsFF           timings       `json:"m_IncubatorTimings_FF"`
	IncubatorConsumables         []consumable  `json:"m_IncubatorConsumables"`
	CrystalLookBundleID          string        `json:"m_CrystalLookBundleID"`
	EnableLongerIncubationTimes  bool          `json:"m_EnableLongerIncubationTimes"`
	FastForwardPurchaseUnits     int           `json:"m_FastForwardPurchaseUnits"`
	FastForwardAvailabilityLimit int           `json:"m_FastForwardAvailabilityThreshold"`
	RequireValidatedReceipts     bool          `json:"m_RequireValidatedReceipts"`
	InAppProductsLocking         countryFilter `json:"m_InAppProductsLocking"`
	SpringTribeLocking           countryFilter `json:"m_SpringTribeLockling"`
	CrystalTribeLocking          countryFilter `json:"m_CrystalTribeLocking"`
	Banner320x50                 banner        `json:"m_Banner320x50"`
	Banner768x66                 banner        `json:"m_Banner768x66"`
	BannerAdvertLocking          countryFilter `json:"m_BannerAdvertLocking"`
	SuppressAllBanners           bool          `json:"m_SuppressAllBanners"`
}

type timings struct {
	Levels []struct {
		LevelIndex           int
		IncubationTime       int
		MinAttentionInterval float64
		MaxAttentionInterval float64
		ImprintCount         int
	} `json:"m_TimingArray"`
}

type consumable struct {
	StoreID      string
	ContentUnits int
}

// countryFilter: Inclusion allows only the listed countries, Exclusion all but the listed ones.
type countryFilter struct {
	Operator  string   `json:"m_Operator"`
	Countries []string `json:"m_FilterSet"`
}

type banner struct {
	URL         string  `json:"m_BannerURL"`
	Ident       string  `json:"m_BannerIdent"`
	ScaleFactor float64 `json:"m_ScaleFactor"`
}

// check repeats the game's own rules from IncubatorTimings.Validate, then looks for dead references.
func (g gameConfig) check(products map[string]bool, banners map[string][]byte) error {
	if len(g.IncubatorTimings.Levels) == 0 || len(g.FurbyIncubatorTimings.Levels) == 0 || len(g.IncubatorTimingsFF.Levels) == 0 {
		return errors.New("gameconfig.json: every incubator timing list needs at least one level")
	}
	for i, l := range g.IncubatorTimings.Levels {
		if l.LevelIndex != i {
			return fmt.Errorf("gameconfig.json: m_IncubatorTimings level %d must have LevelIndex %d", i, i)
		}
		if l.IncubationTime < 20 || l.IncubationTime > 172800 {
			return fmt.Errorf("gameconfig.json: m_IncubatorTimings level %d must take 20 to 172800 seconds", i)
		}
		if l.MinAttentionInterval != 0 || l.MaxAttentionInterval != 0 {
			return fmt.Errorf("gameconfig.json: m_IncubatorTimings level %d must have attention intervals of 0", i)
		}
	}
	for _, c := range g.IncubatorConsumables {
		if !products[c.StoreID] {
			return fmt.Errorf("gameconfig.json: %q is not in products.json", c.StoreID)
		}
	}
	if !products[g.CrystalLookBundleID] {
		return fmt.Errorf("gameconfig.json: %q is not in products.json", g.CrystalLookBundleID)
	}
	for _, f := range []countryFilter{g.InAppProductsLocking, g.SpringTribeLocking, g.CrystalTribeLocking, g.BannerAdvertLocking} {
		if f.Operator != "Inclusion" && f.Operator != "Exclusion" {
			return fmt.Errorf("gameconfig.json: m_Operator is %q, must be Inclusion or Exclusion", f.Operator)
		}
		for _, code := range f.Countries {
			if countryCode(code) != code {
				return fmt.Errorf("gameconfig.json: %q is not a country code", code)
			}
		}
	}
	if !g.SuppressAllBanners {
		for _, b := range []banner{g.Banner320x50, g.Banner768x66} {
			if _, ok := banners[b.Ident]; !ok {
				return fmt.Errorf("gameconfig.json: there is no banners/%s", b.Ident)
			}
		}
	}
	return nil
}

const appID = "com.hasbro.FurbyBoom"

// product mirrors Relentless/ProductDetails.cs.
type product struct {
	Name                   string
	BundleID               string `json:"BundleId"`
	SkuID                  string `json:"SkuId"`
	StoreSpecificProductID string `json:"StoreSpecificProductId"`
	IsComingSoon           bool
	IsStoreHosted          bool
	IsAvailable            bool
	PriceDetails           priceDetails
	NamedTextTitle         string `json:"NamedText_Title"`
	NamedTextDescription   string `json:"NamedText_Description"`
	PreferredCurrencyCode  string
	PurchaseType           string
	ListOfBundledProducts  []string
}

type priceDetails struct {
	PriceCodeID                                      int `json:"PriceCodeId"`
	USD, EUR, CAD, GBP, SEK, NOK, DKK, JPY, HKD, AUD float64
	AppleAppStorePriceTier                           int
}

var guid = regexp.MustCompile(`^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$`)

func (p product) check() error {
	// The game drops a product whose store ID is not the app ID, a dot, and a name without dots.
	rest, ok := strings.CutPrefix(p.StoreSpecificProductID, appID+".")
	switch {
	case !ok || rest == "" || strings.Contains(rest, "."):
		return fmt.Errorf("%s: StoreSpecificProductId must be %s.<name>", p.Name, appID)
	case !guid.MatchString(p.BundleID) || !guid.MatchString(p.SkuID):
		return fmt.Errorf("%s: BundleId and SkuId must be GUIDs", p.Name)
	case p.PurchaseType != "Consumable" && p.PurchaseType != "NonConsumable":
		return fmt.Errorf("%s: PurchaseType must be Consumable or NonConsumable", p.Name)
	case p.ListOfBundledProducts == nil:
		return fmt.Errorf("%s: ListOfBundledProducts is missing", p.Name)
	case p.PriceDetails != priceDetails{}:
		return fmt.Errorf("%s: prices must be 0, the game shows every item as free", p.Name)
	}
	return nil
}

// targetGroup mirrors Furby/Scripts/FurMail/TargetGroupInformation.cs.
type targetGroup struct {
	Language                string
	NumberOfUniqueBabies    int
	NumberOfTribesCompleted int
	HasGoldenBaby           bool
	IsFurbyUser             bool
	IsNonFurbyUser          bool
}

// message is one entry of messages.json. All conditions that are set must hold.
type message struct {
	ID       string          `json:"id"`
	Sender   string          `json:"sender"`
	Created  time.Time       `json:"created"`
	Modified time.Time       `json:"modified"`
	Priority int             `json:"priority"`
	Text     map[string]text `json:"text"` // by the game's language code; ENG is required

	MinBabies      int  `json:"minBabies"`
	MinTribes      int  `json:"minTribes"`
	NeedGoldenBaby bool `json:"needGoldenBaby"`
	OnlyWithFurby  bool `json:"onlyWithFurby"`
	OnlyNoFurby    bool `json:"onlyNoFurby"`
}

type text struct {
	Subject string `json:"subject"`
	Body    string `json:"body"`
}

// senders are the Furbies the inbox has portraits for (FurMailMediator in the FurMail scene).
var senders = map[string]bool{
	"NOO-BOO": true, "BEE-BOH": true, "DAY-BOO": true, "TOH-DOH": true, "LOO-DAH": true,
	"WAY-TOH": true, "AH-DOO": true, "DOO-KAH": true, "KEE-DAH": true, "MAY-TAH": true,
}

func (m message) check() error {
	switch {
	case !guid.MatchString(m.ID):
		return fmt.Errorf("%q is not a GUID", m.ID)
	case !senders[m.Sender]:
		return fmt.Errorf("%s: the game has no sender %q", m.ID, m.Sender)
	case m.Created.IsZero() || m.Modified.IsZero():
		return fmt.Errorf("%s: created and modified are required", m.ID)
	case m.Text["ENG"].Subject == "" || m.Text["ENG"].Body == "":
		return fmt.Errorf("%s: English text is required", m.ID)
	}
	return nil
}

func (m message) isFor(t targetGroup) bool {
	return t.NumberOfUniqueBabies >= m.MinBabies &&
		t.NumberOfTribesCompleted >= m.MinTribes &&
		(t.HasGoldenBaby || !m.NeedGoldenBaby) &&
		(t.IsFurbyUser || !m.OnlyWithFurby) &&
		(t.IsNonFurbyUser || !m.OnlyNoFurby)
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
	for _, m := range c.messages {
		if !m.isFor(t) {
			continue
		}
		lang, txt := language, m.Text[language]
		if txt.Subject == "" || txt.Body == "" {
			lang, txt = "ENG", m.Text["ENG"]
		}
		out = append(out, furMailMessage{
			MessageID:    m.ID,
			Subject:      base64.StdEncoding.EncodeToString([]byte(txt.Subject)),
			Body:         base64.StdEncoding.EncodeToString([]byte(txt.Body)),
			LanguageCode: lang,
			TemplateName: m.Sender,
			Created:      m.Created.UTC().Format(dateFormat),
			LastModified: m.Modified.UTC().Format(dateFormat),
			Priority:     m.Priority,
		})
	}
	return out
}
