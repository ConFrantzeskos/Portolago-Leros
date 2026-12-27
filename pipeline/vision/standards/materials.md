# Materials

New, but made by hand and in use for a few years. That is the whole art of it: **clean, not perfect.**

| Material | What it is here | What makes it real | Goes back if |
|---|---|---|---|
| Lime render, outside | a float finish, washed with lime or colour | slight unevenness in raking sun, a cloudy tone from the brush, faint streaks under sills, a splashed foot | flat colour; strong streaks; cracks and flakes on a new house |
| Limewash, inside | plain, cream or pale; a painted band to about shoulder height in corridors and wards | light carried deep into the room, soft edges to the colour | grey rooms; wallpaper; stucco |
| Facing brick | market arcade and tower | even courses in the bond that KAAF measured, each brick its own shade, joints a little back | one brick repeated |
| Cement, streets and paths | poured in bays, pale, broom or float finish | see `streets.md` | one slab without joints; dark asphalt |
| Cement tiles | 20 × 20 cm, white, red, yellow, with a border along the walls | each lies a hair differently and takes the light differently, thin joints, dull with a low shine | a mirror; a pattern cut wrongly at the wall |
| Terrazzo, tiles and cast | 25 cm tiles in the naval hospital; ground sills and steps; market counters; pink floor in the school's atrium | chips of many sizes, soft polish, worn paths | chips all alike; high gloss |
| Stone | base of the school in squared rubble, field stone in old walls, quay with pale copings | every stone its own, mortar that fits | brick pattern in stone |
| Polished marble | altar and communion rail, steps, table tops, basins | real stone, photographed, with `M.marble()`: clouds that never come back twice, a soft edge, the window mirrored a little blurred | veins drawn by a formula; paving joints across a table; camouflage |
| Wood | windows and doors painted or varnished; plywood doors in offices; fir in flats | brush marks, wear at the handle and the foot, a dark line where leaf meets frame | grain across the piece; no gap round a door |
| Iron | railings, gates, lamps, bed frames, dark paint | paint thick in the corners, a first spot of rust by the sea | rust all over; mirror chrome outdoors |
| Bronze and brass | plates, locks, handles, letter boxes | **even brown**, bright only along edges and where hands go, dark in the hollows | blotches; gold |
| Glass | drawn sheet | slight waves in what it mirrors, dark by day with a room behind it, a green edge | black panes; perfect mirrors |
| Cloth | canvas, linen, wool, curtains on rings | weight: folds that hang, a hem that breaks on the floor, light through the thin parts | folds like corrugated iron; cloth through wood |
| Goods | fruit, eggs, bread, baskets, sacks | each thing at rest on what lies under it (`mercato.Heap`), no two alike, only what is ripe or in store in that week of the year | things that float or run into each other; one colour; tomatoes in April; prices |
| Paper | posters, labels, letters, newspapers | a corner that lifts, matt | anything that reads as a real firm's mark |

## Rules

1. **No edge is perfectly sharp and none is a tube.** One to three millimetres of rounding on plaster and cement, less on metal and joinery.
2. **Wear follows use:** handles, thresholds, table edges, the middle of a stair, the counter where money is passed. Nowhere else.
3. **Water follows gravity,** dust lies on what faces up, and splashes stay below the knee.
4. **Nothing repeats** where you can see two of it at once: not a stain, not a stone, not a fold.
5. Contracts for these houses forbade wall tiles, wallpaper, stucco and varnish indoors. Kitchens and bathrooms had painted walls.
6. Look at a new material by itself first, close, in low sun, next to a photograph of the real thing. Then put it on a building.
7. Colours indoors and out are listed with their sources in each module. Don't add one that isn't there.
8. **Keep a surface's roughness on one side of 0.274.** Cycles hands the noise remover a different description of a surface above and below that number, so a varnish that wanders across it comes out in flecks at any
   ordinary number of samples (found on the gymnasium's floor, 26 December). Polished: all of it below. Satin and worn: all of it above, 0.285 or more.
9. **Grain runs along the piece, on every face of it, tops as well.** `M.timber` leaves a level top plain unless it is told `way="x"` or `"y"`. For anything bent, such as a racket or a chair rail, `varnished` in `tennis.py` reads the direction from the object itself (attribute `laid`).
10. **Nothing in relief is a cut-out.** A badge, a shield or a door plate has its own rise and fall, as `door` in `church.py` has; a flat shape with a thickness looks like plastic from two metres.
