# The Furby Boom Revived server

`server/` is a small Go program that replaces the servers *Furby Boom!* 1.9.0 used in 2014. It uses only Go's standard library (`net/http`). The game expects it at `https://furbyserver.gomola.dev`.

It is an unofficial fan project, not connected to Hasbro or Relentless Software.

**What is original and what isn't.** The addresses, requests and answers were worked out from the game's code, which has both sides' data formats. The original servers' *content* is lost. Game settings are the defaults stored inside the game, with the changes listed under [Content](#content). The mail messages and banner pictures are new.

## Which server did what

| Original address | Purpose | Now |
|---|---|---|
| `furbyserver.rsonlineservices.com` | Live server. In 1.9.0 every online feature uses this one: time, settings, mail, shop, banners. | `/api/v1/...` |
| `kepler.rsonlineservices.com/FurbyServer` | Same interface. Still listed in the game, but no scene selects it. | `/FurbyServer/api/v1/...` |
| `furbystaging.rsonlineservices.com` | The developers' test copy, also listed and unused | `/api/v1/...` |
| `furbymobilemsg.hosting-hasbro.com` | Answers with the visitor's country | `GET /` |
| `testapp.relentless.co.uk:8090` | Android data files in developer builds, see below | `GET /deploy/...` |
| `www.google-analytics.com` | Visitor statistics | Not replaced, on purpose |

### What testapp.relentless.co.uk:8090 was

Relentless's internal build server. The code that uses it is `AndroidObbDownloader.DownloadFromJenkins()`, and Jenkins is a common tool that builds software automatically. The address contains a code branch and a changelist number, so each build had its own folder.

It only ran in debug builds: a developer's Android test copy fetched its large data file (`.obb`) from the office instead of Google Play. In 1.9.0 nothing calls that code at all, and it never applied to iPhones. The domain is reported to be for sale, so the game must not point there: a new owner could answer.

## Running it

You need Go 1.27 or later.

```bash
cd server && go test ./... && go run .
```

| Option | Default | Meaning |
|---|---|---|
| `-addr` | `127.0.0.1:8080` | Where to listen |
| `-content` | built in | Folder to use instead of the built-in `content/` |
| `-furmail` | from the content | FurMail file to use instead. The Docker image sets it to `/furmail.yaml`. |
| `-country-header` | `CF-IPCountry` | Header in which the proxy gives the visitor's country. Cloudflare sends this one. |
| `-default-country` | `US` | Answer when that header is missing |
| `-obb-dir` | off | Folder with Android files, as `<branch>/main.<n>.com.hasbro.furbyboom.obb` |

It stores nothing about players. The log has the method, path, result and duration of each request, without addresses or device IDs.

## Putting it online

Every push to `main` that changes `server/` runs the tests and publishes a container image, `ghcr.io/maciejkag/furbyserver`, for Intel and ARM servers (`.github/workflows/server.yml`). It gets the tag `latest` and one per commit, such as `sha-1a2b3c4`, for going back to an older version. The private repository has the same workflow, switched off.

On the server, with Docker installed:

1. Copy `server/compose.yaml` there and start it. The image is public, so no login is needed:

```bash
docker compose up -d
```

2. Make the web server for `furbyserver.gomola.dev` pass everything to `http://127.0.0.1:8080`. For nginx:

```nginx
location / {
    proxy_pass http://127.0.0.1:8080;
    proxy_set_header Host $host;
}
```

3. In Cloudflare, don't put a browser check, login page or cache in front of it. The game can't solve a challenge, and every answer must repeat the ID from its request. The game also needs HTTPS with a valid certificate; Cloudflare provides that.
4. Check it. This should print a two-letter country:

```bash
curl https://furbyserver.gomola.dev/
```

To update later, run `docker compose pull && docker compose up -d`.

Without Docker, `CGO_ENABLED=0 GOOS=linux GOARCH=amd64 go build -trimpath -o furbyserver .` in `server/` makes one file with the content inside. Run it as a service.

Without the server the game still works: it treats the phone as offline, as the original did.

## Content

Edit the files in `server/content/`, run the tests, then build again. Mistakes stop the server at start with a message, instead of reaching the game.

| File | Contents |
|---|---|
| `gameconfig.json` | Hatching times and prices, fast forward rules, banners, countries where the shop works |
| `products.json` | The four shop items. Prices must be 0. |
| `furmail.yaml` | FurMail, see below |
| `banners/` | Banner pictures (PNG) |

Differences from the defaults inside the game: the shop and banners are allowed in every country, and the banners are the ones made for this project.

The game downloads the settings at start and stores them in the selected save. A banner appears on every fifth visit, only in saves without a toy and with "Disable Ads" off.

### Writing FurMail

`furmail.yaml` holds the messages as plain text; the server converts them to what the game expects. A message needs only this:

```yaml
- id: happy-new-year
  from: BEE-BOH
  date: 2027-01-01
  subject: "Happy New Year!"
  body: "Dance with your Furblings all night!"
```

The comments at the top of [the file](../server/content/furmail.yaml) list the senders, the conditions (`only_if`) and the translations. The game remembers read messages by `id`: keep it when fixing a typo, change it to make the message new again. A message removed from the file also disappears from players' inboxes.

With Docker there is no need to build anything:

1. Copy `server/content/furmail.yaml` next to `compose.yaml` and edit it. It replaces the built-in messages, so keep the ones you still want. The file must be readable by everyone (`chmod 644`), because the server doesn't run as root.
2. Remove the `#` in front of `volumes` in `compose.yaml` and run `docker compose up -d`.
3. After later edits, run `docker compose restart`. If the file has a mistake, the server doesn't start, and `docker compose logs` says which message is wrong.

## Purchases

Everything is free and Apple is not involved. `Unibill/Impl/FurbyFreeStore.cs` takes the place of Apple's store in the game: it lists each item at $0.00 and hands out a receipt that starts with `furbyboomrevived:`. The server approves a receipt only if it has that form and matches the item.

This keeps the original steps working. It is not protection against cheating: anyone can write such a receipt, and there is nothing to steal.

Bought items are stored on the phone. "Restore" has nothing to restore from; after a reinstall, get the item again for free.

## Protocol

Except for the country and Android files, every call is a `POST` with JSON. `{game}`, `{os}` and similar parts come from the game. Every answer must repeat the request's `RequestId`, or the game drops it.

| Path after `/api/v1/` | Answer |
|---|---|
| `time` | `UtcNow`. The game uses it to decide whether it is online. |
| `gameconfig/{game}/{os}/{osver}/gameconfig/{file}` | `Data`: the settings as base64 JSON for `GameConfig_v1.9.0_iOS.txt`; a banner as PNG in base64 *twice* |
| `products/{game}/{store}/{os}/{osver}` | `Products`: the shop list |
| `validateproduct/{game}/{store}/{os}/{osver}/{sandbox}` | Whether a receipt is good |
| `message/get/{game}/{os}/{osver}` | `Messages`: the mail. Never null, or the game fails. |
| `gamedata/{game}/{os}/{osver}/{container}/{file}` | Always "not found": shared studio code that this game doesn't use |
| `telemetry/{game}` | Accepted and thrown away. Not used either. |

Requests carry an `x-rs-authorization` signature. The server ignores it: the key is inside every copy of the game, so it proves nothing. The same key opened a Relentless cloud storage account in 2014. Never use it against that service.

`server/server_test.go` shows an example of each call.

## Testing the game against a local server

Phone builds refuse plain HTTP, so use the iOS Simulator. Start the server (`cd server && go run .`), then:

```bash
tools/sim.sh export && tools/sim.sh compile
```

```bash
tools/sim.sh run "iPhone 17"
```

A third argument changes the server address; `127.0.0.1:9` shows how the game behaves when the server is down. The log is `work/logs/sim.log`. The address comes from `FURBY_SERVER`, which the game only reads with `FURBY_TEST=1`.
