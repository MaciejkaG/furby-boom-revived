# Testing on the phone

The game can be played from the Mac, with nobody touching the phone. `tools/launch.sh` starts it with `FURBY_TEST=1`, which turns on `FurbyTest.cs`. That script caps the volume and plays touches sent from the Mac. Started from its icon, the game ignores all of this.

## Tools

| Command | Does |
|---|---|
| `tools/launch.sh <n> <secs>` | Starts the game. Run it in the background; it stops the game when the time is up. |
| `tools/open.sh <n> <slot>` | Waits for launch `<n>`, then goes from the title to that save's dashboard |
| `tools/touch.sh <shot> "x1 y1 x2 y2 secs" ...` | Plays touches in order, waits, then takes a screenshot |
| `tools/strip.sh <out> <shot> <shot> ...` | Joins screenshots side by side into `work/shots/<out>.png` |

A tap has the same start and end point and lasts about 0.15 seconds. A drag has different points. Holding uses the same point for longer. With no touches, `touch.sh` only takes a screenshot. `WAIT` sets the seconds before the screenshot, 4 by default:

```bash
WAIT=8 tools/touch.sh dashboard "588 1300 588 1300 0.15"
```

`touch.sh` saves a full-size `<shot>.png` and a small `<shot>_s.png`, 800 pixels high.

## Coordinates

Touches use full screenshot pixels from the top left. On the iPhone 15 Pro that is 1179 × 2556. Multiply a position in the small screenshot by 3.195. The game fills roughly y 395 to 2160; the rest is black. All positions below are for this phone.

| Screen | Target | x, y |
|---|---|---|
| First screen | Slide to communicate | drag 121,1473 to 1180,1473 in 0.8 s |
| Title | Play | 588, 1600 |
| Save slots | GAME 1, 2, 3 | 278 / 588 / 902, 1693 |
| Save slots | Settings, help | 120 / 1075, 2035 |
| Toy choice | Play without a Furby | 340, 1590 |
| Any | Back or pause, top left | 125, 480 |
| Pause menu | Home or Playroom | 588, 924 |
| Main dashboard | Sick bay, toilet, hose, pantry | 205 / 478 / 745 / 1022, 1805 |
| Main dashboard | Arrow to baby | 1072, 930 |
| Bottom bar | Shop, eggs, friends, city | 110 / 320 / 485 / 745, 2055 |
| Egg carton | Get eggs | 675, 605 |
| Baby dashboard | Games, bath, juice | 250 / 588 / 924, 1785 |
| Games list | First card, next card | 588 / 1090, 1350 |
| Playroom | Paint, games, bath, juice | 135 / 425 / 725 / 985, 2060 |
| Baby naming | Confirm | 945, 1960 |
| Tutorial video | Close | 1078, 768 |

## Things that waste time

- **Taps during loading are lost.** After opening a screen, take a screenshot before the next step.
- **Tutorial videos** play the first time a save opens a feature, for up to about 40 seconds. The close button only appears if that video was seen before.
- **Eggs** need holding and rubbing, not tapping.
- **Sick bay** items take taps. Pantry food must be dragged.
- **Bath tools** touch the baby above and to the right of the finger, and stay where you drop them.
- **Solid-coloured eyes** in a screenshot are usually a blink. Take another one.
- For flicker or movement, use `WAIT=0` several times and compare with `strip.sh`.

## Saves

There are three slots, stored in PlayerPrefs on the phone. GAME 1 is the owner's. GAME 2 (baby Day-Bay, one egg in the carton) and GAME 3 (baby Tay-Bay) were made for testing; later on 28 December 2026 GAME 3 was found empty. Installing a new build keeps them; uninstalling the app deletes them.
