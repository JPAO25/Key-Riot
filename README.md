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

On a phone or tablet, tap the lanes, and tap the ability and Pause buttons.

In 2-player mode, Player 1 uses WASD or DFJK and Player 2 uses the arrows. If the sound and notes feel out of step, for example on Bluetooth headphones, use **Settings > Calibrate**.

## What's in it

- 106 original songs on ten genre albums, each about 1:30 to 2:10
- Click a song in an album to hear its best 5 seconds
- Easy, Medium, Hard, Very Hard, and a colour-only Expert
- **World Tour**, a story mode: ten cities, each with its own stage, gigs and a boss, played as four tours that get harder. The Club Tour is for any difficulty. The Arena Tour brings new songs and tougher bosses, on Medium or higher. The Festival Tour is open-air shows with 30 songs of its own. The Stadium Tour is ten face-offs on Hard or higher, with a song the boss picks. There are 348 stars to collect
- Boss fights staged as a band face-off: your hero and band against the boss and theirs, with ten bosses and ten attacks. A boss down to its last 40% turns furious and attacks more often
- **Call and response duels** on every song, against any boss: it plays a phrase, you play it back by ear, then you improvise one it has to copy. Easy and Medium light up the keys as the boss plays; Expert leaves you only your ears
- **Five boards** to play on, picked in Settings: Highway (the classic road), Lanes (wide and straight, with big touch pads), Fan (lanes that fan out to a curve), Split (two lanes for each thumb) and Rise (notes climb to keys at the top)
- Solo and 2-player versus on one keyboard, and touch on phones and tablets
- Five heroes with levels, 45 pieces of unlockable gear (24 of them hard to earn), 25 badges each, and abilities that cancel boss attacks
- Optional effects: boosts and traps

Progress is saved in the browser's local storage. The game loads nothing from other sites, and sends nothing anywhere.

## Files

| Path | What it holds |
|---|---|
| `index.html` | Page, menus and styles |
| `icons.js` | The note and gear pictures in one file, made by `tools/pack_icons.py` |
| `tables.js` | Lanes, timing windows, difficulties, albums, bosses, effects, saved settings |
| `heroes.js` | Heroes, gear, badges, XP, abilities and the Character menu |
| `tour.js` | World Tour stops, story, map, stars and unlocking. Songs added to an album in `tables.js` join the Arena Tour by themselves, unless a stop lists them under `fest` for the Festival Tour |
| `duel.js` | The boss face-off scene: both bands, spotlights, attacks |
| `answer.js` | Call and response duels: turns, the four playable notes, judging your solo, and the turn display |
| `boards.js` | The five boards: where the lanes run, the keys, touch, and the pictures in Settings |
| `game.js` | Audio clock, judging, scoring, drawing, input |
| `songs.json` | Song details, note charts and lyrics |
| `duels.json` | Four notes and a set of phrases for each song, made by `tools/duels.py` |
| `teasers.json` | Which bytes of each song's MP3s hold its 5 second sample, made by `tools/teasers.py` |
| `audio/` | Two MP3 stems per song: `-back` and `-lead` (the lead ducks when you miss) |
| `dela.woff2`, `barlow-500.woff2`, `barlow-600.woff2`, `barlow-700.woff2` | Fonts, with their licences in `OFL-DelaGothicOne.txt` and `OFL-Barlow.txt` |
| `LICENSE` | The MIT License |
| `tests/` | Checks on the documents, data, pictures and saved scores. Run `node --test tests/*.mjs` (Node 22 or newer) |
| `img/` | Stage, notes, heroes, bosses and covers, rendered in Blender |
| `tools/` | The Python scripts that make the songs, charts and Blender art; see [tools/README.md](tools/README.md) |

Each chart entry in `songs.json` is `[seconds, lane, hold length]`, and `gain` evens out the loudness between songs. Every MP3 opens with a short marker spike 0.4 s before beat one, which the game uses to measure and cancel the browser's MP3 padding.

## Credits

- Human base mesh for the heroes and bosses: [MakeHuman / MPFB](https://github.com/makehumancommunity/mpfb2) assets, CC0
- Vocals on "Hold the Light": synthesized with [Kokoro](https://github.com/thewh1teagle/kokoro-onnx) voices
- Fonts: Dela Gothic One and Barlow, both bundled, under the SIL Open Font License

## License

Key Riot's code, songs and pictures are free to use, change and share under the [MIT License](LICENSE). The two fonts keep their own license, the SIL Open Font License.
