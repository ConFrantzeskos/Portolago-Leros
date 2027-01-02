# Are we as good as the people who do this for a living?

*2 January 2027. The owner asked how an engineer, a surveyor or a data scientist would do this, and whether we meet or beat their best practice. This is the answer, held against their own texts. Codex has objected, and its objections are in.*

**In short: we have the rules of a good office, and programs that enforce most of them. That isn't the same as a result somebody outside has confirmed, and our measuring falls short for one reason: nobody has measured the town on the ground.**

## How they would go about it

| | The surveyor | The engineer | The data scientist | The heritage scholar |
|---|---|---|---|---|
| First | control points on the ground, measured much better than anything that hangs on them | what is it for, and how good must it be? | the question, and a form that every record obeys | every source listed and weighed |
| Then | from the whole to the part, everything observed more often than needed | one model that all share, and a state for every file: in progress, shared, published, archive | raw data kept apart and never changed, every step a program | what is known, what is inferred, and why |
| The sum | all observations solved at once, with tests for the net and for each observation | checked, reviewed, approved, and by whom | two readers' results compared as numbers | alternatives kept beside the chosen one |
| The proof | 30 points or more that had no part in it | acceptance item by item, then a baseline that changes only by a change order | data held back, faults planted, the whole run again from nothing | the reasoning published, open to be refuted |

## Where we stand

| Practice | What it asks | Ours | Verdict |
|---|---|---|---|
| Whole to part | frame first, detail last | twelve layers from the ground up | **meets** |
| Many observations, one solution | least squares, with tests | `adjust.py`: 297 readings for 36 buildings, 205 more than needed. The global and the local test were missing until today | **meets, since today** |
| Mistakes | anything over three times the limit is explained and never dropped ([ASPRS 2024](https://cnig.gouv.fr/IMG/pdf/251007_gt_cnig_quadogeo_251007_2024_asprs_positional_accuracy_standards_edition2_version2.pdf), section 7) | the same rule | **meets** |
| Independent check points | **30 at least,** spread over the ground, twice as good as the product (the same, 7.14 and C.2). With fewer, one must say so | eight corners of two buildings, from the State's survey of 2021 | **falls short** |
| Ground control | points measured on the spot | none. Everything hangs on one satellite picture | **falls short, and it is the one that matters** |
| Margins that mean something | with a level: root mean square, or 19 chances in 20 | they had no level. Now each building has one at 19 in 20, from the model of the errors, for every corner at once, offset and turn and all: **of 36, 9 within a metre, 17 within 1.25 m, 24 within 1.5 m, none within half a metre.** A first version looked at the middle of each house only and came out too kind; Codex [found it](../../../film/site/review/evidence/acceptance-02.md) | **mended today** |
| Heights | a bench mark, and a levelled line | written levels for ten houses. No bench mark known | **falls short** |
| Blind second reading | wished for more often than done | a rule, and a machine that refuses without the reader's name and the file of the reading. 6 of 122 have that in writing | **above practice as a rule, below it as done** |
| How far two readers agree | the mean difference and its spread, as numbers ([Bland and Altman 1986](https://jhanley.biostat.mcgill.ca/bios601/Surveys/BlandAltman1986.pdf)) | told building by building, never as one figure for each pair of readers | **falls short, easily mended** |
| States and release | work in progress, shared, published, archive, with a check before each step ([UK guidance to ISO 19650-2](https://ukbimframework.org/wp-content/uploads/2020/02/ISO_19650_Guidance_Part_2_Processes_for_Project_Delivery_ThirdEdition.pdf), 2.2) | found, checked, read alike, verified, locked; fingerprints; numbered bases | **meets** |
| Where each thing comes from | the reasons, documented | over 2,000 claims, each with its source, grade, margin and second reader; the Mercato's 300 pieces tied to theirs | **above what we have found published** |
| Tests of the tests | planted faults are rare outside software and laboratories | every start of `canon.py` and `accept.py` | **above** |
| Nothing breaks unseen | every program run after every change | `adjust.py` had been broken since 30 December and nobody knew. It is in the checks now | **fell short, mended today** |
| Others can use it | an address that lasts, a licence, known formats, provenance ([FAIR](https://www.go-fair.org/FAIR-principles/)) | open tables, a licence, and a form that maps to the museums' standard. No lasting address and no deposit | **falls short until the first edition** |
| Somebody from outside | review by a person of the trade | AI models check one another. No surveyor and no architectural historian has looked | **falls short** |

*Not read: ISO 19157 on the quality of map data and ISO 19650 themselves, which are sold; the Australian guideline on survey control and Historic England's specifications, whose sites refused us; the FAIR page, known from a search only.*

## What we do about it

1. **Every margin carries its level: 19 chances in 20.** The harder of the two, chosen by the builder and Codex before either had looked at who would pass. What can't reach it is conceded, with the reason.
2. **Two readers, one figure:** for each pair, over all things both have read: mean difference east and north, spread, number. Comes out of the crediting that Codex does now.
3. **`adjust.py tests`** runs with `check_repo.py --canon`.
4. **A day on the ground.** A surveyor with a satellite receiver and a level, 99 points that still stand as they were: corners of plinths, kerbs, coping of the sea wall, thresholds. **49 of them are named beforehand as check points and kept out of every sum.** The rest gives control and heights at once, and nothing we can do from here replaces it. [The list and the plan are ready](../../../film/site/review/survey/points-in-lakki.md); who goes, and when, is the owner's.
5. **Two people from outside,** a surveyor and an architectural historian, before the shells are locked. The owner's.
6. **A lasting address and a deposit** with the first edition. The owner's yes first.
