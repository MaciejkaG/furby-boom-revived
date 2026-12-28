# Guide for agents

This is Furby Boom Revived: a 2014 Unity 4.5 iPhone game, recovered from its IPA and ported to Unity 2022.3.62f3, IL2CPP, arm64, plus a Go server in `server/` that replaces the original ones. The goal is a game that plays and looks like the original on a current iPhone. When something looks wrong, the target is the original's look and behaviour, not a new design.

Read [docs/STATUS.md](docs/STATUS.md) first for the open work, then [docs/PORTING_NOTES.md](docs/PORTING_NOTES.md) before debugging. Most bugs so far came from a few known differences between Unity 4 and 2022.

## Rules

- **Never edit `original/`.** It is the only untouched reference. Diff against it to see what the port changed.
- **Don't touch the owner's save (GAME 1).** Test in another slot. Deleting a save or uninstalling the app is permanent, so ask first.
- **Keep the bundle ID in `local.env`.** A different one installs a second app without the saves.
- **Keep test launches quiet.** `tools/launch.sh` caps sound at `FURBY_VOLUME` (12% by default). Opening the game from its icon has no cap.
- **Launching restarts the game.** If someone may be playing, ask first.
- **Only talk to `furbyserver.gomola.dev`.** Never point the game at the original addresses: those servers are abandoned and someone else could take over the domains. Don't add certificate exceptions or allow plain HTTP in phone builds. See [docs/SERVER.md](docs/SERVER.md).
- **Nothing may cost money.** Purchases go through `FurbyFreeStore.cs`, not Apple.
- **No personal IDs in tracked files.** Device, team and bundle ID live in `local.env`.
- **Never publish game files.** There are two repositories: a private one with the full project, and a public one without the original's assets and code, which belong to Hasbro and Relentless. Only `tools/setup/publish.sh` fills the public one; see [docs/SETUP.md](docs/SETUP.md). In the public one, never commit anything `setup.py` created.
- **Commit only your own files.** Several sessions often work in this folder at once. Add files by name, never with `git add -A`.
- **Always commit an asset together with its `.meta` file.** Other files refer to the ID inside it.

## Workflow

```bash
tools/build.sh 15
```

Exports from Unity, compiles and signs. The phone is not touched, so you can keep testing the previous build meanwhile. It took about 1.5 minutes on the original Mac with a warm `port/Library`.

```bash
tools/install.sh
```

```bash
tools/launch.sh 15 2700
```

`launch.sh` blocks for the given number of seconds and stops the game at the end, so run it in the background. The log is `work/logs/run15.log`. Then drive the game and look at it:

```bash
tools/open.sh 15 3
```

```bash
tools/touch.sh myshot "588 1300 588 1300 0.15"
```

See [docs/TESTING.md](docs/TESTING.md) for coordinates. Use a new number for every build and run.

A good export logs `FURBYBUILD Succeeded` with `errors=46` when Unity processes all scenes again, or `errors=0` when it reuses its cache. Those 46 are known and harmless. Investigate any other number.

## Working on the code

- The C# is decompiled. Names like `num3` and `flag`, and odd control flow, are normal. Don't tidy it up; small diffs against the original are worth more.
- Decompiling also broke some code. If a coroutine uses a variable that is never set, compare it with neighbouring code before trusting it.
- Game scripts read touch through `FurbyTest`, not `UnityEngine.Input`. Do the same in new code, or remote touch won't reach it.
- Scenes, prefabs and animations are text, so you can inspect and patch them without opening Unity. Keep line endings as they are: files mix CRLF and LF.
- Menus use NGUI, some 2D parts use 2D Toolkit, audio uses Fabric, and some logic lives in PlayMaker state machines inside scenes rather than in C#.
- To see how something should look, watch the tutorial videos in `port/Assets/Resources/OldVideos`. They show the original game running.

## Before you say it works

1. The build succeeded with a known error count.
2. You saw the changed screen on the phone, in more than one screenshot if anything moves.
3. The run log has no new exceptions: `grep Exception work/logs/run15.log`.
4. You updated `docs/STATUS.md`. If you found a new Unity 4 difference, add it to `docs/PORTING_NOTES.md`.

Say plainly what you did not test.
