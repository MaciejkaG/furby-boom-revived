# How the game is organised

Paths are relative to `port/Assets/`. The game has about 2,460 C# files, all decompiled. Most are libraries.

## Code

| Folder | Contents |
|---|---|
| `Scripts/Assembly-CSharp/Furby/` | The game itself |
| `Scripts/Assembly-CSharp/Relentless/` | The studio's shared framework: events, screens, saves, network, localisation |
| `Scripts/Assembly-CSharp/HutongGames/` | PlayMaker actions |
| `Scripts/Assembly-CSharp/` (loose files) | NGUI (`UI*`), 2D Toolkit (`tk2d*`), FingerGestures (`TB*`), effects, assorted game scripts |
| `Scripts/Assembly-CSharp/MMT/` | Video player, rewritten for the port |
| `Plugins/Assembly-CSharp-firstpass/` | Libraries compiled first, plus `FurbyTest.cs` |
| `Plugins/*.dll` | PlayMaker (patched), Fabric audio, HOTween, SuperSplines, QR readers, Unibill |
| `Plugins/iOS/` | Native code written for the port |
| `Editor/` | Build script and checks, all written for the port |

## Main ideas

**Globals.** `FurbyGlobals` gives access to the player, wallet, screen switcher, libraries and settings.

**Events.** Almost everything talks through `GameEventRouter.SendEvent(SomeEnum.Value)`. Listeners often live on scene objects, with event names stored in the scene. A C# search alone won't find those; search the `.unity` and `.prefab` files as well.

**Screens.** Each screen is a scene. `FurbyGlobals.ScreenSwitcher.SwitchScreen("Name", storeBack)` loads one, and `BackScreen()` returns. All 52 scenes are in the build list; `Main.unity` comes first.

**Flows.** A screen usually has a `*Flow` or `*GameFlow` class whose coroutine runs it from start to finish, for example `IncubatorGameFlow`. If a screen hangs, look for the step that is waiting there.

**Saves.** `GameDataStoreObject` holds three slots plus global data, written to PlayerPrefs by `PersistedDataStore`. `GameDataStore` upgrades old save versions and encrypts the data.

**Online.** `SetupNetworking` asks the server for the time; if that works, the game counts as online. Calls go through `RESTfulApi` to `WWWHttpRequest`. Server addresses are stored in `Main.unity` and `TitlePage.unity`. The other side is in `server/`; see [SERVER.md](SERVER.md).

**With or without a toy.** `FurbyGlobals.Player.NoFurbyOnSaveGame()` decides between two versions of many screens. The toy versions send tones through `ComAirChannel`, which gets no reply in this port.

## Assets

| Folder | Contents |
|---|---|
| `Furby/Scenes/` | Scenes: `Main`, `Incubator`, `MiniGames`, `Screens`, `Utilities` (care stations, bath, juice bar) |
| `OldBundles/` | Contents of the 315 original asset bundles: playroom items, baby fur patterns, accessories |
| `Resources/OldBundles/` | Index with one small asset per original bundle path, pointing at its main item |
| `Resources/OldVideos/` | The 15 tutorial videos |
| `Resources/dictionary`, `food`, `singalong`, … | Items loaded by name |
| `StreamingAssets/` | Adult Furby textures and help pictures |
| `Shader/`, `Resources/shaders/` | Shaders, rewritten from the originals |

## Where features live

| Feature | Scene | Code in `Furby/` |
|---|---|---|
| Title, saves | `Screens/Dashboard/TitlePage`, `Screens/SaveSlotSelect` | `SaveSlotSelect/` |
| Dashboards | `Screens/Dashboard/Dashboard` | `Dashboard/`, `DashboardFlow.cs` |
| Sick bay, toilet, hose | `Utilities/SickBay*`, `PoopStation*`, `Firehose*` | `Utilities/` |
| Pantry, juice bar, bath | `Utilities/Pantry_v03`, `Blender`, `Salon2` | `Utilities/` |
| Eggs, hatching | `Screens/Eggs`, `Incubator` | `EggCarton/`, `EggTransfer/`, `Incubator/` |
| Playroom | `Screens/Nurture/Playroom` | `Playroom/` |
| Furball | `MiniGames/FurBall3` | `Furball*.cs`, `FurBall*.cs` |
| Hide & Seek, Singalong | `MiniGames/HideAndSeek`, `MusicGame` | `MiniGames/` |
| City | `Screens/Neighbourhood` | `Neighbourhood/` |
| Mail | `FurMail` | `Scripts/FurMail/` |
| Shop | opens over the dashboard | `ShopLogic.cs`, `InAppShopItem.cs`; `Relentless/RsStoreMediator.cs` |
| Settings from the server, banners | at start | `GameConfigDownloader.cs`, `BannerAdController.cs` |

Sick bay, toilet and hose have `_original` and `_crystal` variants for the two visual themes.
