# Furby Boom Revived

*Furby Boom!* on current iPhones, with its online features back. An unofficial fan project, not connected to Hasbro or Relentless Software. It has two parts:

- **The game** (`port/`): a port of *Furby Boom!* 1.9.0 (2014, 32-bit only) that builds and runs on current iPhones. The original was a Unity 4.5 game. Its project was recovered from the app file, moved to Unity 2022.3, and is now compiled for arm64.
- **The server** (`server/`): a small Go program that replaces the original servers, which are gone. It brings back FurMail, the shop, banners and game settings. Everything in the shop is free. See [docs/SERVER.md](docs/SERVER.md).

Tested on an iPhone 15 Pro with iOS 27.2.1. It is playable without a Furby toy. Connecting a real Furby does not work yet. See [docs/STATUS.md](docs/STATUS.md) for what works.

## Why this exists

*Furby Boom!* was a free game for a toy that is no longer sold. Its developer, Relentless Software, has closed, Hasbro has discontinued the app, and the servers are gone. The original is 32-bit, so current iPhones can't run it at all. Without work like this it would become lost media.

This is a preservation project by a fan who grew up with it. Nobody makes money from it. Everything is free and stays free, including the server and the shop inside the game.

## Rights

*Furby*, *Furby Boom!* and the game's artwork, sound, music, text and original code belong to Hasbro, Relentless Software or whoever holds their rights today. Being discontinued doesn't change that, and this project has no permission from them and claims no rights to their work. The server and the tools were written for this project. The game files are not in this repository.

If you hold rights to the game and want something changed or removed, please open an issue.

## Quick start

This repository has no game files. You need your own copy of the game: the `.ipa` of *Furby Boom!* **1.9.0** for iPhone and iPad. A script rebuilds the project from it. Android `.apk` files don't work yet.

You also need a Mac with Xcode, Python 3.9 or later, Unity 2022.3.62f3 with iOS Build Support, an Apple developer team, and an iPhone in Developer Mode.

1. Rebuild the project. This takes a few minutes, checks every file, and changes nothing in your copy of the game:

```bash
python3 tools/setup/setup.py "path/to/Furby Boom.ipa"
```

2. Copy `local.env.example` to `local.env` and fill in your phone, team and bundle ID.
3. Unlock the iPhone and connect it.
4. Build, install and start the game:

```bash
tools/ship.sh 1
```

The number is only a label for the log files. Use a new one for each build. The first build took about 5 minutes on the original Mac, because Unity imports every asset. Later ones take 1 to 2 minutes.

[docs/BUILDING.md](docs/BUILDING.md) has the details and common problems.

## What is where

| Path | Contents |
|---|---|
| `server/` | The Go server the game talks to |
| `port/` | The Unity project. Only the files written for this project are in the public repository; `setup.py` adds the rest. |
| `tools/setup/` | Rebuilds `port/` from your copy of the game. `recipe.xz` says what comes from where and what changed. |
| `tools/` | Scripts to build, install, launch and remote-control the game |
| `tools/inspect/` | Read-only checks for assets and scripts |
| `tools/recovery/` | One-time scripts used to get from the 2014 app to `port/` |
| `docs/` | Documentation |
| `local.env` | Your phone, team and bundle ID. Not in git. |
| `work/` | Builds, logs, screenshots. Not in git, safe to delete. |

## Documentation

- [AGENTS.md](AGENTS.md): rules and workflow for AI agents. Start here if you are one.
- [docs/STATUS.md](docs/STATUS.md): what works, what doesn't, what is untested
- [docs/SERVER.md](docs/SERVER.md): the server: running it, putting it online, changing its content, the protocol
- [docs/BUILDING.md](docs/BUILDING.md): setup, build commands, troubleshooting
- [docs/TESTING.md](docs/TESTING.md): playing the game remotely from the Mac, screen coordinates
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md): how the game code is organised
- [docs/PORTING_NOTES.md](docs/PORTING_NOTES.md): what was changed from the original and why
- [docs/SETUP.md](docs/SETUP.md): how the project is rebuilt from your copy, and how to change it
- [docs/RECOVERY.md](docs/RECOVERY.md): how the project was recovered from the IPA
- [docs/CHANGED_FILES.md](docs/CHANGED_FILES.md): every file that differs from the recovered original
