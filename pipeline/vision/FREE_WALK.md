# A town to walk through freely

A planned output, after the page, the photographs and the film: the visitor steers, on foot or in the air. The part in Unreal isn't built yet. On 26 December 2026 the owner gave the word for a trial with one place, the market, in Unreal on the M5: `film/site/review/unreal.md` is the brief. This note says what has to stay true until then, so that the work done now can be used for it.

## The walk in the browser, since 31 December 2026

The owner found the 3D town hard to steer and asked for keys, for buildings that can be entered, and for something that runs in a browser. **It is done in the site's own viewer (three.js), not in Unreal:** a page opens on any telephone, where Unreal would have to be streamed from a rented graphics card.

1. **The streets:** `pipeline/web/walker.js` in the island map. W A S D or the arrows, the mouse, F to fly, a thumb stick on a telephone. Walls stop you, steps lift you.
2. **Inside:** `walk/bake.py` takes a finished building out of its `.blend`, lets Cycles work out the light at every corner and writes one `.glb`; `pipeline/web/inside.js` opens it in `walk.html`. A door opens where a real room lies behind it. Others stay shut.
3. **Order:** market, cinema, hotel, school, then the town hall, hospital, church, customs house, villas and flats, barracks, shops.

It leaves out the sheen of polished floors, glass and anything finer than the cut. Unreal stays the way to the showpiece below.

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
6. **Walking.** A person's height and pace, steps that can be climbed, doors on their hinges, and a second way of moving, from the air. What stops you is the wall that you see, not a simpler copy of it.
7. **What is known and what is not.** Look at a thing and ask: the drawing or photograph behind it, or the word *inferred*.
8. **Out to people.** A program to download for Windows and Mac, or the engine on a server that sends video to the browser. A town of this weight does not run inside a web page.

The trial is the market, its court and the street before it. It answers the three questions that decide the rest: whether the light holds up beside our renders, how large the download is, and how fast it runs on the owner's own machines.

## Seven gates, one after the other

From [what others have learnt](../../film/site/review/evidence/how-others-verify.md). A failed gate may change where one starts, the way that is offered, the pace, the angle of view, the words, and light within what is documented. **It never changes a building.** If a building looks wrong, its layer opens.

| Gate | What has to be proven | Who passes it | Not before it |
|---|---|---|---|
| 1. The base arrives | Twenty points of the town within a centimetre inside Unreal. No object missing, none too many. A planted fault is caught | a second program and a second reader | anything else |
| 2. The body | Eyes 1.62 m above the ground, a real shoulder's width, a true step and pace go through the narrowest door, up the steepest stair and over the highest kerb | a person walking | the whole town |
| 3. The grey walk | What we expect is written down first. Strangers, watched in silence, find the market from the quay without a sign | five people at least who don't know Lakki, then the owner | materials, planting, furniture |
| 4. One building right through | Its labels and sources arrive with it. 1938 and 1943 never show together | a second reader, by the written steps | the rest of the buildings |
| 5. The finished corner | Ten metres that hold their own beside a real photograph, and ten minutes on the Mac without slowing | the owner, beside the photograph | that finish anywhere else |
| 6. The whole way | Plain and complete, then lit, its shadows checked against a dated photograph | new strangers | detail in the rooms |
| 7. Out | The daily tests are clean and nothing private is inside | the owner | publishing |

**With nobody in the streets, the town itself has to lead.** Long views, open doors, awnings and lit shop windows do it, wherever a photograph shows them. **The pace is a person's,** about 1.4 m a second, with a brisker one to choose. At that pace one crosses the centre in under three minutes, and we say so instead of speeding the visitor up in secret.

Models can test walls, sources and words. They can't get lost for somebody.
