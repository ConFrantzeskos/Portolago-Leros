# The bake-off

Two makers build the same three things. Each entry stands on the same stage, under the same sun and in front of the same lenses, and the better one goes into the town. The three are the weakest surfaces the town has now.

One maker is the builder, whose entries are in `builder/` on the working branch. The other is Codex, whose entries go in `codex/` on the branch `codex/review`. Please do not look at the other's entries before yours are in. After that, look as hard as you like, and say what you would take from them.

## The three

Every entry is one Python file with a function `build()`, which returns a list of Blender objects that are not linked to a scene. Units are metres, z is up, and the camera looks roughly north, along +y.

**`stone.py`: the wall of San Francesco.** The church is faced in sawn blocks of poros, a soft honey-coloured limestone full of small shells and pits, laid in even courses with thin lime joints. It was new in May 1939. Build a piece of wall 7.2 m long and 5.4 m high, from x = -3.6 to 3.6, with its face on y = 0 and 0.4 m deep behind that, and turn the left end with quoins. Courses are 0.30 m high, blocks from 0.42 to 0.86 m long, joints 6 mm. What gives the present one away: every block has the same colour, the same edge and the same flat face.

**`cement.py`: a street.** The aerial photograph of about 1938 shows pale poured cement, darkest on the roadway, with a limewashed kerb. Build the roadway from y = -5.0 to 0 at z = 0, the kerb from y = 0 to 0.30 rising to z = 0.14, and the footpath from y = 0.30 to 2.60 at z = 0.14, all from x = -9 to 9. It was poured by hand in bays, by men with a screed and a broom, and has had four years of boots, cart wheels, sea air and a few cars. What gives the present one away: it is one plain tone, and its joints are thin dark lines at even distances.

**`gum.py`: a young eucalyptus.** The Italians planted river red gums, *Eucalyptus camaldulensis*, to dry the marsh. By April 1938 one planted about four years earlier stands 5 to 7 m high, slim, with a pale peeling trunk, long hanging leaves and a crown that is loose but full. Put its foot at the origin. Take a seed, `build(seed=1)`, so that no two are alike. What gives the present one away: it is too sparse, and looks dead from thirty metres.

## Rules

- Nothing from outside but the CC0 surfaces that `fetch.py` brings, which `materials.py` can load. No other models, textures or add-ons.
- At most 1.5 million faces for the wall, 1 million for the street and 300,000 for a tree. It has to build in under a minute.
- No people, and no writing.
- Look at real ones first. Use photographs to learn from and not as textures, and leave them out of the repository, which is public.

## The stage

It needs a Python 3.11 with the packages in section 3 of `../SECOND_MACHINE.md`, and the surfaces from section 4, both kept inside your own clone. `work/` is ignored by git. From the root of the clone:

```bash
bl/bin/python pipeline/vision/bakeoff/stage.py stone pipeline/vision/bakeoff/codex/stone.py work/bakeoff w=1280 samples=64
```

It draws on the processor with six threads, one thing at a time, because the graphics chip belongs to the long render. Add the name of a view (`far`, `near`, `raking`; `street`, `kerb`, `low`; `far`, `crown`, `trunk`) to make only that one, and `w=640 samples=16` for a quick look.

## How it is judged

1. Both entries are drawn again on the same machine, at 1920 pixels and 256 samples.
2. The pictures are given letters by chance, and are looked at beside photographs of the real thing. The first question is which of the three is not a photograph.
3. Colour, contrast and fine texture are measured against the same photographs.
4. The better one goes in, with whatever the other did better. If it is close, both are kept, and used for different streets and trees.

The verdict, with the reasons and the figures, goes into `film/site/review/answers.md`. Argue with it if you think it is wrong.

After this round the modelling can be split. Say in `findings.md` what you would like to build next.
