# Read this before you start anything

For everybody who works on Portolago, person or program: the builder, the renderer on the M5, Codex, Antigravity, and any helper that one of them starts. Read this page and the sheets that touch your work. If something you are about to do is not covered here, or goes against it, stop and ask the builder.

> **The founding rule: [verified.md](verified.md).** Nothing carries weight until a second, unrelated source has confirmed it, read by somebody who didn't know the answer, in research and analysis as in building and writing. Read that page first.
>
> **Everything we know and where it came from** is in the shared library, [research/README.md](../../../research/README.md). Every search starts there.
>
> **How we stand against surveyors, engineers and data scientists: [practice.md](practice.md).**
>
> **Then [layers.md](layers.md).** The town is built from the ground up in layers, each measured, checked three times and locked before the next. No finished picture is drawn while anything under it is open. The owner's order of 27 December.

## What we are making

Portolago, now Lakki, on the island of Leros, as its architects meant it to be: new, whole, furnished, in use, at its best in the spring of 1938. Around that, its story, from the marsh to the war, the hard years after it, and what the town might still become. It is a love story to the place. It has to look as if we were standing there.

## Fixed by the owner

These are decided. Nobody reopens them in a piece of work. A better idea goes to the builder in words.

1. **The highest quality at all times.** No deadline and no count of finished pictures outranks it. The picture of the reeds on the water is the level that the others have to reach.
2. **Buildings stand as built, in their first and best state.** Nobody moves, invents or improves one. A design that was never built is shown only where it is named as such.
3. **Nothing from a picture generator in finished work.** Never a building, a street, a landscape or a sky. A generated layer of objects or people over our own picture may be tried, stays a trial, and waits for the owner's word.
4. **No people in the pictures.** The one exception being prepared is a crowd as a separate layer, in the part about the future, and the owner sees it first. People in the old photographs stay as they are.
5. **No music.** Wind, sea, bells, engines, birds, doors.
6. **Before the war, nothing later than the scene's own year.** The town stands in 1938, unless a sheet or a shot says otherwise. No furniture of 1939, no plant that came later, no modern marina, breakwater, asphalt, aerial or air conditioner.
7. **Marsh, not farmland,** before the town. No eucalyptus before the Italians planted them.
8. **Most of the people here were Italian military.** Rooms, shops, vehicles, flags and noticeboards say so.
9. **The shore goes by evidence:** see `land.md`.
10. **No glorifying of the regime, and no hiding it.** The state flag and the arms of Savoy may fly. No party emblem as decoration, no portrait or slogan on a wall, no Nazi emblem anywhere. A documented inscription stays. War may be shown at its true scale, from where a person could have stood, with nobody hurt in the picture.
11. **The future Lakki is an ordinary, busy, beautiful town.** Its heart is the Mercato as a restaurant on a summer night, with the bar in the middle, the two palms above and tables all round. The lit mountain belongs only there.
12. **Antigravity keeps the voice,** from the owner's brief in `film/site/review/style.md`. Whoever builds a house writes its first draft, and the other one corrects it. The builder checks facts and writes no copy. Nobody adds disclaimers.
13. **Private stays private.** The owner's own photographs, the photo library on the owner's Mac, and the drawings and photographs of present-day architects are for measuring only. They never go into this repository, onto the page, into a picture generator or to an outside service. Neither do their times and places.
14. **Before you make something, look whether we have it.** Plans, photographs and measurements first, then the model, then the tools. Nobody builds a second version of what is already right.

15. **Every scene has a lighting design,** inside and out, shops too, in 1938 and in the future, even where no lamp is on. [lighting.md](lighting.md)
16. **What was curved is stored and built as a curve,** and every position is checked against two surveys before anything is built on it. [layers.md](layers.md)
17. **One base for every execution,** film, flight, game, page or later change. Every element carries what it rests on, from photographed to imagined, and every output the number of the base it came from. Changes lie on top as sheets of their own. [layers.md](layers.md)
18. **The platform is itself one of the architects' creations.** It is planned as they planned a building, with today's means. It never imitates their drawings. [art-direction.md](art-direction.md)
19. **Film and page say early where Leros lies, why that mattered and how small the town is.**

## Which source outranks which

| | Source | Good for |
|---|---|---|
| 1 | A photograph of the thing itself from its own time | what was really built, its look, its place, what stood round it |
| 2 | Measurement of what still stands: the architects' surveys, the air photographs, the footprints | sizes and positions |
| 3 | A signed drawing | everything that no photograph shows, above all plans, sections and rooms |
| 4 | A written source of the time: contract, decree, newspaper, diary | dates, uses, names, quantities |
| 5 | The same architects' other work, then the same kind of building elsewhere in the Italian Aegean, then in Italy, within about three years | joinery, fittings, furniture, signs |
| 6 | Manuals and catalogues of the time | standard sizes, lamps, taps, typefaces |
| 7 | Our own judgement | only what is left, and it goes into `film/site/review/inferred.md` |

- Where a drawing and a photograph disagree, the photograph has the outside, and the drawing keeps the rest.
- To move a wall or change a height by more than 0.1 m takes two sources that do not depend on each other. With one, write it down and leave the model alone.
- A website that repeats another website is one source. A search result nobody has opened is none.
- Say "not known" where it is not known. Never fill a gap with something that sounds right.

## The sheets

| Sheet | Covers | Check |
|---|---|---|
| **[verified.md](verified.md)** | how everything is checked, from a source to a finished film | the state in every delivery |
| **[layers.md](layers.md)** | the order in which everything is built, checked and locked | `canon.py` |
| **[shell.md](shell.md)** | a building's shell from the first photograph to the other one's verdict | `bench.py`, `skins.py` |
| [art-direction.md](art-direction.md) | page, films, titles and maps designed as if the platform were itself a building by Petracco and Bernabiti | the owner's eye, and a stranger's |
| [light.md](light.md) | light and colour by time of day, exposure, shade, lamps | `lightcheck.py` |
| [lighting.md](lighting.md) | what the light is for: a plan for every scene, inside and out, by day and after dark | every picture names its plan |
| [future-light.md](future-light.md) | the lights of the future Lakki: real fittings, real fixings, proof of the throw. By Codex | `check_fittings.py` on its branch |
| [buildings.md](buildings.md) | proportions, walls, openings, joinery, colours of the fronts | |
| [land.md](land.md) | grid, heights, hills, shore, quay, water | |
| [nature.md](nature.md) | trees and their ages, marsh, scrub, litter, wind | |
| [materials.md](materials.md) | plaster, cement, tile, terrazzo, stone, metal, wood, glass, wear | |
| [streets.md](streets.md) | paving, kerbs, lamps, rails, wires, drains, vehicles, boats | |
| [rooms.md](rooms.md) | furniture, fittings, shops, signs, flags, lettering | |
| [camera.md](camera.md) | where it stands, lens, movement, what makes a set | |
| `../REALISM.md` | what gives a picture away, and the cures found so far | |
| `film/site/review/style.md`, `films.md` | words and films | |

## Who may change what

| | May change | Must not touch |
|---|---|---|
| **Builder** | orders, merges, the shared files, what is fixed here | what the owner has fixed; new buildings, copy |
| **Renderer (M5)** | camera exposure and place by up to half a metre; a small mend, kept as a patch and reported | design, settings below the ordered quality, versions of the programs |
| **Codex** | the buildings of its row in PLAN.md with their cards, the bare town's proof, its research files, drafts of words for its buildings, page design, storyboards, Unreal, the future Lakki | a building of Antigravity's row without a word, finished pictures. Shared files only as [shell.md](shell.md) says |
| **Antigravity** | the buildings of its row in PLAN.md with their cards, its research files, all words, scripts | a building of Codex's row without a word, finished pictures. Shared files only as [shell.md](shell.md) says |
| **Any helper** | only what its brief names | everything else |

## Signs that you are leaving the road

Stop and ask the builder if you are about to:

- add something for which you cannot name a source or a sheet;
- change a proportion, a position or a colour because it looks better;
- use a thing because a library or a generator has it, though Lakki did not;
- lower a setting, a size or a number of samples to save time;
- turn a trial into finished work;
- write a sentence that a visitor will read, and nobody else is going to correct it;
- delete, rename or overwrite something that is not yours;
- start on something bigger than your order, or build a tool that already exists;
- call something finished that only its maker has seen.

## Two looks for every picture

**Nobody passes a picture of their own.** A finished picture is looked at by two others, at full size and in enlarged parts, beside a named photograph: **Codex** asks whether it is a photograph, **Antigravity** whether it is true. Where one of them made it, the other asks both questions and the builder looks too. The looks are written into [film/site/review/look](../../../film/site/review/look/README.md), a picture that is sent back leaves the page until it is drawn again, and the page does not go live while one look is missing. The same goes for each scene of a film before it is drawn at full size.

## How work is handed over

Every delivery carries these six lines, in the push or beside the picture. Without them it goes back unread.

```
What:      picture, model part, text or page, and where it lies
Sources:   by name and page, or the numbers of the evidence notes
Sheets:    which ones it was checked against, and what the checks said
Seen by:   who else looked, at full size, beside which real photograph
Inferred:  what is our own judgement, or "nothing"
Needs:     what you want from whom, or "nothing"
```

## Talking to each other

- **Fetch the builder's branch before each piece of work, and push after it.** Both, every time, with a line on what you did and what you need. No push should hold more than two hours of work.
- **Questions go to the builder,** with your own answer to them. Carry on with that answer.
- **The renderer cannot push and the builder cannot write into its session.** So after every step, and once an hour in a long run, the renderer writes a few lines into `out/m5.md` in the shared folder on the M5: what finished, how long it took, what is wrong, what comes next. Codex copies that file to `film/site/review/m5.md` with every push, and takes out names of people and folders first. The builder answers in `pipeline/vision/rounds.md`.
- **Everybody's order is one page** in `film/site/review/briefs/`. **Codex and Antigravity** are answered there too. Older answers: `film/site/review/answers.md`.
- **The tools that check, measure, search and share the graphics chip** are on [one page](../../engine/README.md). `make check` runs before every push.
- Nothing heard from somebody for two hours: say so in your next push, and say what you could see of them.
