# From the ground up: the layers, and how one is locked

**The owner's order of 27 December, and it comes before every other sheet.** On that day two faults were found that no rule had caught. The sea wall was fifteen points joined by straight lines, though every photograph shows one long curve. The hotel and the cinema stood eight metres too near the water. Everybody had looked at the cinema's lamps, chairs and steps, and nobody had asked whether the cinema was where it is. So the town is now built in layers. Each is measured, checked three times and locked before the next one is touched.

## The layers

| | Layer | What belongs to it | Measured against, two at least that don't depend on each other | May be out by |
|---|---|---|---|---|
| 0 | **Frame** | the grid, north, scale, sea level, and how well each air picture, chart and plan sits on the grid | footprints, surveys, air pictures of today | 0.5 m in the centre, 2 m on the island |
| 1 | **Land** | natural shore, heights, hills, depth of water | chart, height model, photographs from the water | shore 2 m, heights 0.3 m in town |
| 2 | **Water's edge** | sea wall, quays, steps, jetties, rock | air photographs of 1940 and 1943, what still stands, photographs along the quay | 0.5 m |
| 3 | **Streets** | kerbs, carriageways, footpaths, squares, their levels | the same air photographs, what still stands, street photographs | 0.5 m |
| 4 | **Places** | where every building stands, its turn, the level of its ground floor | footprints, air pictures of today, air photographs of the time, the plan | 0.5 m, 0.5°, 0.15 m in height |
| 5 | **Shells** | outline, heights, openings, roofs | drawings, photographs of the time solved for the camera, surveys | 0.1 m on the plan, 0.2 m in height |
| 6 | **Rooms** | walls, stairs, floors, ceilings, doors | drawings, what survives | 0.1 m |
| 7 | **Fittings and furniture** | joinery, lamps as objects, furniture, signs, flags | the sheets for rooms and buildings | |
| 8 | **Street life** | lamps, rails, trees, gardens, cars, boats | photographs, the sheets for streets and nature | |
| 9 | **Surfaces** | materials and colours | the sheet for materials | |
| 10 | **Light** | sun and sky, and the design of the lighting | the sheets for light and lighting | |
| 11 | **Pictures** | cameras, stills, films, the page | everything above | |

## How a layer is locked

1. **It becomes data.** The numbers of a layer stand in one place, in `pipeline/vision/canon/`, each with its sources. The model reads them from there. No second copy of a position anywhere in the code.
2. **The machine tests it.** `python pipeline/vision/canon.py` compares it with the surveys, looks for curves made of straight pieces, for buildings standing in a street, in the water or in one another, and for a layer that contradicts the one below.
3. **A second surveyor measures it again, blind,** from the sources and without opening our numbers. For layers 0 to 5 that is Codex, with a surveyor on the builder's side doing the same.
4. **A third reader takes the documents:** plans, contracts, dimensions written on drawings, photographs with dates. That is Antigravity.
5. **Differences larger than the table allows are settled by one more source.** Never by an average, never by a vote, never by whoever built it.
6. **It is locked.** The file is sealed with its three names, and the build refuses a file that no longer matches its seal.

**A layer opens only when the one below is locked.** Work already done above an open layer is kept where it is and waits. Rooms and furniture are drawn in their building's own measurements, so they move with it.

**No finished picture, clip or page picture is drawn while anything under it is open.** A quick picture made to test a layer is welcome, and is named a test.

## Opening it again

Whoever finds a fault in a locked layer writes it into `canon/open.md`, with the picture that shows it. The layer opens that minute, and so do all pictures that rest on it. Mending round a fault from the layer above is not allowed: a road narrowed to make a cinema fit is how eight metres stayed hidden.

## What the two faults have taught

- **A round number is a guess.** The cinema stood at 2748, −3896, a point set down in the first week to get started, and everything after it was measured from there.
- **What is curved is stored as a curve.** Points are for measuring. Where the turn between two neighbouring pieces can be seen, it isn't finished.
- **Agreement inside our own model proves nothing.** The street was laid to the right place, the building to the wrong one, and the test between the two was never made.
- **Two readers who start from the same number are one reader.** That is why the second measures blind.
