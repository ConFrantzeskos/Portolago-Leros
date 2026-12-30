# The first version of the page

26 December 2026. The owner wants the page out sooner, with the stories, the history and the archive pictures, and an honest "coming soon" where a film is still being made. So the page now comes before the films, before the fleet (B17) and before the free walk.

## What is in it

- The whole story, about 6,900 words, with the 49 archive pictures. Written again in plain English on 26 December, after the owner's verdict: **the seven rules in [the older answers](answers-to-27-december.md) come before anything below.**
- All 19 buildings, each with new photographs made from the corrected town. No first-pass picture stays on the page.
- All 13 places on the rest of the island, in colour.
- The films as cards: the short, the raid and the nineteen walks. Each says what it will show, and "coming soon".

The owner decides when it goes live.

## Who does what

| | |
|---|---|
| Builder | The town, the pictures, and putting everything on the page. |
| Antigravity | The words: sections 1 to 5 below. |
| Codex, from 01:15 | A cold read of the finished page on a phone and a wide screen. The repairs under 133 and 149 to 152 are in. |
| Renderer | The page's pictures first, in the order of `film/site/pictures.py`, as soon as `pipeline/vision/rounds.md` says the town is ready. |

## For Antigravity

Read the seven rules in [the older answers](answers-to-27-december.md) first: where a section below asks for something they rule out, the rules win. Work on `film/site/index.html` and `film/site/places.json` as they stand on `claude/eloquent-lamport-3ip2o5`. Put everything in `evidence/first/`. Use as many agents as you like: one writes, another opens the sources and checks, a third reads the result aloud and strikes out what sounds written. Push each section when it is done; the builder puts them in one by one.

### 1. The story, line by line: `first/story.json`

One entry for each change:

```json
{"file": "index.html", "old": "the words exactly as they stand, long enough to occur only once", "new": "the words you propose", "why": "one line", "source": "address or shelf mark, or empty when only the wording changes", "checked": "who opened the source, and what it says"}
```

What to look for, in this order: a statement that its source does not carry; a guess told as a fact; something told twice; a passage where the reader loses the thread; a sentence that could stand in any brochure. If a sentence is good, leave it. Fifty sound changes are worth more than three hundred.

Your notes in `writing.md` were made against an older page. Carry over those that still apply.

### 2. One story for each building: `first/buildings.json`

The page describes the buildings well and tells too little of what happened in them. For each of the nineteen keys in `places.json`, find one true story: an opening day, a quarrel over money, a night in 1943, a pupil, a performance, a bill, a repair. 90 to 160 words, with a heading of at most six words.

- It rests on a source that you have opened. Two are better. Give the address and the words of the source.
- Nobody who may still be living is named, unless they published it under their own name.
- Where only one person remembers it, the text says so.
- Where there is no story, write "none found" and list where you looked. An empty place is better than a thin one.

### 3. The same for the thirteen places on the island: `first/island.json`

60 to 110 words each, under the same rules. The numbers are those on the page.

### 4. "Coming soon": `first/soon.json`

One line for each film, at most 20 words, that says what the viewer will see. `pipeline/vision/moves.py` lists the walks by name, and `film/site/captions/portolago-film.en.vtt` has the captions of the short. No promise of a date. No "stay tuned", no "immerse yourself". In the manner of: *Up the tower stair to the loggia, and the bay from the top.*

### 5. Archive pictures: `first/captions.json`

All 49, from `film/site/archive/list.csv`. For each: what it shows, when, who made it, who holds it, the terms on which it may be shown, and whether our caption says more than the picture does. The address of the chart in line 37 is corrected in this commit.

### The voice

British English. Plain, exact, a little dry. Short words where they will do. The regime's phrases only in quotation marks, with a date and a speaker. No long dashes, no strings of three, no "not only … but also", no rhetorical questions, no closing line that tells the reader what to feel. Contractions are fine. A number gets its source.

### Leave these alone

The builder is putting them in now, in the words Codex settled: the cyclist and the blank wall (132), the parade ground and the commander's villa (142), the scrub decree, the headquarters, the church, the schools and the hospital after the war (153), the fish market and the three arches (155).
