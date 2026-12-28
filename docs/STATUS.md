# Status

Last updated 28 December 2026, game version from build 18, on an iPhone 15 Pro with iOS 27.2.1. Everything was tested in the mode without a Furby toy.

## Works

Seen working on the phone:

| Area | Checked |
|---|---|
| Start | Title, first-time setup, save slots, saving across restarts |
| Main dashboard | Meters, pause menu, popups, purchase confirmation dialog |
| Furby care | Sick bay, toilet (lid only), shower hose (snowflakes in cold water, steam in hot; build 21), pantry |
| Eggs | Buying from virtual friends, carton, incubator, hatching |
| Baby | Naming, dashboard, playroom, decorating (wallpaper) |
| Bath and juice bar | Start to finish, including score and reward |
| Mini-games | Furball, Hide & Seek and Singalong start and respond to touch |
| Menus | Settings, How to Play, city picker, city towers, shop opens |
| Leaving the app | The dashboard stays open when you switch to another app for 30 seconds and come back (build 23). It used to jump to the title screen. |
| Tutorial videos | Play with captions and a close button |
| Disable Ads | New option in Settings > Preferences, not in the original. One setting for all saves (`GlobalGameData.m_AdsDisabled`, off by default), kept across a restart. The "Buy Furby Boom" adverts on the dashboard and toy choice screens disappear, and 20 screen changes showed no loading-screen advert. Buy buttons inside dialogs stay. |

### Online features

Seen in the iOS Simulator with the game talking to the server in `server/`, running on the same Mac:

| Feature | Checked |
|---|---|
| Server time, country, settings | Downloaded at start and stored in the save |
| FurMail | Button lights up, inbox lists the messages, a message opens, read messages stay read |
| Crystal Upgrade | Shown at $0.00, bought, approved by the server. The look changes and stays after a restart. |
| Fast forwards | All three packs shown at $0.00. The small one was bought; it cut an egg from 5 hours to 30 seconds. |
| Banner | Appears on the title screen at the fifth visit |
| Server unreachable | The game starts and plays as offline |

On the phone, the game starts and plays with networking on, connects over HTTPS and keeps its saves. **FurMail works there with the real server** at `furbyserver.gomola.dev`: the button lit up and a message opened. The other online features have not been seen on the phone yet.

## Doesn't work

| Feature | Why | Where to start |
|---|---|---|
| Connecting a Furby toy | It talks through sound with a native library called ComAir, which existed only as armv7 code. Replaced by stubs that report "no signal". | `ComAir*` in `FurbyNative.mm`; `Furby/ComAirChannel.cs` |
| Microphone level | Same reason. Always reports silence. | `MicrophoneMeter_*` in `FurbyNative.mm` |

The original armv7 ComAir code still has its symbol names and is about 50 small functions, so porting it from the IPA looks possible.

## Not tested

- **Closing the "Play the game to level up" popup** on the dashboard. Taps on it could be lost; fixed in `TutorialInstructionBox.cs`, not yet seen on the phone. It appears once per save, so it needs a save that has not reached it.
- **QR scanner fixes.** The first visit said the device had no camera while iOS was still asking for permission, and the picture was mirrored. Fixed in `EggHuntFlow.cs`, `EggProductUnlockingLogic.cs` and `ChangeTextureOnMessage.cs`, not yet seen on the phone. The permission question only comes back after a reinstall or a reset of all location and privacy settings. Reading a real code is untested too.
- **Leaving the app for hours.** iOS may still close the game to free memory. It then starts from the title screen, with the save intact. Toy choice and the save slot screen got the same fix as the dashboard but were not checked.
- **Online features other than FurMail on the phone with the real server.** See [SERVER.md](SERVER.md).
- **Other online parts:** "Restore Purchases", tapping the banner, the iPad banner, the two larger fast forward packs, mail for players with a baby or a golden baby, and a server that is very slow instead of down.
- **A first hatch in one go.** The first hatch in a save should play a video and then open naming. Hatching works, naming works, and other videos finish properly, but the full sequence has not been seen since the video fix. Needs a new save.
- **Loading-screen adverts after the position fix.** The artwork sat 40 units too low, leaving a black strip with the heading in it. Fixed in `UpsellMessagingHandler.cs`, not yet seen on the phone. The offset is in the original data too, so this is a deliberate difference. An advert appears about every tenth screen change in a save without a toy; there are three.
- **App icon on the phone.** Build 19 replaces the default Unity icon with `port/Assets/AppIcon/AppIcon.png`, set for all iOS sizes in `ProjectSettings.asset`. Checked in the built app, not yet installed. The source image was only 200 px, so the 1024 px version is enlarged and soft.
- **Parts of "Disable Ads":** the Crystal popup staying away at every 20th dashboard visit, turning ads back on in build 18, and the label text in 18 languages (not checked by native speakers).
- Any mini-game played to its end
- Toilet flush, sending eggs as gifts, buying from the shop, decorating anything except wallpaper
- Voice changer, translator and dictionary
- Neighbourhoods beyond the first one; seasonal and crystal themes
- Sound quality. Only volume was checked.
- iPads, other iPhones, and older iOS versions. The build allows iOS 15 and later.

## Known, not fixed yet

- **Particle effects in 78 other animation clips** still use setting names that Unity 2022 ignores, so some effects may be missing or run constantly. Among them: incubator, sick bay, singalong, egg hatching and city towers. The fix is the same rename as for the hose; see "Renamed particle properties in animations" in `PORTING_NOTES.md`. Each screen needs a look afterwards.
- **Crystal theme hose:** its clip got the same rename, but it has not been seen on the phone.

## Known and left alone

- **"This costs real money" texts** in the shop and incubator, and one notice at the first start, are the original ones. They are no longer true.
- **Log lines about the headers `Content-Length` and `Date`:** the original code sets them itself; Unity 2022 ignores that.
- **`NullReferenceException` in `NotificationOfAttention.OnDestroy`** when leaving a dashboard: the original cleans up something it never set up.
- **Black bars above and below:** the original limits itself to a 2:3 shape. Stretching would cut off buttons.
- **`ArgumentNullException: enumType`** in the juice bar and a few other scenes: an event row in the original data is set to "None".
- **`NullReferenceException` in `RewindFlowStageOnQuit`** in the bath: an empty link in the original scene.
- **`AudioSource … getWaveData` messages** from `Fabric.ModifiedVolumeMeter`.
- **46 errors in a full export** (0 when Unity reuses its cache): the ones examined were a collision mesh that can't be made convex (`GLOBAL_plane_GEO`) and food prefabs with a script that is missing from the recovered project (492 references; see `tools/inspect/missing.py`). Food works anyway.
