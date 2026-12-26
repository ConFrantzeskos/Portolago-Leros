# The free walk: a trial in Unreal

26 December 2026. **The engine opens and works on the M5**, and the owner is making the project now. It is called `PortolagoUE` and its folder is `PortolagoUE` in the `Portolago` folder of the M5, beside `repo` and not inside it. The advice given for it was: Game, the First Person template, Blueprint, Desktop, Maximum quality, no Starter Content. Look at what is there and use it. Don't start a second project.

The owner gives all three of you on that Mac leave to work the engine in full: Codex, Antigravity and the renderer. The trial is the one in `pipeline/vision/FREE_WALK.md`. **It comes after the first version of the page.** The M5's screen chip belongs to the page's pictures until they are done.

## What the trial has to answer

One place, the market with its court and the street before it, walked through on the M5. Not the town. Four answers decide whether the town follows:

1. **The light.** The same view from the engine and from our renderer, side by side. Does the engine's hold up?
2. **The speed.** Frames a second on the M5 at 1920 × 1080 and at 2560 × 1440, walking through the gate and round the court.
3. **The size.** The finished program in gigabytes.
4. **The labour.** Hours for this one place, and what of it need not be done again for the next.

A plain "no" to any of them is a good result. Say it early.

## Why the market

It has a street, a gate, a covered ring, an open court, a stair and a view, and no glass worth mentioning. Its shape has just been put right against the photographs of the 1930s. And there is a photograph from 1936 with a solved camera (`market`, view `print-1936`), so the engine can be laid over the real thing and not only over our own picture of it.

## Who does what

| | |
|---|---|
| Antigravity, one agent, from 01:15 | Step 0 at once. Every other agent stays on B18, the page's words. Later step 6 and the labels in step 7. |
| Codex, from 01:15 | The cold read of the page first. Then steps 2 to 5, and step 1 as far as the builder has not done it. |
| Builder | Step 1, the export out of Blender (begun). Any correction to the building itself, and the word on when the page's pictures are done. |
| Renderer (Claude on the M5) | The page's pictures first. It may help with the engine whenever its own work leaves the chip free, and it is the one who says when that is. |

You are both on the same Mac, and it draws pictures day and night. So:

- **Only one of you has the engine open at a time.** Before you open it, write your name and the time into `walk/BUSY` in the engine's own folder, and delete the file when you close it. If the other's name is there and older than three hours, ask in your notes before you take over.
- **While `out/page` is still being filled, the engine is open only for short steps** (an import, a look). No light building, no speed test, no packaging. Shader compiling takes every core it can get: hold it to a few, and say how you did that.
- If the renderer runs short of memory, the engine is closed, not the render.

## Rules

- The engine's project lives in a folder of its own beside the checkout, never inside it. Into git go scripts, notes and pictures at 1600 wide. No `.uasset`, no `.umap`, no packaged program.
- The account is the owner's. Use it to download the engine and nothing else. Buy nothing, change no setting, accept no further licence in the owner's name, take nothing from Fab or Quixel. If something needs that, write it down for the owner and go on with something else. Never write the account's name or address into a file.
- No people, no music. Rules 1 to 7 in `FREE_WALK.md` hold here too.
- The building is not altered in the engine. If a wall is wrong, it is wrong in `pipeline/vision`, and the builder mends it there.
- Everything that can be done by script is done by script, kept in `pipeline/vision/walk/`, so that a corrected building goes in again with one command. Work done by hand in the window is lost on the next import.

## Steps

**0. Does it open, and what can it do on this Mac?** (`evidence/unreal.md`)

The owner has already got it to open. On this Mac it needed three things: Xcode, `xcode-select` pointed at it, and the Metal toolchain (`xcodebuild -downloadComponent MetalToolchain`), which has been a download of its own since Xcode 26. If it ever refuses again, look there first, and leave anything that asks for a password to the owner.

Write down the engine's version, `xcodebuild -version`, the version of macOS, how much disk is left, and whether the project opens, draws and lets you walk about. What a search shows of Epic's page on macOS for 5.8: Xcode 26.1.1 is recommended, 26.0 is the least, 26.4 is named as not compatible. If less than 100 GB is free, tell the owner, because the renderer needs room too.

Then read Epic's own pages for that version, and quote them with their addresses. The builder's machine cannot reach them. What we have so far is only what a search engine shows of Epic's page on macOS: Lumen in software from the M1, Lumen with ray tracing "experimental" and Nanite "beta" from the M2. Settle:

- Nanite, virtual shadow maps, Lumen in both kinds, temporal super resolution and the path tracer on Apple silicon: finished, beta, experimental or missing.
- What Nanite takes and refuses: masked leaves, glass, two-sided sheets, thin railings. What it does to a rail of 20 mm seen from thirty metres.
- glTF against USD: units and axes, many copies of one mesh, names, and whether Nanite can be switched on at import by script.
- How a Python script runs without the window on a Mac, and whether imports work that way. One thread on Epic's forum says that a scripted import crashes there.
- What Lumen wants of a room so that no light leaks through the walls: thickness, separate pieces, closed shells.

**1. Out of Blender.** `pipeline/vision/walk/parcel.py`, run on the finished town: the market, the paving and kerbs to 60 m from its middle, and the street fronts that can be seen from there. Copies stay copies (one crate, many places). The middle of the market becomes the origin, and its place on the grid goes into `parcel.json` beside it, with triangles for each object, the material names, and the cameras of `print-1936`, `gate`, `air`, `oculus` and `stalls` in the engine's axes. Leave out everything that belongs to one shot (`only`), the far hills and the sea.

**2. One wall.** Before anything else goes in: one bay of the ring, one column, one shop front. One material from `materials.py`, baked to colour, relief and roughness on a tile, and the stains that depend on place as a second layer. Our surfaces are thrown on along the axes at their true size (`Tree.scan`), so world-aligned mapping in the engine should give the same without any unwrapping. Try that first. Then the same bay from both renderers, side by side, in flat light. **Push this before you go on.** It is the step that decides the labour.

**3. The whole building.** Then the paving, then the fronts.

**4. The light.** Sun and sky for 21 April 1938 at the hour of each view (`light.sun_at`). Exposure fixed. Five pairs: `gate`, `air`, `oculus`, `stalls`, `print-1936`, and the last of them laid over the photograph as well. The engine's own film look is off for the comparison: compare the light, then the grade.

**5. The walk.** Eye height 1.65 m, about 1.4 m a second, no bobbing head. Kerbs, steps and the spiral stair can be climbed, walls stop you, and nobody falls out of the world. A second way of moving, from the air. Leaves and awnings move a little.

**6. The measurements,** when the page's pictures are done and the chip is free. The four answers above, with the settings and the longest stutter, not only the average. Then a program for the Mac, started once from a clean folder.

**7. What is known and what is not.** For each part of the market one line: the photograph or drawing it rests on, or the word *inferred*, from `evidence/market.md` and the page's own entry. As a table that the engine can read. The visitor points and asks.

## What to push

Codex: `ideas/walk/` for scripts until the builder has taken them over, `pictures/walk/` for the pairs, and the findings under the numbers of the steps. Antigravity: `evidence/unreal.md` and `evidence/walk-labels.csv`. Push after every step, with what failed.
