# The record: one form for every claim

1 January 2027 · Builder's form · Codex broke it in four places on the first afternoon, and it is mended

Everything we know about Portolago lay in twelve kinds of file: the ground in `canon/`, the sources in the library, the readings in the dossiers, the facts of the film, the notes in the building code. Each is good where it stands. None of them could be asked the two questions that matter: **what does this wall rest on, and what falls if this source is wrong?**

`research/record.py` joins them. It moves nothing, copies nothing by hand and changes no file. Whoever corrects a claim corrects it where it is kept, and the record follows.

```sh
python3 research/record.py                 # what is wrong
python3 research/record.py gaps            # what is missing, building by building
python3 research/record.py about market    # everything claimed of one thing
python3 research/record.py on X0183        # everything that rests on one source
python3 research/record.py write           # the whole of it as open tables, in work/record/
```

## The form

**A thing** has a name that never changes: `market`, `market.stall`, `edge.town_wall`, `land.streets.7`, `town`. It belongs to a layer and may be part of another thing.

**A claim** says one thing about one thing:

| Field | What it holds |
| --- | --- |
| `about`, `asks`, `says` | the thing, the question, the answer. The questions are ten: was it there, where, how high, what shape, what surface, what room, when, who made it, what for, what happened |
| `unit`, `out_by` | in what, and how far it may be out |
| `period` | the time it speaks of. A drawing of 1934 says what was meant, never what stood in 1938 |
| `grade` | the letter of [layers.md](../pipeline/vision/standards/layers.md#how-far-to-trust-each-thing) |
| `basis` | `source`, `inferred` or `not known`. There is no fourth, and no claim without one |
| `limits` | what the reading can't carry |
| `words`, `sources` | the source as it was written down, and its number in the library |
| `roots` | the unrelated originals behind it. Two readers of one picture are one root |
| `judged` | who looked at it blind, and the verdict |
| `kept_in` | the file where it is corrected |

**A source** is a record of the library, as before.

**What the program refuses:** a claim with no source that doesn't say so, a number that the library doesn't have, a thing that nobody has named, a question that isn't one of the ten, one name used twice. [Each of them is planted and caught](test_record.py).

## How far a claim has come

**1** a source in words · **2** tied to the library, so that somebody else can open it · **3** a candidate: two unrelated roots, or a judge who passed this very part, and nobody who holds it back. The program counts strings and can't see whether two roots are truly unrelated. So 3 is where the blind check of [the founding rule](../pipeline/vision/standards/verified.md) begins, and only what has come through it may carry something else. Codex broke the first count: a shell that he held back had passed on Antigravity's vote alone. [His cases](test_record_review.py) run with every push.

## Where it stands on its first day

`gaps` prints it afresh. On 1 January, 15:40 UTC: about 800 claims on about 200 things. Fewer than one in ten has come to 3. A third still named their source in words only, mostly the ground; Codex's table cut that to one in seven by the evening. The places of the buildings are the strongest part.

**What the architects wrote.** [record/written-dimensions.csv](record/written-dimensions.csv) has 423 heights and widths from the sheets, one figure to a row, with the two ends that it runs between. They had been read in December and lay in fourteen pages that no program could ask. Figures that stand in one chain on a sheet carry its name, and a test adds each chain up: all but one come to the total beside them or to the total of the next margin. The one that doesn't is the school's rear block, 10.95 against a written 11.00, and that is the sheet's own slip. All of it says what was **drawn**. The town hall was drawn 9.60 high and stands 9.30, the church tower was drawn 16.00 and stands about half a metre taller. The section of the Mercato had been looked at many times and never entered: its outer wall was drawn 6.20 high and stands 5.67, the rim of its court was drawn 8.20 and stands 8.39.

**The school's own furniture.** [record/furniture.csv](record/furniture.csv) has 31 claims from the architects' furniture sheets for the school: the chapel bench, the worktable, the headmaster's bookcase, the glazed cupboard, the round table, the chair and the ironwork of the doors. They are known from two prints each, all of one set of sheets at the archive on Lero, so a size that reads the same on both is one witness. In the drafts of the walk only the chapel bench follows its sheet. The rest of the school's furniture there is still ours and will follow these sheets when its layer comes up. The sheets were numbered to eight at least. We know numbers 1, 3, 4 and 8, and two or three whose number is cut off.

**Under the streets.** The two site plans of the INCIS houses (O0712, O0713) were drawn for fences and sewers, and only their levels had been used. They give the pipes too: 1.00 m under Viale Impero, 0.50 m under Viale del Re, 0.30 m under the side streets, round shafts at the crossings, and cesspits and inspection pits at each house. The foundation sheet of the church (W0128) sends its drain to a street sewer as well. So manholes belong in the streets, at those crossings. Whether the pipes were laid just so, nothing we hold says.

**Who built what, from a text we had used for its pictures.** [record/makers-and-dates.csv](record/makers-and-dates.csv) takes its first 33 claims from pages 350 to 361 of Livadiotti and Rocco (1996), X0037 to X0041. It names architect and contractor building by building. Three things in it change what we say: Bernabiti helped Petracco with the school, the navy's engineers designed the sailors' barracks after turning Petracco's design down, and the ground was made firm with tree trunks and iron beams under concrete. In December 1935 most of the town was still going up.

**The same again for the book of 1999.** The text of Martinoli and Perotti on Lero (X0183, pages 224 to 273) was read from end to end on 1 January and gives 63 claims more, in the same file and in [record/rooms-and-surfaces.csv](record/rooms-and-surfaces.csv). It cites the newspaper of the day and the letters of the governor, so many of its dates are near the event. Where it bears on what we draw: the church was finished only in May 1939; of the workers' houses the first was still being built that October; some of the ten INCIS houses were unfinished in 1938. **One quarrel is open:** the newspaper of 28 November 1933 names Silvio Gennari and son as builders of the customs house, the book of 1996 names the engineer Bocesare. Both books draw on the same archives at Leros and Rhodes, so where they agree they count as one line of evidence until a sheet or the newspaper itself is read.

**And the doctorate of 2015.** Kostopoulos (O0755) passes on much of both books. Only what he adds from the gazette, the archive at Rhodes, local writers and his own looking has gone in, 36 claims. Two are open. He gives the cinema a sliding metal roof, without a source. The air photograph of 1940 shows none, so the model stays as it is. He has the church begun in 1935, and dossier 01 has 1937.

**The Caserma Regina has a plan.** [record/rooms-on-the-plans.csv](record/rooms-on-the-plans.csv) takes the names of the rooms from two original sheets. O0716, of August 1934, gives the whole ground floor of the Caserma Regina: armoury, guardroom, three cells, dormitories, mess, kitchen and canteen. We had drawn the rooms behind that front as a guess, because the sheet was found later and nobody went back to the model. That is what this record is for.

O0704 did it again. It is the drawing for a shop house with the owner's name on the roof, Fiorillo. Our model has the tall window between two round lights that the drawing shows, and nobody had asked what it was for. The plan beside it says: a studio, a darkroom, a waiting room. He was the town's photographer.

And once more in the middle of the town. The plans of the Mercato's clock tower, July 1934, put a kitchen and a room on the second floor, a room, a washroom and the works of the clock on the third, and a water tank with a terrace on the fourth. So the tower was planned as a clock, a water tower and a home. The thesis that printed the sheets says whose: the caretaker's (Raspollini 2020, p. 41). We had used her drawings for weeks and not taken in the page beside them.

**Rooms and surfaces are the weakest.** What we built there was explained in a page of prose, [inferred.md](../film/site/review/inferred.md), which could be read and not asked. It is now [record/rooms-and-surfaces.csv](record/rooms-and-surfaces.csv), one row for each statement: 94 of them, more than half ours and not the architects'. In the table an `i` marks what is inferred and a `?` what nobody knows. One statement about the hotel had no source to give, so it stands there as not known until somebody finds one.

Two heights had no source at all, those of the officers' club and the Casa del Balilla. Both had been read off the ground. They say so now.

## What comes next

1. Every phrase in the canon gets its number: `canon-sources.csv`, with the columns `file`, `entry`, `words`, `number`, `page`, `sure`. The program reads it as soon as it is there.
2. Every reading is tied to its thing: [record/links.csv](record/links.csv). The builder has done files 07 to 10 and 22. Codex does his own: 03 to 06, 15 to 19 and the rest of `readings.csv`.
3. The Mercato part by part: [record/market.csv](record/market.csv). Started with what the plan of July 1934 writes. **What was built is asked separately for each,** because agreement with the drawing has to be shown and not assumed.
4. Done on 1 January: the notes in the building code are claims now. Each building has its own file in [record/](record/), one row to a part, with the size, how far it may be out, the pictures it was read on and who has judged it. Until then those margins sat in comments that no search reached. **Whoever changes a building changes its file in the same push.**
5. The model carries the names: a wall picked in Blender, in Unreal or in the browser answers with its claims. **Begun with the Mercato on 2 January:** `python3 objects.py market` ties its 300 objects to their parts, `python3 objects.py market "market_column_01"` tells what stands behind one of them. It answers the other way round too: what in the model no source speaks for, and what in the record the model hasn't got. Its first catch was two palms.

## How others will read it

The tables open in any program. The names map on to what museums and engineers use, so an export needs no new research: a claim is an *attribute assignment* in CIDOC CRM (E13) with its belief and its premises in CRMinf, a source is an *information object*, a thing is a *built thing* of CRMba or an element of IFC. The mapping is written when the first edition is made, and tried by opening it in somebody else's program.

**The school and the Mercato by their ground-floor plans (1 January, O0711 and O0709).** Thirteen runs of figures were read and every one adds up. They caught a slip of ours: the school's classrooms are 5.00 m deep, and the record had 5.90. The model had it right. The plans also name the rooms: workroom, parents' room, two rear classrooms and an inner court with one round end; fish shop, two butchers, twelve stalls. Two small words in the Mercato's rear corner are still unread.
