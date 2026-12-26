# The free walk: a trial in Unreal

26 December 2026. **The engine opens and works on the M5**, and the owner is making the project now. It is called `PortolagoUE` and its folder is `PortolagoUE` in the `Portolago` folder of the M5, beside `repo` and not inside it. The advice given for it was: Game, the First Person template, Blueprint, Desktop, Maximum quality, no Starter Content. Look at what is there and use it. Don't start a second project.

The owner gives all three of you on that Mac leave to work the engine in full: Codex, Antigravity and the renderer. The trial is the one in `pipeline/vision/FREE_WALK.md`. **It comes after the first version of the page.** The M5's screen chip belongs to the page's pictures until they are done.

## How the M5 is set up, and why

From Epic's own documentation, read on 26 December 2026. The addresses are at the end of this section.

**Blender stays the one true model. Unreal gets copies.** Every wall, plant and lamp is made and corrected in `pipeline/vision`, in git. The engine's project is filled by script from there and can be thrown away and filled again. Nothing is ever corrected in both places.

**Finished photographs come from Blender. Film shots go to whichever makes the better one.** On 26 December the owner asked for both to be tried, shot against shot: [two-makers.md](two-makers.md) says how. Blender follows the light by path tracing, without short cuts. Unreal on a Mac lights with Lumen, an approximation made for speed, and is strong where things burn, smoke and move fast.

Unreal has a path tracer too, and it works on this Mac: 21 s for a picture of `raid-04`, the start of the engine included. Epic supports it on macOS from 5.8 ([release notes](https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-5-8-release-notes)) and asks for macOS 26.4 or later because of a fault in the driver. 5.9 mends a crash and a leak in it.

**Eight things that spoil a path-traced picture without a warning.** Sources and figures in [blender-unreal.md](blender-unreal.md).

1. **Nanite.** Rays hit a simplified stand-in. Turn it off for every mesh, or set *Fallback Relative Error* to 0.
2. **Walls of one skin.** From 5.8 light leaks through the back of a face. Our walls are solid. Cloth, leaves and paper need a two-sided material.
3. **Max Path Intensity** cuts bright points "fairly aggressively". Raise it until lamps and patches of sun stop changing.
4. **The film curve and the automatic exposure** act even where no volume is placed. Turn both off, write linear EXR, and print both programs with `develop.py`. Anything else compares two curves and not two pictures.
5. **The sky** arrives at 128 pixels. Give it 512 or more.
6. **Colours on corners** may be read as sRGB. Bring in a card of 0.18 and 0.5 grey and measure it once.
7. **Normal pictures** with green the wrong way up. Light a known bump from above.
8. **Samples in the queue**, not in the volume: for a still all of them spatial and one temporal, for film the other way round, with *Reference Motion Blur*. Compare the noise remover with a picture that has none: nobody knows whether Unreal's copy has the M5 fault too.

The project should be on 5.9, or on 5.8 if moving it costs more than an hour. Write down which it is.

| On Apple silicon | State, in Epic's words | What we do |
|---|---|---|
| Lumen, traced in software | M1 and later | Use it |
| Lumen with hardware ray tracing, MegaLights | M2 and later, "experimental support" | Try it once, in step 4, beside the other |
| Nanite and virtual shadow maps | M2 and later, "beta support" | Use both. They need the project's Mac shader format set to Metal SM6 |
| Temporal super resolution | M1 and later, with a cost Epic warns about | Measure with and without |
| Memory | 32 GB or more recommended | The M5 has 48, but Blender and Unreal draw on the same 48 |

**One job on the chip at a time.** Blender's pictures and the engine share one graphics chip and one memory. Until the page is done the renderer has it. After that, the finished films render at night and the engine has the day.

**The agents work the engine through Epic's own link.** Unreal 5.8 and 5.9 carry a plugin called *Unreal MCP*: the open editor listens on `http://127.0.0.1:8000/mcp` and Claude Code, Codex and others can call its tools.

1. Edit, Plugins: *Unreal MCP*, *All Toolsets* and *Python Editor Script Plugin* on. Restart the editor.
2. Edit, Editor Preferences, *Model Context Protocol*: *Auto Start Server* on (5.9 has it on already, 5.8 is said to have it off).
3. In the same panel choose the client and press *Generate Client Config*, once for Codex and once for Claude Code. The files land in the project's folder. Start the agent from that folder, after the editor is open. For Codex the file is written only once: change it by hand afterwards.
4. Ask it "What actors do I have selected?". If it answers, the link works.

- The editor answers one call at a time and Epic says not to overlap them. So one agent at a time, by `walk/BUSY`. **Codex drives.** Antigravity reads and measures. The renderer joins when its own work leaves room.
- The link has no password. It listens only to this Mac, and it stays that way: never set its address to anything but `127.0.0.1`.
- Epic calls it experimental. Use it to look, to try and to measure. **What is kept is a script** in `pipeline/vision/walk/`, never a string of clicks.
- Claude Code stops waiting for a call after about two minutes. Long imports run from the command line: `UnrealEditor-Cmd … -run=pythonscript -script=…`, or `-ExecutePythonScript=…` when the level has to be open.

**What goes across, and how.**

- **Copies stay copies.** One file for each different thing, and one list of where each copy stands. A script in the engine lays them out as instances. That is why the sown grass and stones must not go across as one great mesh.
- **Walls go in pieces.** Lumen's software tracing wants walls, floors and ceilings as separate meshes and no wall thinner than 10 cm, or light leaks in. Our buildings have all their walls in one mesh. The export has to cut them, by storey and by room.
- **Our materials don't cross.** They are nodes that only Blender reads. Each is baked once to pictures, and one parent material in the engine takes them all. Epic's normal maps have the green channel the other way up from Blender's.
- **No collision from the full mesh** where a simple shape will do.
- **Smoke made in Blender can't be brought in on a Mac.** Epic's page says that import of its files (VDB) works in Windows and Linux editors only. Smoke for Unreal has to be made in Unreal.
- Glass can't be Nanite. Leaves cut out by a mask can. At most 16 million instances may be loaded at once, which is far above what we need.

**What is not backed up.** The engine's project is not in git, and doesn't need to be as long as every step is a script. If something in it can't be made by script, say so at once.

**Later, not now.** To give visitors with Windows a program, the last step needs a Windows computer with a good graphics card. That is a question for the owner once the trial has answered its four.

Sources: [macOS requirements](https://dev.epicgames.com/documentation/en-us/unreal-engine/macos-development-requirements-for-unreal-engine), [Unreal MCP](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-mcp-in-unreal-editor), [path tracer](https://dev.epicgames.com/documentation/en-us/unreal-engine/path-tracer-in-unreal-engine), [features by rendering path](https://dev.epicgames.com/documentation/en-us/unreal-engine/supported-features-by-rendering-path-for-desktop-with-unreal-engine), [smoke volumes](https://dev.epicgames.com/documentation/en-us/unreal-engine/sparse-volume-textures-in-unreal-engine), [Nanite](https://dev.epicgames.com/documentation/en-us/unreal-engine/nanite-virtualized-geometry-in-unreal-engine), [Lumen](https://dev.epicgames.com/documentation/en-us/unreal-engine/lumen-technical-details-in-unreal-engine), [Python](https://dev.epicgames.com/documentation/en-us/unreal-engine/scripting-the-unreal-editor-using-python), [imports by script](https://dev.epicgames.com/documentation/en-us/unreal-engine/importing-assets-using-interchange-in-unreal-engine). That 5.8 leaves the link off at start is from [a guide](https://better-design.com/blog/unreal-mcp), not from Epic. One mesh and a list of its places is also what [this pipeline guide](https://www.strayspark.studio/blog/blender-5-to-unreal-engine-57-asset-pipeline-2026) advises.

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

- **`walk/BUSY` means that Unreal is drawing, and nothing else.** Write the file, with your name and the time, just before the engine draws a picture, compiles shaders or runs a scene, and delete it as soon as that ends. **An open editor with nothing running is not busy.** The owner may leave it open; put up no marker for it, and close nothing that the owner opened. A marker older than 30 minutes with no picture being drawn counts for nothing: delete it.
- Codex and the renderer take turns on the chip, one picture each when both are waiting. Loading a scene, building it, importing and scripting need no turn.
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

Set the project up as in "How the M5 is set up" above and say what differs on the real machine. Then settle by trying, because Epic's pages don't say:

- What Nanite does on this chip to a rail of 20 mm seen from thirty metres.
- Whether an import by script works without the window on a Mac. One thread on Epic's forum says that it crashes.
- Whether the walls cut by room keep the light out.

**1. Out of Blender.** `pipeline/vision/walk/parcel.py`, run on the finished town: the market, the paving and kerbs to 60 m from its middle, and the street fronts that can be seen from there. Copies stay copies (one crate, many places). The middle of the market becomes the origin, and its place on the grid goes into `parcel.json` beside it, with triangles for each object, the material names, and the cameras of `print-1936`, `gate`, `air`, `oculus` and `stalls` in the engine's axes. Leave out everything that belongs to one shot (`only`), the far hills and the sea.

**2. One wall.** Before anything else goes in: one bay of the ring, one column, one shop front. One material from `materials.py`, baked to colour, relief and roughness on a tile, and the stains that depend on place as a second layer. Our surfaces are thrown on along the axes at their true size (`Tree.scan`), so world-aligned mapping in the engine should give the same without any unwrapping. Try that first. Then the same bay from both renderers, side by side, in flat light. **Push this before you go on.** It is the step that decides the labour.

**3. The whole building.** Then the paving, then the fronts.

**4. The light.** Sun and sky for 21 April 1938 at the hour of each view (`light.sun_at`). Exposure fixed. Five pairs: `gate`, `air`, `oculus`, `stalls`, `print-1936`, and the last of them laid over the photograph as well. The engine's own film look is off for the comparison: compare the light, then the grade.

**5. The walk.** Eye height 1.65 m, about 1.4 m a second, no bobbing head. Kerbs, steps and the spiral stair can be climbed, walls stop you, and nobody falls out of the world. A second way of moving, from the air. Leaves and awnings move a little.

**6. The measurements,** when the page's pictures are done and the chip is free. The four answers above, with the settings and the longest stutter, not only the average. Then a program for the Mac, started once from a clean folder.

**7. What is known and what is not.** For each part of the market one line: the photograph or drawing it rests on, or the word *inferred*, from `evidence/market.md` and the page's own entry. As a table that the engine can read. The visitor points and asks.

## What to push

Codex: `ideas/walk/` for scripts until the builder has taken them over, `pictures/walk/` for the pairs, and the findings under the numbers of the steps. Antigravity: `evidence/unreal.md` and `evidence/walk-labels.csv`. Push after every step, with what failed.
