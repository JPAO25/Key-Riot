# Key Riot

A keyboard rhythm game in the browser, in the spirit of Guitar Hero. Notes ride a highway toward a concert stage; hit them on the beat.

![Key Riot album covers](img/cover_rock.webp)

## Run it

There is nothing to install or build. The game loads its songs with `fetch`, so it needs a local web server (opening `index.html` directly from disk won't work):

```sh
git clone https://github.com/JPAO25/Key-Riot.git
cd Key-Riot
python3 -m http.server 8000
```

Then open <http://localhost:8000>.

## Controls

| Action | Keys |
|---|---|
| Hit notes (left, down, up, right) | Arrow keys, plus WASD or DFJK (choose in Settings) |
| Use your hero's ability | Space (Player 2: Enter) |
| Pause | Esc or P |

In 2-player mode, Player 1 uses WASD or DFJK and Player 2 uses the arrows. If the sound and notes feel out of step, for example on Bluetooth headphones, use **Settings > Calibrate**.

## What's in it

- 16 original songs on five genre albums, each 1:30 to 2:00
- Easy, Medium, Hard, Very Hard, and a colour-only Expert
- Solo, boss battles against five bosses, and 2-player versus on one keyboard
- Five heroes with levels, 21 pieces of unlockable gear, 15 badges each, and abilities that cancel boss attacks
- Optional effects: boosts and traps

Progress is saved in the browser's local storage.

## Files

| Path | What it holds |
|---|---|
| `index.html` | Page, menus and styles |
| `tables.js` | Lanes, timing windows, difficulties, albums, bosses, effects, saved settings |
| `heroes.js` | Heroes, gear, badges, XP, abilities and the Character menu |
| `game.js` | Audio clock, judging, scoring, drawing, input |
| `songs.json` | Song details, note charts and lyrics |
| `audio/` | Two MP3 stems per song: `-back` and `-lead` (the lead ducks when you miss) |
| `img/` | Stage, notes, heroes, bosses and covers, rendered in Blender |
| `tools/` | The Python scripts that make the songs, charts and Blender art; see [tools/README.md](tools/README.md) |

Each chart entry in `songs.json` is `[seconds, lane, hold length]`. Every MP3 opens with a short marker spike 0.4 s before beat one, which the game uses to measure and cancel the browser's MP3 padding.

## Credits

- Human base mesh for the heroes and bosses: [MakeHuman / MPFB](https://github.com/makehumancommunity/mpfb2) assets, CC0
- Vocals on "Hold the Light": synthesized with [Kokoro](https://github.com/thewh1teagle/kokoro-onnx) voices
- Fonts: Dela Gothic One (bundled) and Barlow (Google Fonts), both under the SIL Open Font License
