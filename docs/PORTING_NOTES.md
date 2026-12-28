# Porting notes

What differs from the original, and why. The first part is about traps that can still catch you. The second lists what was replaced.

## Unity 4 and 2022 behave differently

### Yielding an IEnumerator

`yield return SomeFlow();` waited one frame in Unity 4 and ignored the flow. Unity 2022 runs it to its end. In the incubator this started a countdown that never returned, so eggs never hatched.

Fixed in `IncubatorGameFlow.cs`. `tools/inspect/yields.py` finds such lines. It matches by name only, so its other hits are false alarms: those methods return real Unity waits.

### Merging objects changes shading

Unity merges small objects into one draw call. The old shaders do maths in each object's own space, which merging removes, so the shading jumped as objects moved. This made the Hide & Seek balloons flicker.

`FurbyBatch.Off` turns merging off in every build. Don't turn it back on for speed.

### Baked combined meshes

Unity 4 stored merged static objects as a "Combined Mesh" plus a list of parts for each object. Unity 2022 drops that list, so pieces appear twice-moved or not at all. The hose gauges were blank because of it.

Six objects in two scenes were affected. `FurbyUnbatch.cs` gave each its own mesh in `Mesh/Unbatched/`. That was a one-time step.

### Light strength

Unity doubles old light intensities when it imports a scene. The original shaders end with `* 2`, so that must be left out. `UNITY_LIGHTMODEL_AMBIENT` already includes its own doubling.

### Animations on the root object

An animation track on an object's root overrides the position that code gives it. Hide & Seek balloons all landed on one spot because of this. The empty root tracks were removed from `PROP_Balloon_Rising_ANIM.anim`. Other animations have root tracks too, but none on objects that code places.

### Renamed particle properties in animations

Unity 2022 renamed some particle settings but does not update animation clips that drive them. Those tracks are ignored without a message, so the particle system keeps the value saved in the scene. The hose's steam and ice have a saved rate of 0, so they never appeared.

| Unity 4 name in the `.anim` | Name now |
|---|---|
| `EmissionModule.rate.scalar` | `EmissionModule.rateOverTime.scalar` |
| `ShapeModule.radius` | `ShapeModule.radius.value` |

Fixed only in the four hose clips (`VFX_Hose_*`). About 80 other clips still use the old names; `grep -rlE "EmissionModule\.rate\.|ShapeModule\.radius\s*$" --include="*.anim" port/Assets` lists them.

### Two colliders in the same place

When two colliders overlap exactly, which one a raycast reports first is not defined. In a test of the popup below, one copy lost all 400 taps and an identical one lost none. NGUI sends the tap only to that object, not to its parents.

The "Play the game to level up" popup on the dashboard copies a child's collider onto itself, so both sit in one place, and only the popup itself closes on a tap. `TutorialInstructionBox.cs` now turns the child's collider off after copying it. No other tutorial popup uses its own child as the target.

### Camera

`WebCamTexture.devices` is empty until the player has allowed the camera, and asking for the list is what opens the permission dialog. Code that checks the list straight away concludes there is no camera. Wait for `Application.RequestUserAuthorization(UserAuthorization.WebCam)` first.

On Metal, camera textures are upside down (`videoVerticallyMirrored`). Rotated to portrait, that looks like a left-right mirror. `ChangeTextureOnMessage.cs` flips the texture coordinates. `GetPixels32` already returns the right way up, so the code that reads QR codes needs no flip.

### Duplicate IDs in a file

Unity 4 accepted two objects with the same ID in one prefab. Unity 2022 then drops the whole asset without a clear message. The audio system, `FabricAudio.prefab`, disappeared this way. `tools/recovery/dupids.py` finds duplicates.

## iOS scene lifecycle

iOS 27 closes apps built with its SDK that don't use UIScene, and Unity 2022.3.62f3 doesn't. `Plugins/iOS/FurbyScene.mm` adds a scene delegate that passes events on to Unity, and `FurbyBuild.cs` adds the manifest to `Info.plist`. If you upgrade Unity, check whether it already does this, and remove one of the two.

## Decompiler damage

Some coroutines lost variables captured by lambdas. Five files were repaired by hand: hose, hair salon, blender hints, slang and toy replies. More may exist in screens nobody has tested yet.

## What was replaced

| Original | Now |
|---|---|
| armv7 native code, 56 functions | `Plugins/iOS/FurbyNative.mm`. Microphone permission, headphones and volume are real; the rest are stubs. |
| Shaders, exported as blanks | 45 shaders rewritten as HLSL. Originals are in `reference/shaders` (private repository only); `tools/recovery/shview.py` prints one in short form. |
| Theora video player | Unity's `VideoPlayer` behind the same class, `MMT/MobileMovieTexture.cs`. Videos become H.264 on import. |
| 315 asset bundles in Unity 4 format | Normal project assets, loaded by `AssetBundleHelpers.cs` |
| `PlayMaker.dll` calling removed Unity features | Patched copy that uses `LegacyUnity.dll` |
| About 50 PlayMaker actions for multiplayer, location and old GUI | Removed. No scene or prefab used them. |
| Direct use of `Input` | `FurbyTest`, which falls back to `Input` |
| Online services | On, with a new server. See [SERVER.md](SERVER.md). |
| Apple purchases | `Unibill/Impl/FurbyFreeStore.cs`: everything is free and Apple is not involved |
| Skipped certificate checks in `WWWHttpRequest.cs` | Removed. iOS checks the certificate. |
| Analytics | Off |
| Jump to the title screen when leaving the app | Removed from `FurbyScreenSwitcher.cs`. The original did it on five screens, including the dashboard, to look for the toy again. |

Details that matter when changing these:

- `ComAirReceive` must return `-1` for "no signal". 0 looks like real data from a toy.
- C# reads a native `bool` as four bytes, so those functions return `int`.
- The game refuses to continue unless the phone is at full volume. `_setHardwareVolume` satisfies that check without changing the real volume.
- A missing or broken video must still report "finished", or the game waits forever. `MobileMovieTexture` does this after a short time.
- Video sound is off in the player because the game plays it separately.
- Fur needs an alpha channel in the framebuffer.
- The balloon shader normalises a value the original didn't. The result matches the original as seen in the tutorial video.
