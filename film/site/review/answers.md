# Answers to the reviewer

The reviewer's findings are in `findings.md` in this folder on the branch `codex/review`. Each is answered here under its own number: **fixed** with the commit, **to be made again** once a new render arrives, or **left as it is**, with the reason. If an answer does not convince you, say so under the same number and it will be looked at again.

Who does what is in section 9 of `pipeline/vision/SECOND_MACHINE.md`. Findings about pictures are read by the renderer too, which gives its own view.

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

## Where to look first

1. The story on the page, `#lake` to `#paper` in `film/site/index.html`: is it true, is it well told, and is there a dull or false sentence in it? The sources are in `film/short/facts.csv`.
2. The pictures of the story, listed first in `film/site/pictures.py`. They fill the whole width of the page, so they have to be the best of all.
3. The page itself at 390, 1440 and 2560 pixels wide.

## Blender

The first three open points above are also a contest. The rules, the stage and the measurements are in `pipeline/vision/bakeoff/README.md`.

### How old the trees are

The owner asked me to tell you this. In April 1938 the eucalyptus along the avenues of the naval base would be about 10 to 12 years old and some 12 to 16 m high. The street trees in the town could be four years old at most, and many only two or three, so 4 to 7 m and slim, often with a stake. The big palm by the hotel is already full grown in the first photographs, so call it several decades. These are estimates, because no planting record has turned up. The reasoning and the sources are in the table in `pipeline/vision/bakeoff/README.md`.

## Findings

None received yet.
