# Rendering on a second machine

A brief for a Claude Code session running on a Mac with a fast graphics chip and at least 32 GB of memory. The folder it was started in is called *the folder* below. The code comes from this repository; nothing else has to be copied.

## Rules

- Work only inside the folder. Read, list and change nothing elsewhere on the computer. Leave any Blender already installed alone.
- Install nothing outside the folder. If something needs that, ask first.
- Do not commit or push. Read from GitHub only, and keep it to a clone and a few pulls.
- Put nothing personal in any request to an outside service.
- No people in any picture, and no music. Both are directions for this film.
- Run long steps in the background with a log, and read the log. Never run two heavy steps at once.
- Fix small faults in your copy and keep going. Keep each fix minimal, and save it as a patch in `fixes/` in the folder so it can go back into the repository. Never leave out a building, the planting or the quay to get past an error: say so instead.
- Say briefly how it stands after each step, with times.

## 1. The machine

```bash
sysctl -n machdep.cpu.brand_string hw.memsize; df -h .; pmset -g batt
```

Stop and say so if there is less than 32 GB of memory or 40 GB of free disk.

## 2. The code

```bash
git clone --depth 1 --branch claude/eloquent-lamport-3ip2o5 https://github.com/ConFrantzeskos/Portolago-Leros.git repo
```

Read `repo/pipeline/vision/README.md`.

## 3. Two Python environments

Blender runs here as the Python package `bpy`, exactly 4.5.18, which needs Python 3.11. Blender 5 will not do: the renderer uses parts that version 5 changed, and its pictures would not match those already made.

Use `uv`. If it is not installed, put it in the folder only:

```bash
curl -LsSf https://astral.sh/uv/install.sh | env UV_INSTALL_DIR="$PWD/tools" UV_NO_MODIFY_PATH=1 sh
```

Keep its Pythons and its cache in the folder too, with `UV_PYTHON_INSTALL_DIR=$PWD/tools/python` and `UV_CACHE_DIR=$PWD/tools/cache`. Then:

```bash
uv venv --python 3.11 bl
uv pip install --python bl/bin/python bpy==4.5.18 numpy==1.26.4 numba==0.68.1 pillow==13.0.0 shapely==2.2.0 openexr==3.5.5
uv venv --python 3.13 reelenv
uv pip install --python reelenv/bin/python numpy==2.5.5 numba==0.68.1 pillow==13.0.0 scipy==1.18.1 shapely==2.2.0 opencv-python-headless==5.1.0.95 imageio-ffmpeg==0.8.2 fonttools==4.69.1
```

Where a version has no wheel for this machine, take the nearest and say which; `bpy` alone must match. `bpy.app.version_string` has to read `4.5.18 LTS`, and `device()` in `shoot.py` has to return `METAL`.

## 4. Surfaces, skies and plants

About 1.6 GB, all CC0 from Poly Haven, each file checked against its MD5.

```bash
cd repo && ../bl/bin/python pipeline/vision/fetch.py work/vision/assets
```

## 5. The town

From the folder:

```bash
mkdir -p town
bl/bin/python repo/pipeline/vision/wardrobe.py -- town/wardrobe.blend
bl/bin/python repo/pipeline/vision/town.py -- town/town.blend
```

The first build ends by saying that the far hills are still smooth and names the command that shapes them. Run that with `reelenv/bin/python`, with its four files in `town/`, then build the town a second time. Expect about 1,600 objects and a file of about 1.3 GB.

The town has been built in stages on Linux, never from nothing in one go, so expect a snag or two.

## 6. The pictures

`git -C repo pull`, then from the folder:

```bash
bl/bin/python repo/pipeline/vision/farm.py town/town.blend out test
```

The first picture waits several minutes while the renderer compiles itself for the graphics chip. `out/test` then holds seven developed pictures and one full-size key picture, and `out/farm.log` the seconds each took. Look at every picture against the five points at the top of `REALISM.md`. Look above all for anything that belongs to the building of the town and not to the town: ground or plants through floors and walls, missing buildings, bare white or magenta surfaces, windows without rooms, lamps burning by day. Report what you see, with times, and send the pictures to the user.

If they hold up, start the long run in the background:

```bash
bl/bin/python repo/pipeline/vision/farm.py town/town.blend out film alive walks views stills
```

It can be stopped and started again at any time and keeps what is finished. Clips are built beside it. The film needs about 155 key pictures and the walks about 450. If a full-size one took under 40 seconds, render the film alone first with `samples=128 dense=2`, which puts a second key picture between every two and gives cleaner motion, then the rest with the defaults.

Each finished clip leaves a sheet of frames in `out/review`. Look at every sheet. A shot fails for doubled edges, smears, a jump in brightness, a cropped subject, or anything later than the year on its caption. To redo one, delete its folder in `out/keys` and its clip, and run `farm.py` with its name. Keep a list of what failed and why.

`alive` makes what moves by itself: the marsh, the basil, the loaf, the flying boat, the cars and the flag. It lays them into `lago-02`, `lago-05`, `lago-06`, `lago-09`, `lago-18`, `lago-29`, `lago-33` and `lago-35`. Its messages go to `out/alive.log`.

## 7. The film and the page

Once every clip is in `out/keys/clips`, pull again, then, from the folder:

```bash
export PATH="$PWD/out/tools:$PATH"
reelenv/bin/python repo/film/short/score.py out/film.wav
reelenv/bin/python repo/film/short/cut.py check out/keys/clips
reelenv/bin/python repo/film/short/cut.py film out/keys/clips out/page --sound out/film.wav
reelenv/bin/python repo/film/short/buildings.py out/keys/clips out/page
reelenv/bin/python repo/film/site/pack.py out out/page
```

`check` names any shot that is missing or too short. Add `--tongue it` or `--tongue el` and another output folder for the titles in Italian and Greek. There is no music in any of it, and none is to be added.

Watch every film from beginning to end before calling it finished: at each cut, whether the light jumps; under each caption, whether it can be read and whether what it says is in the picture. `film/short/script.md` holds every caption with its shot. Then open `out/page/index.html?check` in a browser, which lists anything the page asks for and cannot find.

Tell the user where the finished films are, how long each is, what failed and was made again, and what is still not good enough.
