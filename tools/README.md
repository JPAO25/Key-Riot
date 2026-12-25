# How Key Riot's music and art are made

Everything in `audio/`, `img/` and `songs.json` comes out of these scripts. You don't need them to play or change the game's code, only to regenerate or extend its songs and pictures.

## Setup

You need Python 3.13 (for the matching `bpy` build), `ffmpeg` and ImageMagick (`convert`). Then, from this folder:

```sh
pip install -r requirements.txt
mkdir -p build
python3 -c "from fontTools.ttLib import TTFont; f=TTFont('../dela.woff2'); f.flavor=None; f.save('build/dela.ttf')"

# Human base mesh, face shapes and skeleton (CC0). Only the data files are read; the add-on is never run.
git clone --depth 1 https://github.com/makehumancommunity/mpfb2

# Voice model, needed only for the sung track, "Hold the Light"
curl -L -o build/kokoro-v1.0.onnx https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
curl -L -o build/voices-v1.0.bin https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
```

Work files go in `build/`, which git ignores.

## Songs

```sh
python3 music.py        # Midnight Arcade, Voltage Riot, Rooftop Rain
python3 songs2.py       # Hold the Light, Sunday Strut, Night Courier, Marble Floors, Iron Overture
python3 songs4.py       # the four Hawaiian reggae songs, Glitter Bomb, Solar Drift, Thunder Alley, Corner Store
python3 songs5.py  # the 30 World Tour songs: two more for each first album, and all of country, jazz, Latin, arcade and orchestral
python3 songs6.py  # thirty more, three for each album
python3 songs7.py  # thirty more for the Festival Tour, three for each album
python3 build_songs.py  # merge the charts into ../songs.json, in album order
python3 loudness.py     # store how much to turn each song up or down, so all play equally loud and none clips
python3 duels.py        # write the duel phrases for every song to ../duels.json (or name the songs to redo)
python3 teasers.py      # find each song's 5 second sample for the menu; redo it whenever an MP3 changes
python3 pack_page.py    # optional: a smaller copy of the audio for a host with tight limits, in build/page
python3 check_sync.py   # measure how closely the finished audio matches the charts
```

`songs2.py`, `songs4.py` and `songs5.py` also take names, such as `python3 songs4.py corner solar`. Set `CHARTS=1` to skip writing audio.

- `music.py` holds the synthesizers, drums, mixing and the code that turns a score into five difficulty charts.
- `songs3.py` is a library of island instruments used by `songs4.py`. The first versions of three reggae songs are still in it, unused.
- `songs5.py` describes each song as chords, melody and band, and has the extra instruments (pedal steel, trumpet, accordion, koto, strings and more).
- `songs6.py` and `songs7.py` use the same notation as `songs5.py` for thirty more songs each.
- `duels.py` picks four notes that fit each song's backing track, and cuts phrases out of its tune on five difficulties. It reads the finished audio and charts, so run it last.
- `sing.py` turns spoken syllables into sung notes.

Each song is written once, as a score. The audio and the note charts both come from it, which is why they line up. Rebuilding gives the same charts; a few tracks differ very slightly in their drum noise.

## Pictures

```sh
python3 stage.py .8334 18 all   # stage, light layers and crowd
python3 logo.py && python3 notes.py && python3 badge.py
python3 album.py pop 800 56     # covers: island, pop, electro, rock, hip, country, jazz, latin, arcade, orch
python3 venues.py paris 1 40    # a tour stage: honolulu, nashville, neworleans, mexico, newyork, london, paris, berlin, tokyo, vienna; or crowd
./pack_stage.sh                 # convert all of the above into ../img

for s in round diamond slab hex; do python3 notes.py $s; done   # the key shapes for the other four boards
python3 pack_keys.py            # put them on one sheet, ../img/keys.webp

python3 cast.py nova            # a hero with every item: nova, riff, koa, dazzle, scratch
python3 cast.py nova anim       # the same hero's strumming and fretting poses
python3 cast.py nova new        # only the 24 pieces in gear2.py and gear3.py (or name the ones to make)
python3 villain.py woof a       # a boss portrait: a = calm, b = attacking
python3 villain.py woof play    # the same boss full length, strumming their own instrument (solo = the big pose)
python3 pack.py                 # build the hero, gear and boss images in ../img
```

Rendering is on the CPU. On two cores, a hero takes about 10 minutes, plus 5 for the playing poses. For a quick look, try `python3 cast.py riff test g_cap f_star i_start b_wings`, with `-` for any slot you want empty.

- `human.py` loads the base mesh, shapes it, and poses its skeleton.
- `hero3d.py` has skin, hair and eye materials; `perf.py` adds hair, beards and simulated clothing.
- `cast.py` defines the five heroes, their outfits and all the gear. `villain.py` does the same for the bosses.
- `pack_icons.py` bundles the small pictures in `icons/` into `../icons.js`. The two packing scripts above run it for you.
- `gear2.py` adds the World Tour gear, `gear3.py` the Festival Tour gear, and `venues.py` builds the ten stages.
- `shapes.py` has helpers for the badge.

Backing tracks are saved at 128k and lead tracks at 112k. Set `RATE` to use one bitrate for both. The playable page on claude.ai may hold 512 files and 256 MiB, which is less than the songs need, so it uses the copy made by `pack_page.py`: one file per song, at 96k and 80k. The game plays either kind.
