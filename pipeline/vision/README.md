# How the pictures are made

Each Italian building of Portolago has its own file here. It is written in Python and builds the building in Blender from the drawings, plans and photographs named at its head. What rests on a drawing and what is inferred is stated in the same place.

| File | What it does |
| --- | --- |
| `school.py`, `cinema.py`, `hotel.py`, `townhall.py`, `church.py`, `customs.py`, `barracks.py`, `hospital.py`, `regina.py`, `gonia.py`, `villas.py`, `palazzine.py`, `workers.py` | The buildings, each as it was designed |
| `regina34.py` | The first design for the Caserma Regina, which was set aside. It is built by itself and does not stand in the town |
| `unbuilt.py` | The hall of the Balilla, the officers' club with its paper extension, the ginnasio that was never built and the airmen's buildings |
| `kit.py` | Walls, openings, stairs, roofs and joinery shared by them all |
| `materials.py`, `gum.py`, `fetch.py`, `quilt.py` | Lime render, stone, brick, glass and ground; the eucalyptus; the scans they are made from, with their licences; wide sheets of masonry out of small scans |
| `standards/` | **Read `standards/README.md` before anything else.** What is fixed, and what every picture, building, plant, street and room is held to |
| `lightcheck.py` | Holds a picture's light and colour against genuine photographs of the same hour |
| `litter.py` | The odd leaf that the wind has trapped in the angle of a kerb or at the foot of a wall near a tree; the open ground is bare |
| `phrygana.py`, `mastic.py` | What the hills carry: cushions of thorny burnet, thyme and spiny spurge, and the darker mastic, made leaf by leaf |
| `veil.py` | The air between the camera and everything solid, in the colour of the sky that is set |
| `labels.py` | Printed labels for the goods in the shops, drawn here in two or three flat inks, with no maker's name |
| `drill.py` | The parade ground behind the sailors' barracks, bare and level, with the slabs of its covered drain. Read from a photograph of 1935 |
| `ruin.py` | What was left where the town hall's seaward wing had stood. Inferred, and seen in one shot of the film |
| `wardrobe.py` | Clothes and washing, cut from patterns and draped as cloth. All of it is inferred |
| `sets.py` | What stands in the market ring in the four years the film looks along it, and the wireless of 8 September 1943. All of it is inferred |
| `stones.py` | Drops and settles the loose stone at the foot of the sea wall in front of the town |
| `town.py` | Puts the buildings, the market, the quay, streets, hills and planting in their surveyed places |
| `light.py` | The sun and sky for any day and hour at 37.13° N |
| `moves.py` | Every camera move, with its hour, sky and exposure |
| `shoot.py` | Renders stills, or a few key pictures along a move with the distance of each pixel |
| `farm.py` | Works through every picture on one fast machine and builds each clip as it goes; [how to set one up](SECOND_MACHINE.md) |
| `alive/` | What moves by itself: the reeds of the marsh, a bunch of basil and a loaf at the water's edge, a flying boat, two small cars, and every flag in every moving shot, each lit by the town's own light and laid into its shot |
| `dress.py`, `arredi.py` | The town dressed for a public holiday in April 1938, and the furniture of its rooms, with what is recorded and what is inferred |
| `farshore.py` | The two bases across the bay, small and plain: the seaplane harbour of Lepida from the archive's plan and the photographs of 1939 and 1943, and the submarine base of San Giorgio behind the two destroyers. Each part is hidden from the years in which it did not stand. Heights of the cranes and the small houses are inferred |
| `overlay.py` | People, table settings, leaves or a glow laid over a finished picture as separate layers, each at its own strength and behind whatever stands before it. `check` proves that the building underneath has not moved or changed colour |
| `raidplan.py`, `raid.py`, `plume.py`, `cloudlight.py`, `layers.py`, `volumes.py`, `destroyers.py`, `bombers.py` | The raid of 26 September 1943: its clock and cameras, the two ships and the aircraft, and the water, steam and smoke worked out as moving fluid. `cloudlight.py` works out how the sun and sky light each cloud. `layers.py` lays the clouds over Blender's picture at their true distance, so that any of them can be changed, or another maker's explosion put in, without rendering again. `volumes.py` is the slow way, kept to test the fast one against. Its sound is in `film/short/raidsound.py` |
| `smoke.py` | The smoke of a cigarette left burning, carried by air that is never quite still |
| `reel.py` | Rebuilds every frame between the key pictures, so that a shot needs three renders rather than three hundred |
| `develop.py` | Meters and prints the picture as a photographer would |
| `plates.py` | Hands finished shots to whoever adds people: clean picture, camera, sun, distances, and posts where figures would stand |
| `REALISM.md` | The standard a picture must meet, how it is tested and how each one did |

## From nothing to a film

```bash
python pipeline/vision/fetch.py work/vision/assets
```

```bash
"$BLENDER" -b --python-exit-code 1 -P pipeline/vision/wardrobe.py -- wardrobe.blend
```

```bash
"$BLENDER" -b --python-exit-code 1 -P pipeline/vision/town.py -- town.blend
```

```bash
"$BLENDER" -b town.blend --python-exit-code 1 -P pipeline/vision/shoot.py -- jobs.txt out
```

```bash
python pipeline/vision/reel.py out/shots.json out
```

`film/short` cuts the clips together with their titles and sound, and `film/site` holds the page.

The town needs about 13 GB of memory to render. A key picture takes two minutes on four processor cores, or half a minute on the graphics chip of an M1 Pro.
