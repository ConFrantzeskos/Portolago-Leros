# A shell, from start to finish

For whoever builds one. The owner's order of 31 December: the builder and Codex carry half each, and Antigravity joins them when it is here. **Both build, both search, both write, and each checks the other.** The builder writes the orders, merges, and looks last.

This page is the way that the Mercato, the hotel, the cinema, the town hall, Via Querini and the customs house went, without the detours. Why each step is there stands in [layers.md](layers.md).

## What you need

- **Blender 4.5's Python**, on your own machine. The first lines of [bench.py](../bench.py) say how to get it. `bench.py` is the whole workbench: build one building alone, lay it over a print, look at it in grey, find a photographer, draw a proposal, unroll a wall.
- **The prints.** `bench.py prints fetch` brings the photographs of [cameras.json](../canon/cameras.json) from where they were found into a folder outside this repository. More of them lie in the archive. **A print from `film/site/archive/` may be shown here, and so may a sheet drawn over it. Any other print, and any sheet over it, stays on your machine.** The one who judges draws it again there.
- **No drawing by eye.** Lines over a photograph come from the program, never from a hand or an image model. Points you read yourself, in the print, at six times its size, with its pixel written down.

## The way

**1. Take the building.** One line in your push: what you take, and that nobody else has it. [PLAN.md](../../../PLAN.md) says who has what.

**2. Everything that is known about it, on one sheet.** Its file 01, its evidence notes, `python3 research/catalogue.py find …`, the drawings, a survey if anybody ever made one, and every photograph, those too where it stands in the background. Lay them all out before you look at the model. Then the six questions of [layers.md](layers.md#before-a-wall-is-drawn).

**3. The ground at its feet.** `canon.pavement(e, n)` at every door and corner. The ground is not yours to change. Where it can't be right, say so.

**4. A camera for every print.** Most stand in `cameras.json`. For a new one, `bench.py fit`: ties near and far, left and right, high and low, on walls that run two ways, and three or more held back. A tie is read in the print, never taken from an overlay. **A camera that was solved from the building you are testing can't test it.**

**5. Unroll every wall from every print that faces it** (`bench.py strip`), and read each opening along the wall and up. Write the readings into `film/site/review/survey/<building>.csv`: opening, print, along, up, wide, high, margin. A print that looks along a wall doesn't count for that wall. Read jambs, not shutters. Name the year of each print, and what was altered between it and 1938.

**6. Every print and plan together.** One position, one size for each part, with its margin. Take each source out in turn: what jumps was resting on that one. A drawing shows what was meant, a photograph what was built.

**7. Draw the proposal on the prints before you build** (`bench.py draw`), and look at it enlarged. Here a mistake costs a minute.

**8. Build it in the building's own module,** from what stands there already. Change the wall that is wrong and leave the one that is right. The parts are in `kit.py`; look at how `customs.py` uses them. Round is built round. New, clean, of 1938.

**9. Look at it yourself.** Every print at four times its size, the enlarged corner and not only the whole. Clay from all four sides, from the air and from the street. `skins.py` on it. Count doors, windows, steps and pipes on print and model. Where a line misses, mend and draw again, and only then go on. Three times without getting nearer: stop, find the cause, say so.

**10. The card.** Yours alone in [canon/shells.toml](../canon/shells.toml): what was searched, how it was solved, which pictures, what is inferred, where it still misses and by how much. One row in [open.md](../canon/open.md) for each thing that changed or stays open.

**11. Push, and ask for the other's verdict.** With the six lines. A maker never judges the maker's own building.

## The verdict

The other one builds your module from your branch, draws the overlays on their own prints, and answers `passes` or `hold` before reading your card. `over` prints how many pixels a metre has. **0.10 m along a wall and 0.20 m in height** are allowed. A larger miss holds, and so does a wrong count, a wrong shape, an opening that isn't there, or a thing on the print that carries no line. A hold names the edge, the metres, the way, and the print. Two prints that disagree are no hold: say which of the two you believe, and why.

**First a test of your own eyes.** `bench.py twins <building> <folder>` builds it twice, once as it is and once moved, turned or stretched a little. Say which is false and how, then open the key. A judge who gets it wrong looks again before giving a verdict, and writes that down. We tried ourselves once: we found 3 and 4 of ten.

After two rounds without agreement the builder decides, with both reasons written down. What the two of you have passed, the builder looks at once more at full size and merges.

## What is shared

`kit.py`, `town.py`, `canon.py`, `survey.py`, `proof.py`, `bench.py` and the tables of ground, streets and places belong to everybody. A change there is a commit of its own, says who else it touches, and builds every building that uses it. A place in `places.toml` moves only when the building's own solution moves it, with its margin.
