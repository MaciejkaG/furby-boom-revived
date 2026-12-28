# How the project was recovered

You don't need this to work on the game: `tools/setup/setup.py` rebuilds everything from an IPA, see [SETUP.md](SETUP.md). `port/` is the source of truth and includes many hand-made fixes that these steps don't recreate. It is here so the origin of each file is clear, and in case something must be extracted again.

**Don't run the recovery scripts on the current project without a commit to return to.** `merge.py` deletes and rebuilds `OldBundles`.

## Starting point

`original/` holds the IPA: version 1.9.0, Unity 4.5.0f6, armv7 only. It is a decrypted copy, which is why its contents can be read. The game's DLLs still contained complete C# code.

## Steps

1. **Export.** [AssetRipper](https://github.com/AssetRipper/AssetRipper) 2.1.0 turned the unpacked IPA into a Unity project: `original/recovered/ExportedProject`. It skips `StreamingAssets`, which was copied from the IPA by hand. The export was then copied to `port/`.
2. **Compile.** Unity's updater replaced most old API calls. `fix.py` applied the rest from Unity's error messages. Unused scripts that could not compile were removed.
3. **PlayMaker.** `shim/` builds `LegacyUnity.dll`, with harmless stand-ins for removed Unity features. `dllfix/` rewrites `PlayMaker.dll` to use it, and its `scan` mode lists missing references in any DLL. Both need the .NET 10 SDK.
4. **Native code.** The armv7 functions were replaced by `FurbyNative.mm`.
5. **Broken assets.** `dupids.py` fixed duplicate IDs. One ambiguous link in `FabricAudio.prefab` was fixed by hand.
6. **Shaders.** `shaders.py` took the original source out of the IPA data. `mkshaders.py` rewrote AssetRipper's placeholders from it.
7. **Bundles.** AssetRipper exported the 315 old bundles, with bundled assets grouped by bundle name. `bundles.py` found the main item of each, and `merge.py` moved them into the project.
8. **Videos.** The `.ogg` files became `.ogv` in `Resources/OldVideos` so Unity would convert them.
9. **Combined meshes.** `FurbyUnbatch.cs` split six meshes, and the two scenes were pointed at the results.

## Folders the scripts expect

Some still exist in `work/` on the original Mac. All can be made again from the IPA.

| Folder | Contents |
|---|---|
| `work/ipa` | The IPA's `Data` folder, unpacked |
| `work/oldbundles/iPhone` | `StreamingAssets/Generated/iPhone` from the IPA |
| `work/ripin` | Game DLLs and bundles, as input for AssetRipper |
| `work/ripout` | AssetRipper's export of the bundles |
| `work/oldvideos` | The original videos |

This unpacks the IPA data for `shaders.py`:

```bash
unzip -qn original/*.ipa 'Payload/*/Data/*' -x '*/Raw/*' -d work/ipa
```
