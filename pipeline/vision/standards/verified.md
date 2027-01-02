# Verified layers: how we do everything

*State of this page: checked. It was written in one night, then held against [how surveyors, historians, engineers and game makers do it](../../../film/site/review/evidence/how-others-verify.md), and changed where they know better. It hasn't yet carried a whole town.*

**The founding rule of this project, by the owner, 27 December.** It holds for research, analysis, tools, building, writing, film and page, for every model and every helper. The other sheets are cases of it.

> **Nothing carries weight until a second source, unrelated to the first, has confirmed it, read by somebody who didn't know the answer. Nothing is built on what is still open. When something below turns out wrong, everything that rests on it opens again.**

## Count the sources, not the readers

A hundred people who read one photograph are one witness. Three leading AI models that judged the same thing were measured at 1.4 independent opinions, and when nine agreed with one voice they were still wrong one time in eleven. So the question is never "how many of us have looked?" It is "from how many places has it been seen?"

- **Name the root of everything:** where it first came from. Two books that copy a third are one source. Two outlines drawn from one satellite picture are one source. A source whose root isn't known never counts as the second.
- **Ask what each source proves.** A photograph makes three claims: what it shows, where and when. The last two often come from a caption, and a caption is a source of its own.
- **First ask whether both show the same moment.** A drawing of 1936 and a photograph of 1938 can differ and both be right.

## Five states, and no others

| State | Means | May be used for |
|---|---|---|
| **found** | somebody has read, measured or made it | thinking, trying, asking |
| **checked** | its maker has tested it, and says how | work in progress, marked as such |
| **read alike** | somebody else has read the same source blind and found the same | a detail that only one photograph shows |
| **verified** | a second root says the same, read blind | anything that rests on it |
| **locked** | verified, sealed with a list of what isn't known, and the next layer may start | everything, until somebody proves it wrong |

"Done", "looks right" and "the test passed" aren't states.

## The ladder is the same everywhere

| | Research | Analysis | Building | Writing and film |
|---|---|---|---|---|
| 6 | | | picture, film, game, page | page, film, letter |
| 5 | story | advice | light | words, cuts |
| 4 | meaning | conclusion | furniture, planting | scene, storyline |
| 3 | connection between facts | comparison | rooms | the facts it needs |
| 2 | **fact** | **measurement** | **places, shells** | the reader: what do they know by now? |
| 1 | the passage itself, in its own words | the tool, tested on something whose answer is known | shore, wall, streets | what it's for |
| 0 | **source:** who, when, how did they know? | **the question** | **frame:** grid, scale | the owner's intention |

One goes up a step when the one below is verified. Running ahead to try something is allowed and useful, as long as it is called a trial and thrown away if the ground moves.

## What makes a check worth something

- **Blind, and blind in fact.** Whoever verifies gets the question and the raw material, never the answer, and hands in the numbers before opening ours. In one hospital 3,563 doses had to be checked independently. Thirty-six were. Nobody is told that a thing has already passed.
- **Not the maker,** and not somebody who would like it to be true.
- **Able to fail.** Before testing, say what result would prove it wrong. A test that can't go wrong tells us nothing.
- **Fine enough to tell.** The doubt of a reading is taken off what is allowed, never added to it. There are three answers, not two: yes, no, and *this reading can't say*.
- **Disagreement is the most valuable result there is.** It is settled by a new source, never by an average, a vote or rank. Where there is no new source both readings stay, with the one we build and what would decide it.
- **Agreement is tested too.** Whatever we all share, we don't notice. Before a layer is locked, a few points that everybody agreed on are held against something that none of us used. Once a week one locked thing, drawn by lot, is audited: does the row name its source, its reader and its margin, and does the source say that? One look, by somebody who had no part in it. It opens nothing unless [the rule for opening](layers.md#opening-it-again) does.

## Tools come first

A tool is a layer too, the one that nobody looks at. Every program that measures, converts or judges is tested on a case with a known answer before its first result counts, and again after each change.

**Then plant faults in it.** On 27 December our program for reading the air picture turned out to be 4 % wrong, and the program that was to check the town let through a house planted 0.9 m out of place. Now `canon.py` plants thirteen cases in itself at every start and refuses to run if one comes out wrong. Whoever writes a test plants the fault that it is for, and then weakens the test to see that somebody notices.

## How much checking?

As much as will rest on it. The corner of the market carries a whole town and gets three surveys. A cup on a table gets one look. Ask: *if this is wrong, what falls?* Checking a cup three times is as wrong as checking the corner once. A check that has never caught anything, real or planted, is dropped.

## One line of why

Whenever something is decided that something else rests on, the maker writes one line while doing it: what was read, what was rejected and why, who, when. Written afterwards it is a story.

## When it breaks

1. Say so at once, in `canon/open.md` or in `findings.md`, in one line. Nobody is blamed for a fault that was found. A fault that was seen and kept quiet is the only bad one.
2. The layer opens, and with it everything above that used it. Where the new measurement agrees with the old within what is allowed, what stands on it stays locked.
3. Mend it where it is wrong and never one floor higher.
4. **Ask which check should have caught it, and build that check.** Otherwise it comes back.

## In every delivery

The six lines stay, and *Seen by* has to say which state was reached and by which road: "verified by Codex from the 1940 photograph, blind", or honestly "found, nobody has checked it". Every fact, place and object also carries its [labels](layers.md#how-far-to-trust-each-thing).

**What the visitor gets from all this:** when the page says that the tower is so high and stood here, it is so.
