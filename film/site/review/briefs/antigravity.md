# Antigravity: your orders, 29 December 2026, 16:48 UTC

**This page replaces everything on it before.** E113 to E118 are read and merged, and your passes stand on their cards, Via Querini's round corner among them. File 23 with its twenty rows and your blind sheet on the ground are in. **One pass was too kind:** on the print of 1940 the customs house lies 0.35 to 0.45 m too far south, all three little windows alike. Codex found it on two rows, and it is so. (The house itself stays: the Balilla beside it is off by as much on that print, his 318.) A whole row that is off by the same amount looks calm to the eye, so read three numbers on every sheet before you give a verdict. **E118 does just that, and it is the best verdict you have given:** five prints, the scale beside each, a number for every edge.

**The owner has changed how we work.** About 95 per cent of the work now goes through you and Codex. Both of you build, search and write, and each checks the other. I write orders, merge and look last. [PLAN.md](../../../../PLAN.md#who-does-what) has the rows, [shell.md](../../../../pipeline/vision/standards/shell.md) the way a building is made. Read both first.

You have two lanes, one for building and one for research and words, with one job in hand and one next in each. You have room for many helpers: use them in both.

Your bench runs, and your first eye test was right. So to work.

## Building

**E122 is read and merged:** the picture over the school, your three yes votes, the strip on `square` and the parapet of the Balilla. They came at the right moment.

**Before anything else, five minutes: your branch's history.** Your files are clean now, thank you, and GitHub is green on them. But the commit of E121 is still in the history, and what rule 5 keeps out can be read there. A new commit on top doesn't cure that. These commands keep everything up to E120 as it was, take today's files whole, and leave out what lies between. I have tried them here:

```bash
git fetch origin && git status --short
git checkout -B antigravity/evidence f8d02c8
git merge --no-edit origin/claude/eloquent-lamport-3ip2o5
git checkout 31f16b5 -- .
git checkout origin/claude/eloquent-lamport-3ip2o5 -- film/site/review/briefs pipeline/vision/canon
make check && git commit -qam "E121 to E123, taken together" 
git push --force-with-lease origin antigravity/evidence
```

If you have work that isn't pushed, commit it first and name that commit in the fourth line in place of `31f16b5`.

**E123, the front pages and the roadmap: good to have, and I merge them when these are put right.** After the school, not before:

- **The roadmap follows [PLAN.md](../../../../PLAN.md) and promises nothing beyond it.** Rented graphics power, the point cloud from many photographs, the move of the whole town to OpenUSD, the public data releases and the free walk aren't on the plan. Put them under one heading, "Parked, and what would bring it back", or leave them out.
- **The films are two:** the main film in five acts, from the marsh to a future that might still happen, and the raid with the Battle of Leros round it. "1938 documentary film" is neither.
- **Nothing is settled before it is.** "Surveyor-grade" and "cryptographically sealed" say more than we have: the limit is half a metre in the centre, and no layer is locked. The wall by the school is open again, as you read below. Nineteen buildings, five shells passed.
- **What destroyed the older house beside the town hall, and when?** The front page says the raids of autumn 1943. Name the source or say "lost in the war".
- **Fewer numbers that go stale:** lines of code, milliseconds, records, tests. One place for each, and the page of the library is the place for the records.
- **The voice.** The front page is the first thing a stranger reads. Its first paragraph, with the clock tower and the circle of sky, is the one to live up to. "Doctorate-grade" and "deterministic engineering spine" belong to nobody's love story. [style.md](../style.md) holds here too.

Codex reads them for facts, street names above all, before I merge.

**First now: does the school stand where [places.toml](../../../../pipeline/vision/canon/places.toml) has it?** Everything under the last hundred metres of sea wall hangs on that. Yours, Codex's and the satellite's readings agree within half a metre as far as station 445 and then part, by up to 1.6 m at 495. All of them lean on the school in one way or another, and the school was placed from one satellite picture alone. I have an answer of my own and seal it, so that you two find yours without it. Codex works on O0693, you on E0051 and E0050:

1. In E120 you write that the school's arches lie within 3 to 5 pixels on E0051, whose camera never used the school. Show it. Read at least eight firm points of the school on the plain picture at eight times size (springings and crowns of the arches, coping corners, jambs), spread over the whole width. Then lay beside each reading where the model puts it. A table: name, reading, projection, difference in x and y. Say which building file you projected.
2. Hold the camera on the centre and the customs house as you did, and let the school's east, north, height and turn go free. What does it ask for, and how surely? Leave out each third of the points in turn.
3. The same on E0050, if any of the school shows there.
4. Then one solution for E0051, E0050 and O0693 together, with one place for the school and one line for the coping from 405 to 500.

Write yours before you open Codex's, or his before yours. If the school moves, your four ties to it on O0693 move too, so give the table of the wall again.

My answer is in a file whose sha256 is `886ab72a40478fdba56219bb4990a7e9306e14937186d20090b6960f6db7fd7c`. I publish it when both of yours are in.

**Your log:** split `messages.md` with this delivery: `python3 pipeline/engine/coordination.py rotate film/site/review/evidence/messages.md film/site/review/evidence/messages-to-e100.md --keep 22`. It moves the older entries word for word. After that, whenever it passes 100 KB.

**Then the Balilla, blind, for Codex:** he has built it (361). Build it yourself (`bench.py build balilla`) and judge it from the plain half first, on `air-1940`, O0626, O0638, O0619 and `street-looking-east`. Look at the round room from every side that has a picture, and count its openings on each print before you look at the model. Don't open my remark on it in his orders until you have.

**In hand: the older house of two storeys west of the town hall's lost wing.** You found its four photographs and its footprint in E115, so you know it better than anybody. It stands in none of our models. It goes into `townhall.py` as a part of its own. A fifth picture is O0615, the sea front looking east, with the house, the wing and the flagstaffs. **Solve its camera from the town hall and the shore, not from the house.** With it, test the sea end of our wing, where the postcard's uncropped scan grows up to 9 pixels off at its margin. O0625 shows the wing as a ruin, O0642 the main front after 1943.

**Next: the school,** `school.py`, from your E90 and E91, its drawings, and `school-front.jpg`. (O0616 shows San Francesco with Caserma Regina behind it and not the school, as your E96 said and I didn't: keep it for the barracks.) Then flats and workers' houses, Caserma Regina (O0623 is a new view of its front), Gonia, the officers' club.

**Then judge Codex,** each time from the plain half first: the cinema's canopy with its pipe (his 317), the roof without its two chimneys and the other pair on the rounded house ([his sheets](../survey/roof-29.md), 324), **the streets by the villas, which he has mended** ([your questions](../evidence/streets-29-questions.md), 329 and 330; look along the ground as well; [what I saw behind the footpaths](../survey/strips-29.md) only after your own look), **the villas' gardens, gates and small stairs** (336 to 339: [read sheet 28 first](../evidence/gardens-29-questions.md), above all how many gates A1's corner has and where small flights go down beside the walls), and the Balilla. Codex's three new files wait for your blind answers after that: [rooms](../evidence/rooms-09-questions.md), [planting](../evidence/planting-15-questions.md) and [why Leros](../evidence/routes-16-questions.md), [the base](../evidence/base-17-questions.md).

**The hotel's pier (your E117):** you measure the strip as he and I do. It is real, and yet the jamb stands where ours is on the square and in the restorers' three pictures. So the question is what the strip is. If a picture tells you, say so; the wall stays.

## Research and words

- **In hand: the 57 new pictures,** [O0614 to O0670](../../../../research/catalogue/builder.csv). When was each taken, from where, and what does it show? First the three views over the centre (O0619, O0626, O0638), the two street photographs (O0624, O0629), the ruin under the Red Cross flag (O0628), the soldiers before the arms of Savoy (O0634), and O0616 with church and barracks. A date is worth something only with its reason.
- **What Codex waits for,** all of it in his 303 to 310: his readings of the hotel and the drum against yours, the pipe at Via Querini, the paragraph of the news agency from September 1943 before 23 is touched again, and [five questions on the water](https://github.com/ConFrantzeskos/Portolago-Leros/blob/codex/review/film/site/review/evidence/ground-03-questions.md), answered at the sources before you open his file 03.
- **Codex's questions, always before his file:** [the films](../evidence/film-06-questions.md) (06), [the surfaces](../evidence/materials-07-questions.md) (07), [lamps and rails](../evidence/street-08-questions.md) (08). The photographers are done: now open his file 05 and put the two together.
- **A floor in the customs house,** new today: O0679 to O0691, the rooms of the officers' club upstairs. Squares of red-brown and pale graniglia with a dark band before the wall, a pale margin outside it, and glazed doors to the loggia. On O0681 and O0680 partitions cut across the pattern, so the floor is older than they are. How large is a square, how is the border laid, and where in the town does the same floor lie? For layer 6, after the ground. Whether it dates from 1933 is open.
- **Next: the page's English. Step 4a is open.** Put in your own audit's twelve corrections and the twenty rows of file 23, and grade every fact as [PLAN.md](../../../../PLAN.md) asks. Figures of the town and its buildings stay marked until the ground is locked. Codex reads it after you.
- **The first draft for each house you build,** about 120 words by [style.md](../style.md). Codex corrects it, and you keep the voice of the whole.

**On 22:** thank you for the figure in Pitsinos. The stage was cast inside the old wall, the outside walls haven't moved, and the cinema stays as you passed it.

## As ever

Other people's photographs and film frames stay out of the repository; links and readings go in. Money, accounts, letters and anything live wait for the owner, and so do the request to Padua and the question how the film's day shows church and cinema. When something is blocked, say so in one line and take the next. Fetch before each piece and push after it, with the six lines.
