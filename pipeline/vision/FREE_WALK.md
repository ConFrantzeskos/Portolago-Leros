# A town to walk through freely

A planned output, after the page, the photographs and the film: the visitor steers, on foot or in the air. Nothing of it is built yet. On 26 December 2026 the owner gave the word for a trial with one place, the market, in Unreal on the M5: `film/site/review/unreal.md` is the brief. This note says what has to stay true until then, so that the work done now can be used for it.

## Why the same model will serve

The town is one model, in metres, on one grid (`grid.py`), with every building at its measured place and level. Films and photographs are only cameras in it. A free walk needs the same model with another way of drawing it.

## What stands in the way

| | Now | A free walk needs |
|---|---|---|
| Weight | About 58 million triangles, before copies of plants are counted | An engine that streams detail as you come near, or a far lighter copy |
| Materials | Built from nodes that only Blender's renderer reads | Pictures: colour, relief and roughness, baked for each surface |
| Light | Worked out afresh for each picture, minutes at a time | Worked out once and stored, or an engine's own light |
| Rooms | Finished where a camera goes, plain behind the other windows | Every door that opens has a room behind it, and every other door is shut |
| Ground | Stands where a camera walks | A surface to walk on, steps and kerbs a person can climb, walls that stop you |
| Things set for one shot | Shown and hidden by shot (`only`, `not`) | One day, one hour, and all of it there |

## Rules from now on

1. Real metres, one grid, true levels. No building is moved or stretched to suit a camera. Where evidence asks for a correction, it goes into the building's module.
2. A thing that exists for one shot carries that in its collection (`only`), never in its place or its shape.
3. Every object keeps a name that says what it is. The walk will be cut up by name.
4. A room that a camera enters is built whole, with the wall behind the camera.
5. Doors are separate objects with the hinge known.
6. Materials come from `materials.py`, so that each is baked once for the whole town.
7. What is inferred stays marked as inferred, so that the walk can say so on the spot.

## The likely order

1. One place as a trial, the market with its court and the street before it, in three forms: an engine on a good computer; the browser with baked pictures; the browser with a cloud of points made from several hundred rendered views, which keeps the light of the renders.
2. Look at all three beside a rendered photograph and choose.
3. The town centre by streets, then the naval base, then the rooms.

## How it would go in Unreal

**Being tried now with the market alone** (`film/site/review/unreal.md`). Points marked * are to be checked against Epic's own documentation first.

1. **Out of Blender.** One file for each building, street and room, in USD or glTF, one metre to one metre, each with its place on the grid. A small script does it from the town's own collections, so that a new town can be sent again in one go.
2. **Shape.** The buildings go in at full weight, for Nanite to thin as you walk away*. Glass, water, cloth and leaves need settings of their own or another way of drawing*.
3. **Surfaces.** Each material from `materials.py` is baked once to colour, relief, roughness and metal, on a tile where it repeats. Stains, joints and dust that depend on place are kept as a second layer.
4. **Light.** Lumen, with the sun of 21 April 1938 at the place and hour of the films. Exposure is fixed by day, as a camera's would be, and opened up indoors. Our own renders of the same views are the test: the two are laid side by side.
5. **What does not carry over.** Trees, scrub, sea, flags and smoke are made again with the engine's own tools, from the same plans of where they stand.
6. **Walking.** A person's height and pace, steps that can be climbed, doors on their hinges, and a second way of moving, from the air. Collision comes from simple copies of the walls.
7. **What is known and what is not.** Look at a thing and ask: the drawing or photograph behind it, or the word *inferred*.
8. **Out to people.** A program to download for Windows and Mac, or the engine on a server that sends video to the browser. A town of this weight does not run inside a web page.

The trial is the market, its court and the street before it. It answers the three questions that decide the rest: whether the light holds up beside our renders, how large the download is, and how fast it runs on the owner's own machines.
