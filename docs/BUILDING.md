# Building

## Requirements

| Tool | Version used |
|---|---|
| Unity | 2022.3.62f3 with iOS Build Support. Other versions may upgrade the project and break it. |
| Xcode | 27.3 with the iOS platform installed, signed in to your Apple account |
| iPhone | Developer Mode on, paired with the Mac |
| Disk space | About 10 GB free. Caches and one build take about 5 GB. |

Unity also needs Rosetta on Apple silicon:

```bash
softwareupdate --install-rosetta
```

## First-time setup

```bash
cp local.env.example local.env
```

Fill in the three values. This command lists phones and their identifiers:

```bash
xcrun devicectl list devices
```

The signing details are applied during the build and removed from the Unity project afterwards. If a build is killed halfway, check that `port/ProjectSettings/ProjectSettings.asset` doesn't contain your team ID before committing.

## Commands

Run them from anywhere; they find the project themselves. `<n>` is a label used in log names.

| Command | Does |
|---|---|
| `tools/ship.sh <n> [secs]` | Everything: build, install, launch |
| `tools/build.sh <n>` | Unity export, compile, sign. Doesn't touch the phone. |
| `tools/compile.sh <n>` | Compile and sign the last export again |
| `tools/install.sh` | Install the last build. Saves are kept. |
| `tools/launch.sh <n> [secs]` | Start the game quietly, record its log, fetch a crash report if there is one |
| `tools/unity.sh <log> -executeMethod X.Y` | Run an editor method without opening Unity |

`export.sh` and `xc.sh` are the steps inside `build.sh`. They stop themselves if the disk is nearly full.

`compile.sh` is only for quick experiments in `work/xcode`. The next export overwrites that folder, so put lasting native changes in `port/Assets/Plugins/iOS`.

Don't build from Unity's own Build window. The build script applies required settings and the scene manifest that iOS needs.

## Logs

All in `work/logs/`:

| File | From |
|---|---|
| `ship<n>.log` | Unity export |
| `ship<n>.log.err` | C# compile errors. `tools/show.sh <file>` prints them with source lines. |
| `xcship<n>.log` | Xcode |
| `run<n>.log`, `run<n>.clean` | The game on the phone |

Crash reports go to `work/crash/`. `tools/ips.py <file>` prints the important part.

## Editor checks

Run through `tools/unity.sh`:

| Method | Checks |
|---|---|
| `FurbyDiag.Run` | Opens every scene and prefab and lists broken references in `work/logs/diag.txt` |
| `FurbyPreview.Run` | Compiles every shader, loads all converted bundles, renders sample sheets to `work/shots/` |
| `FurbyVideo.Check` | Lists the converted videos with size and length |
| `FurbyProbe.Run` | Measures the light values that shaders receive |

## Problems seen before

| Symptom | Cause |
|---|---|
| Install works but launch fails | The phone is locked |
| Game closes on the grey Unity screen | The scene lifecycle is missing. See "iOS scene lifecycle" in the porting notes. |
| Unity is killed right at launch | An incomplete Unity install. `tools/recovery/seal.py` checks every file. Reinstall it. |
| `FURBY_TEAM is not set` | The build was started from Unity instead of `tools/build.sh` |
| App stops opening after a while | The signing profile expired. Build and install again; saves are kept. |

## Version number

The title screen shows the game version and the version of this project, such as `v1.9.0-R1`. For a new release, raise `Version` in `port/Assets/Scripts/Assembly-CSharp/FurbyRevived.cs`. Leave the 1.9.0 alone: the server's config file name depends on it.
