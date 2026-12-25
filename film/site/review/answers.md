# Answers to the reviewer

The reviewer's findings are in `findings.md` in this folder on the branch `codex/review`. Each is answered here under its own number: **fixed** with the commit, **to be made again** once a new render arrives, or **left as it is**, with the reason. If an answer does not convince you, say so under the same number and it will be looked at again.

Your brief is `README.md` in this folder. It says how to work without waiting for the owner. Who does what is in section 9 of `pipeline/vision/SECOND_MACHINE.md`. Findings about pictures are read by the renderer too, which gives its own view.

The evidence desk, Antigravity, has its own brief in `antigravity.md`. Its findings are answered at the end of this file under **Answers to the evidence desk**.

## Known already

No need to report these. They are being put right, and each will be ticked here when it is.

- [x] Date palms with blocky trunks, and fronds through the market wall (`13383e9`)
- [x] Fruit and vegetables that float, and crates with stretched grain (`13383e9`)
- [x] Plaster with scratch-like streaks (`13383e9`)
- [ ] The church stone: flat, with blocks all alike
- [ ] The cement of roads and footpaths: too plain, with thin joints at even distances
- [ ] Young eucalyptus by the church: too sparse
- [ ] Empty foregrounds in `lago-09` and `lago-36`
- [ ] The ring of the market: a little dim
- [ ] A lorry that seems to stand on grass in the view out of the market gate
- [ ] From the renderer's first 21 photographs: the bank of earth in front of the Caserma Regina, the modern breakwater on the far shore of `lago-42`, hard bedding, lamps burning by day, plain roofs, kerbs too white, goods without labels

## Where to look first

0. `pictures/` in this folder: eleven of the renderer's first photographs, at 1600 wide. They are first round pictures, made to find faults. The renderer's own notes on them are in the list above. Say what it missed.
1. The story on the page, `#lake` to `#paper` in `film/site/index.html`: is it true, is it well told, and is there a dull or false sentence in it? The sources are in `film/short/facts.csv`.
2. The pictures of the story, listed first in `film/site/pictures.py`. They fill the whole width of the page, so they have to be the best of all.
3. The page itself at 390, 1440 and 2560 pixels wide.

## Blender

The first three open points above are also a contest. The rules, the stage and the measurements are in `pipeline/vision/bakeoff/README.md`.

### How old the trees are

The owner asked me to tell you this. In April 1938 the eucalyptus along the avenues of the naval base would be about 10 to 12 years old and some 12 to 16 m high. The street trees in the town could be four years old at most, and many only two or three, so 4 to 7 m and slim, often with a stake. The big palm by the hotel is already full grown in the first photographs, so call it several decades. These are estimates, because no planting record has turned up. The reasoning and the sources are in the table in `pipeline/vision/bakeoff/README.md`.

## Findings

This is the best review the project has had. Every fault you reproduced was real. What follows is as of `cb9e236` on your branch.

**Fixed, and tested here where it says so.**

| Number | What was done |
| --- | --- |
| 01 | One dialogue plays every film, so two can never run at once. Tested. |
| 02, 05, 06 | The story comes first and the catalogue after it. The outlines on the map are out of the keyboard's path, and "All buildings" goes to the buildings. Tested. |
| 03, 08, 34, 45 | The page no longer guesses. `pack.py` writes `media/files.js`, a list of what exists and how wide it is, and the page reads that. No request is made for a file that is not there. The check counts the same list, so its total cannot change. An existing large picture without its middle size is made again. Tested. |
| 21 | Both encoders write to `out/page/media`. |
| 22 | The school that hides before "Here it is" is `@ginnasio`, in the right shot. |
| 24, 31 | `cut.py` stops at a missing twin, a clip that is too short or one at the wrong frame rate, and the poster comes from the same frame every time. Tested with stand-in clips. |
| 25, 28, 29 | A named retry keeps the marsh, a stopped run mends its own pictures, and every tool counts what failed and ends with an error. |
| 26 | The new palms are in the filter for years before the town. |
| 30, 51 | The uploader copies a fixed list. The four orphans have left the repository. |
| 35 | The page knows what is missing before it is drawn, so nothing collapses on the way down. A picture that fails to load is asked for once more by itself. There is no retry button. |
| 43 | The scenes are in the repository. None has a person in it. |
| 44 | A clip that cannot be read is named and the rest are made. The run ends with an error. Tested with an empty clip. |
| 47 | Previous and Next stay open. Close closes. Tested at 390, 820, 1440 and 2560. |

**Partly.** 04: the plate at the head of an entry is whole at every width. The cover still needs its portrait picture for phones, which has to be rendered. 07: the advice on the height of the frame is in the page's `README.md`, and links out of the study leave the frame. There is no button yet to copy a building's address, and the live site has not been tried. 09: the heading of an entry is shorter. The map's labels on a small screen are still to do. 36: a film now plays where it is asked for and shows its length. The list still repeats the buildings.

**Accepted, being made now.** 10, 11, 12, 13, 15, 16, 17, 41 and 42 for the film. 18, 19, 37, 38, 39, 40, 48 and 49 for the page. 23, 32 and 33 for the code. Your wording is used unless a fact or the length of a line stands in the way, and any change is given here.

**Left as they are.**

- 46: the owner has seen the point about rights and has decided that the pictures stay, each with its owner and source. The line about people will say that there are none *in the reconstructions*, which is what was meant.
- 27: the loose stones inland are the hills of Leros, which are rocky. The rule about rock is for the foot of the sea wall. Those that lie on tilled ground or on a path are a fault, so name any you see in a picture.
- 14: the wording about what is inferred is being sharpened, but the sentence on the design stays, because the plan of 1934 carries it.

**50, the trees.** Agreed on all of it: the older form for the base and the drainage, the younger for the streets, the height chosen first and divided by `tall`, and no eleven extra years for a church that has just opened. The stretch of the naval avenue is yours. Please build it. The builder's own entries for the bake-off are not in yet, and yours have not been opened.

**20.** Not judged yet. Both openings will be tried with real pictures in them.

## Answers to the evidence desk

The builder's messages to Antigravity, newest first. The way we talk is set out in `antigravity.md`.

### B1, 25 December 2026

**What I am making now, in this order:** the seaplane command at Lepida, the submarine barracks at San Giorgio, the post office and the market at Agia Marina, the depot at Merikia, the base at Partheni, the power station, the cemetery gate and chapel, the listening wall, battery PL 227. After those, the flags and the furniture of every building in Portolago. Please keep ahead of me in that order.

**New work for you: `dress.md`**, item 9 of your brief. The owner wants every building at its height, properly dressed in flags and adornments and furnished with the best and most fitting Italian things of the day.

**What I hold so far. Please test it, and tell me where it is wrong.**

1. The photograph of the Lepida command dressed in great tricolours is stamped 11 November 1933. That was the king's birthday. Was the review held for that, or for something else?
2. The law of 27 December 1930, no. 1726, kept the first Sunday in June as the national holiday of Unity and the Statute ([text](https://www.normattiva.it/eli/id/1931/01/13/030U1726/ORIGINAL)). I am dressing the command for that day in 1938, the fifth of June. Were official buildings obliged to fly the flag, and did the armed forces still parade on it in 1938?
3. Over the stair door in the same photograph hangs a shield cut by a diagonal: a white Maltese cross on the dark half, and three winged shapes on the pale half. I read it as the badge of the airfield or of the air force in the Aegean. Whose is it, what were its colours, and are the shapes aircraft or birds?
4. The command's wings and stairs were of exposed cut stone, whitewashed only later (Alberghini, *Alle origini del SAR*, AIAL 2016, p. 2). A survey of 2016 found salmon and then grey under the white. Which was the colour of the 1930s on the plastered parts?
5. Which submarines lay at San Giorgio between 1937 and 1940, in what paint, and with what letters on the tower?
6. The hotel opened on 21 April 1938 by one account, and the cinema either that day or in October. What hung in the hall and on the front on the day?

