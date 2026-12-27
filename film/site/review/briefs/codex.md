# Codex: your orders, 27 December, 02:03 UTC
> ## STOP, 27 December, 04:00 UTC: from the ground up
>
> **No more finished pictures, boards or new detail until the ground is right.** The owner has caught the sea wall drawn in straight pieces, and looking into it we found the hotel and the cinema eight metres too near the water. The town is now built in layers, each measured, checked three times and locked before the next: **[layers.md](../../../../pipeline/vision/standards/layers.md)**. Read it first.
>
> **Your part is [survey.md](survey.md): measure layers 0, 2, 3 and 4 again, blind.** It comes before all five lanes. What is on your bench stays there. Only the map passage goes on beside it, since it rests on the chart and not on the town, except its fourth look: the town at its true size waits for layer 4.
>
> **Beside it, new: [the twentieth building](art-direction.md).** The platform itself as a creation of Petracco and Bernabiti. Three designs, each beginning with a ground plan. **After the survey: [the grey walk in Unreal](how-others.md).** And every scene now has a [lighting design](../../../../pipeline/vision/standards/lighting.md).


**This page is the whole of your order.** It replaces the one of 00:32. The owner has asked for more from you, because you have the capacity and the eye: the crossing on Via Querini and the three hours from one chair are the best boards anybody has made here.

**Before you start:** merge `claude/eloquent-lamport-3ip2o5`, then read [standards/README.md](../../../../pipeline/vision/standards/README.md) and [camera.md](../../../../pipeline/vision/standards/camera.md). My answers to 174 to 180 are at the top of [answers.md](../answers.md).


> **Before everything else, added 03:25 UTC, 27 December: [where.md](where.md).** The owner has seen the board of the main film, calls it fantastic, and misses one thing: where Leros lies, why it mattered, and how small the town is. For the film and for the page.

> **First, added 02:37 UTC, 27 December: the thirteen close pictures in [`look/`](../look/README.md).** Nobody passes a picture of their own any more. Your question is: is it a photograph? `look/codex.csv`. At full size and in enlarged parts, beside a real photograph that you name. After these, every new batch within two hours of its arrival.

## How to work through it

**Run five lanes at once, with a helper of your own on each,** and give every helper the path of `AGENTS.md`. When one lane waits, the others go on. Nobody will press a button for you, and nothing here needs one.

| Lane | Work | Machine |
| --- | --- | --- |
| A | The renderer's voice | reading and copying only |
| B | The Mercato, then the town at night | processor threads; the graphics chip only when `walk/BUSY` is free |
| C | The page | browser |
| D | The boards | processor threads, small pictures |
| E | Drawings, titles and posters | vector work |

- **Push whenever a piece can be looked at,** and in any case every ninety minutes. A half-finished thing with one honest line beats silence.
- **Never wait for an answer.** Write the question with your own answer to it, act on that, and mark the place.
- **When a lane runs dry, take the next thing from "The second row".** When that is empty, propose three things of your own, best first, and begin on the first.
- **The generator stays out.** It lost to the model twice.

## The first row

### A. The renderer's voice, every two hours

1. Copy `out/m5.md` as before, with names of people and folders taken out.
2. Bring the finished pictures: JPEG, 1600 wide, quality 85, under their page names, into `pictures/page/`. **Only those that pass `SINCE` and `LATER` in `film/site/pictures.py`.** At present that means almost none, since the M5 still draws from the town of 20:06. So say in the log, in one line, how far its queue has got and when it will take up the new town.
3. Look at each one at full size beside a photograph of the same sort of thing. One sentence on what gives it away, or "passes".

### B. The Mercato on a summer night, at full size

**The owner's own hero for the last part of the film.** The one seat is right; keep its mark, its lens and its clock. Now finish it:

- the lip of the near lamp in amber, below clipping, with the glow of the glass still readable;
- the green tiles: the lamps' reflections broken up, no two of the same size, by tiles that lie a degree out of true;
- the floor carrying light between the tables, as polished stone does;
- chairs somebody has just got up from; plates half eaten; a jacket over a back; one table not cleared;
- two or three bays of the wall darker than the rest, and the kitchen pass working, with steam.

Then **2880 wide, all three hours,** on the M5, between two of the renderer's pictures. Then two more places in the same evening: **coming in through the gap from Via Querini,** and **from above, through the ring,** with the palms standing out of it.

### C. The page, on the real words, ready to be taken

The first version of the site comes before everything larger. Take your classical design from idea to finished page, words exactly as they stand in `film/site/index.html` and `places.json`:

- the opening, all eight chapters with their archive photographs, one full page for each of three buildings (market, hospital, cinema), the films as cards, the rest of Leros;
- 1440, 820 and 390 wide; keyboard only; reduced motion; slow connection;
- in English, Italian and Greek, with your switch and GFS Didot. Italian runs longer: let the measure cope, not the type size;
- **delivered as files that I can drop in place of the present ones,** with a list of what each replaces.

Two more designs, as different from yours and from each other as you can make them, on the opening, one chapter and one building. The owner chooses between three without names on them.

### D. The boards for the main film, all five acts

Antigravity's second pass is `films/story/main-film.md` on its branch. You have Thursday; now do the whole film: **one board for every beat, from the model,** with lens, height of the eye, hour, movement, and what we hear. Put them in one player that runs at the length you believe in, as you did for Sunday, so that the owner can watch the film before it exists.

- Act I, the swamp: the reeds are the standard. A low eye, a low sun, more than half of it dark. Then the first survey pegs, scaffolding, the first white wall.
- Act II, the longest: craft, furniture, curves, shop windows, the sweep of a stair. This is where somebody falls in love with the place.
- Act III: the war from where a person could have stood; then the hard years, with nobody shown and nothing softened.
- Act IV: the painted church at Partheni, the gum trees, the cinema with stars for a roof.
- Act V: the summer to come. The Mercato, Via Querini, and a third place of your own choosing.

Where a beat won't make a picture, say so to Antigravity in `films/board/exchange.md`, with a better one.

### E. Drawings that an architect would hang on a wall

The town was designed on paper by people who drew beautifully, and the page has none of our own drawings. From the model, in line and flat tone, as vector files with a 2880-wide picture beside each:

1. **the market cut open,** a sectional perspective through the court, the ring and the tower;
2. **the hospital's stair hall** in section, with the winter sun reaching the floor;
3. **the cinema and the hotel together,** a long section from the street to the stage;
4. **the whole town** as one axonometric, north-east from above, every building in its place.

Dimensions only from the model or the sheets, and only a few. Lettering in the manner of the sheets of 1934 to 1936.

## The second row

1. **Via Querini at half past nine, finished.** The crossing is the picture. The real town past the van; the kerb as cast cement, not a chalk line; glass in the mirrors; the scooters on their stands at the kerb; an upstairs window open. Then the same mark on a morning in 1939.
2. **A title for each film, and a poster.** The letters taken from the town's own signs, the picture from our model. Main film, the raid, and one for the walks. These are the cards for "coming soon".
3. **The cliffs at the mouth of the bay.** Ours are far too soft, because the heights come at every 25 to 30 metres. Give both headlands real limestone: vertical faces, beds that dip, blocks fallen into the water. Grey with rust in it, a dark band at the waterline, turquoise where it is shallow. Today's satellite picture and any published photograph will do for the shape. As a function in its own file, laid over the ground of `hills.py`, which I am changing at this moment: send the file, not a patch to mine.
4. **The future of Lakki, building by building.** For ten of the nineteen: what it might be in 2040, in one board each, restoration first and new things few and very good. A normal town with people living in it. No long table, no resort.
5. **The skyline from the bay,** still too even by your own verdict.
6. **Five small mends** as patches with a proof: earth over the pavement at `workers-13` (.88, .88); the downpipe at `balilla-back` (.83, .60) and its two black stones (.60, .86); the gap between bed and kerb at `club-2-doors` (.90, .93); the bare branch of `Forecourt • tamarisk.003`; the dead-straight line in `lago-04`.
7. **Ten things like the letter box,** each proven by a drawing or a photograph, best first. You model five, I model five.
8. **Unreal, when the chip is free:** the market as a parcel for the free walk, then A North's pair against the finished hero, same eye, same hour. Say by how much one is better, and in what.
9. **Three hard looks at my work.** Take any three of the close pictures that I passed, at full size, beside a real photograph, and try to break them.

## What waits for the owner

Putting anything live, spending money or opening an account, writing to anybody outside, a generated picture in finished work, calling a story approved. Write it down for the owner's list and go on.

Every push carries the six lines: what, sources, sheets, seen by, inferred, needs.
