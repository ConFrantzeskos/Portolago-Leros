# From the ground up: the layers, and how one is locked

**The owner's order of 27 December, and it comes before every other sheet.** On that day two faults were found that no rule had caught. The sea wall was fifteen points joined by straight lines, though every photograph shows one long curve. The hotel and the cinema stood metres away from their place. Everybody had looked at the cinema's lamps, chairs and steps, and nobody had asked whether the cinema was where it is. So the town is now built in layers. Each is measured, checked three times and locked before the next one is touched.

## The layers

| | Layer | What belongs to it | Measured against, two at least that don't share a root | May be out by |
|---|---|---|---|---|
| 0 | **Frame** | the grid, north, scale, sea level, and how well each air picture, chart and plan sits on the grid | surveys, two air pictures of today from different satellites, footprints | 0.5 m in the centre and 2 m on the island, within our own frame. Its place on the globe is stated apart |
| 1 | **Land** | natural shore, heights, hills, depth of water | chart, photographs from the water, levels written on the architects' sheets | shore 2 m, heights 0.3 m in town, and those never from a satellite model |
| 2 | **Water's edge** | sea wall, quays, steps, jetties, rock | what still stands gives the place, the air photograph of 1940 the shape and the order, photographs along the quay the detail. 1943 shows what existed and measures nothing | 0.5 m |
| 3 | **Streets** | kerbs, carriageways, footpaths, squares, their levels | the same, dimensioned street drawings, street photographs | 0.5 m |
| 4 | **Places** | where every building stands, its turn, the level of its ground floor | what still stands, read at the foot of the wall and not at the roof, the architects' plan, air photographs of the time | 0.5 m, 0.5°, 0.15 m in height |
| 5 | **Shells** | outline, heights, openings, roofs | dimensioned drawings compared with the building as built, photographs of the time solved for the camera, surveys | 0.1 m on the plan, 0.2 m in height |
| 6 | **Rooms** | walls, stairs, floors, ceilings, doors | drawings, what survives | 0.1 m |
| 7 | **Fittings and furniture** | joinery, lamps as objects, furniture, signs, flags. **For each door, window and shutter its hinge, its swing and its stop:** which side it hangs on, whether it opens in, out, slides, folds or rolls, and how far | the sheets for rooms and buildings | |
| 8 | **Street life** | lamps, rails, trees, gardens, cars, boats | photographs, the sheets for streets and nature | |
| 9 | **Surfaces** | materials and colours | the sheet for materials | |
| 10 | **Light** | sun and sky, and the design of the lighting | the sheets for light and lighting | |
| 11 | **Life** | everything that moves: water, trees and plants in the wind, flags, awnings, doors and shutters as they open, clocks, shadows through a day, bicycles, cars, boats, aircraft. People stand here too, last of all | films and photographs of the time for how a thing moves, the sheets for speed and weight | see below |
| 12 | **Pictures** | cameras, stills, films, the page | everything above | |

**People.** The layer is there and stays empty. The owner's word is no people in the pictures, because they looked false. It opens only when the owner says so, by a test shown to the owner first.

**What has gone cannot be placed as well as what still stands.** A lost building is locked at the accuracy that has been reached, and says so (`allowed = 2.0`). Nothing that needs better may rest on it.

**A misfit of more than three times what is allowed is a mistake.** It is explained in one line and never averaged away.

**One fine source places a thing, a second and coarser one confirms it.** The second must be able to show a mistake of 1.5 m, or it confirms nothing.

**A house has a direction as well as a place.** The hospital's middle was right to 0.2 m, and it stood 4 degrees askew with its ends 2.7 m out. Read the walls themselves, with nothing of ours laid over them: our own outline fits best at the angle at which it was once traced, right or wrong. `canon.py` holds the turn against the walls.

**A right angle is a guess too.** Nobody measures a corner that looks square. Every building's turn is measured on its own, and so is every wing. The cinema stands at 96 degrees to the hotel, and we had drawn 90.

**A source that goes back to our own model is no source.** The quay stood at 1.60 m in our code, went from there into a research note and came back as evidence.

## How a layer is locked

1. **It becomes data.** The numbers of a layer stand in one place, in `pipeline/vision/canon/`, each with its sources. The model reads them from there. No second copy of a position anywhere in the code.
2. **The machine tests it.** `python pipeline/vision/canon.py` compares it with the surveys, looks for curves made of straight pieces, for buildings standing in a street, in the water or in one another, for a shift that all of them share, and for a layer that contradicts the one below. It answers yes, no or *this reading can't say*, and it tries itself on planted faults before it answers at all.
3. **A second surveyor measures it again, blind,** from the sources and without opening our numbers. For layers 0 to 4 that is Codex, with a surveyor on the builder's side doing the same. For shells it is whichever of Codex and Antigravity didn't build it.
4. **A third reader takes the documents:** plans, contracts, dimensions written on drawings, photographs with dates. That is Antigravity.
5. **Differences larger than the table allows are settled by solving every source together** (see below), with one more source if there is one. Never by the average of two, never by a vote, never by whoever built it.
6. **Count the roots.** Two surveyors on one picture are one witness. Often the written measurement that the third reader brings is the true second.
7. **One outside test.** A few points that everybody agreed on are held against something that none of them used. **For every building, and for the town as a whole, that test is a photograph of the time:** see the next heading.
8. **It is locked.** The file is sealed with its three readers, its two roots, the outside test and a list of what isn't known, even if that list is empty. The machine refuses a seal while anything is wrong or undecided, and the build refuses a file that no longer matches its seal. A seal proves that a file hasn't changed, and nothing else.

## The acceptance sheet: every item, no exceptions

**The owner's order of 2 January 2027: each layer perfectly researched, agreed, accurate, then locked by the best practice there is. It binds the builder, Codex, Antigravity and every helper alike.**

A lock used to be given to a layer as a whole, and a layer as a whole can look better than it is. Now every single thing in it has a row in [canon/acceptance.csv](../canon/acceptance.csv), written by [accept.py](../accept.py) and never by hand. A layer is locked when every row says yes four times:

| | Asks | Yes means |
|---|---|---|
| **Researched** | Has it been seen from two places? | two sources or more that don't share a root, both named |
| **Agreed** | Did somebody else find the same? | a second reader, not its maker, measured it from the source without seeing our number, and their name stands beside it. The builder's own surveyors count as the builder |
| **Exact** | Is it as near as the table asks? | its whole margin at 19 chances in 20, miss and doubt together and in any direction, lies inside the table. Both builder and Codex chose that level on 2 January, before looking at who would pass. It is never written smaller than [what the second reading bears out](../../../film/site/review/survey/readings-03/README.md#how-far-a-second-reading-confirms) |
| **Clean** | Is anything wrong with it? | the machine finds nothing, and no open job touches it |

**100 % means every row, not no margin.** No survey on earth has no margin, and whoever claims one hasn't measured it. Where no source that survives can come inside the table, the item is locked at what has been reached, and called **conceded**: with its margin, its reason, and the second reader's word that nothing better is to be had. Concessions are counted apart and shown to the owner before the lock. The second reader signs for a figure, and a margin that grows past it takes the concession with it. Something under the limit is conceded too, and never passed, when one picture carries both the line and its check. What one source alone ever showed is called *one source*: a grade lower, and only if a second reader has looked for another and found none. None is ever called exact.

**The steps, in this order, each once:** the builder fills the sheet · whoever isn't the maker reads what nobody else has read, blind, once · the two are compared · what differs by more than the margin is solved with every source together · what can't be solved is conceded · the machine runs · the owner sees the sheet · the seal.

**Above the ground the same four questions are asked, of these things:**

| Layer | One row for each | Exact means | Second reader |
|---|---|---|---|
| 5 Shells | wall, opening, roof of every building | 0.1 m on plan, 0.2 m in height, and the overlay falls on two photographs | whoever didn't build it |
| 6 Rooms | room, stair, door | 0.1 m, and every door leads to where the drawing says | the same |
| 7 Fittings and furniture | kind of thing, and each that stands alone; every door and shutter | the right form, size and number, by a sheet or a photograph; else its grade says D. Hinge and swing by the arc on the plan, the hinges in a photograph or the door that survives | the same |
| 8 Street life | lamp, tree, rail, garden, car, boat | stands where a photograph shows it, or is labelled inferred | the same |
| 9 Surfaces | material | beside a real photograph at full size, in two lights | the same |
| 10 Light | scene | sun by date and hour, lamps by kind and number, a written design | the same |
| 11 Life | thing that moves | speed, weight and path by a film or by physics; no wheel, flag or wave stands still that should turn. **One wind for the whole scene:** its direction and strength are written down, and trees, flags, awnings, smoke and water all obey it. Each kind of tree moves as that tree does: a palm bends its fronds from a stiff trunk, a eucalyptus hangs and shivers, a cypress sways whole, a tamarisk ripples. A door turns on the hinge that layer 7 gave it, clears the floor and the furniture, and stops where it stops | the same |
| 12 Pictures | picture, film, page | nothing in it from an open layer; somebody who didn't make it has looked at it at full size beside a real photograph | a second person, then the owner |

**The lock itself.** The sealed files get a number that people can read (ground 1.0), a fingerprint of every file, the acceptance sheet of that day, the list of concessions, and a mark in the history of the repository. A sealed number is never written over. What comes later is 1.1, with a line that says what changed, why, by which new source and who agreed. The machine keeps to this: `canon.py edition 1.0` copies every file of the ground, its acceptance sheet and its limits into `canon/editions/`, refuses a number that exists, refuses a later one without its reason and its source, and fails the repository's own check when the ground moves on without a new number.

*Where this comes from:* accuracy by points that had no part in the fit and blunders at three times the limit, as surveyors do (ASPRS 2024); the doubt taken off the limit and never added (JCGM 106); work in progress, shared and published kept apart, as in building (ISO 19650); the reasoning published and open to be refuted (London Charter, Seville Principles). Read in [how-others-verify.md](../../../film/site/review/evidence/how-others-verify.md) and, item by item against our own work, in [practice.md](practice.md). ISO 19650 we know from the published British guidance to its second part, and not from the standard itself.

## The photograph as surveyor

**The owner's order of 27 December. No building is locked until our model has been laid over at least one real photograph of it, seen from the place where the photographer stood.**

1. **Find the photographer first.** Place, height, direction and lens are worked out from things that aren't on trial: other buildings, the wall, the hills. A camera fitted on a building's own corners proves the building's shape. It can't prove where it stands or how big it is.
2. **Hold points back.** At least a third of the points, and never fewer than four, are kept out of the fit and named before it is run. Only they count as the test.
3. **Lay the bare model over the picture** at the photograph's own size: grey, no materials, edges as thin lines. Whoever judges it isn't the one who fitted it. There are two judges, neither knows the other's verdict, and one hold holds the building.
4. **Write down the misses** in pixels, and in metres at that distance. The limits are those of the table above. A miss of three times the limit is a mistake in the model, in the camera or in the date of the picture, and it is explained in one line.
5. **Then mend the model and draw it again, until the lines fall on the building.** A miss that is written down and left isn't a check. The one who drew the overlay looks at it whole and at full size, and doesn't call it close while anybody can see a gap.
6. **Ask what year it is.** A picture of 1944 shows the damage, one of 1933 a town half built. The sheet of the building says what had changed.
7. **Two pictures from two places** wherever they exist: one camera can hide a mistake along its own line of sight.
8. **No usable photograph?** Then say so on the building's sheet. The building is locked from drawings and from what still stands, one grade lower. Photographs of today serve for whatever hasn't been altered.
9. **Private photographs may be used as a check and never enter this repository.** Only the result is written down, as "a private photograph of today".
10. **Read what the file itself records.** A picture from a drone usually still carries the aircraft's place, height, tilt and lens. That is a witness which has seen none of our buildings.
11. **A camera hangs only on what is settled.** The camera of 1940 had the shops among its holds. They stood a metre out, and the cinema beside them seemed wrong by the same metre. When two sharp pictures disagree with an older camera, ask first what that camera hangs on.

Which picture tests which building is listed in [canon/photographs.md](../canon/photographs.md). The cameras we have already found are used again, not found again.

**A layer opens only when the one below is locked.** Work already done above an open layer is kept where it is and waits. Rooms and furniture are drawn in their building's own measurements, so they move with it.

**No finished picture, clip or page picture is drawn while anything under it is open.** A quick picture made to test a layer is welcome, and is named a test.

**The grey town is shown before it is dressed.** When layer 5 is done, people who don't know the town walk through it, and an architectural historian and a surveyor are asked to look at it, before layers 7 to 12 are finished.

## Before a wall is drawn

These six questions are here because each was skipped once, and the building had to be made again. The answers stand on the building's card in [canon/shells.toml](../canon/shells.toml), and `canon.py` holds every shell that has none.

1. **Has somebody already measured it?** Look for a survey first, in the restorers' papers, the State's gazette and the theses. The restorers' survey of the cinema lay in our archive while its back wall, with four rows of windows, was being invented.
2. **What does every photograph say, all at once?** One picture can't tell a wall further back from a wall that is lower. The hotel's tower was drawn 8.5 m square from a sheet. Four photographs together say 7.9. *Every* means every: lay out all the pictures of the place that the archive's indexes name on one sheet, and look at them before the first line is drawn. A print of the 1930s that lay in ours unused moved a shop front that eight others had let pass. And draw the bare model from the photographer's spot, beside the print. What an outline over the print hides, the two side by side show at once.
3. **Is the mark in the picture the same thing as the edge in the model?** Outer or inner edge of a frame, top or underside of a coping, wall or the footpath beside it. The hotel's copings stood a whole coping too high, and the cinema 1.4 m too far east, for want of that question.
4. **Is it as it was?** A wall of today may have been rebuilt, and a photograph of the war shows the damage. Only what is the same in the old print and the new one is measured on the new one.
5. **Which parts does no source show?** They are listed as inferred. What is listed can be looked for.

6. **Is every opening what we call it?** Lay two photographs of the same wall side by side and ask of each opening whether it is a door or a window. The cafe's door and window on Via Querini had changed places, and each photograph alone let it pass.

**Then in this order, and once each** (the owner's question of 28 December: why do edges keep being missed?). We had measured, built and mended one wall after another, and each mend moved the ground under the next.

1. **The ground first.** Pavement levels at every door, from written levels, from the foot of walls, and from the photographer's own eye, which stood about 1.6 m above his street. A deep block has a different ground on each side.
2. **All walls at once.** Every wall is unrolled flat from every picture that shows it, old and new, and its openings are read there, along and up.
3. **The proposal is drawn on the prints** before anything is built: thin lines, in every picture, at full size. That is where mistakes are cheap.
4. **Build once. Check once,** in all the pictures and from every side, print and model side by side.

What Via Querini taught while we learnt this:

- **A roof edge on one air picture is only a ray.** Lower and further away look the same as higher and nearer. Find the foot as well, or a second picture.
- **A dark plinth hides the foot of a white wall from the air.** The T.E.M.I. house stood 0.75 m too low because the top of its plinth had been taken for the ground.
- **Two rays from two pictures that cross settle a gate** which neither picture settles alone.
- **Try the true shape first:** a circle, half an ellipse, a straight line. The bend to the sea is one arc of 20.6 m, and the balcony over the T.E.M.I. door half an ellipse. Free curves had missed both.
- **When a house moves, solve the cameras again** that hung on it, and draw the judges' sheets again.
- **Ask which way a photograph looks, and along which street,** before it is filed. One that looks east had been filed as looking west.
- **Look at the whole page a helper names,** and at every copy of a print: one copy shows a corner that another cuts off.
- **Read the ground at the foot of a known wall before you judge a kerb.** The kerb round the cinema looked 3 m out of place on four photographs. The kerb was right there to 0.2 m; the ground under it was up to 0.4 m too low.
- **Read a wall only from pictures that face it.** Two sharp photographs look along the side of the hotel's tower and put its windows 0.4 m from where three others have them. The three that face the wall agree to 0.1 m.
- **Enlarge the foot of every wall, print and model side by side.** The hotel's arcade floated up to 0.4 m above its pavement through two verdicts, because a clean line drawing hides what isn't there.
- **Look at the edges of a print too.** The foot of the cinema's lost arcade stands in the outermost centimetre of a photograph that we had long used for the drum.
- **An edge that had no part in the solution is the best test.** The kerb of the north street was traced from the air, and two photographs from the street put it on the same line within 10 cm.
- **One name means one thing.** `SOUTH` stood for two measures in the Mercato's code, and parts of its upper floor sat more than a metre out without a sign. `twice.py` looks for that, and a stranger reads the code.

The bare model is laid over every photograph, mended until its edges fall on the building, and handed to somebody who didn't make it. It is also looked at in plain grey light from every side, and `skins.py` is run on it: a black patch is a fault in the model, not a shadow.

## All sources in one solution

The owner's question on 27 December was: there are hundreds of photographs, plans and surveys, so why do you use one? We had set one picture against another, and whatever disagreed stayed open for hours. This is how it is done now, and it is how surveyors do it.

1. **Every reading goes in together:** each photograph from the ground, each air picture, each satellite picture, each plan, each written dimension. `adjust.py` does it for the town.
2. **What we don't know about a source is an unknown of the solution:** where its camera stood, how far the picture is shifted, how much it leans. A leaning picture says little about a roof and a good deal about the foot of a wall.
3. **Leave each source out in turn.** A place that jumps when one source goes was resting on that one.
4. **Plant a mistake of 0.9 m and find it again,** once with everything and once with the photographs alone. A strong source can swallow a mistake without a sign, so both are always run.
5. **One place comes out, with its margin,** and it is built. Where the evidence is thin the margin is wide and the best answer still stands. Nothing stays open merely because two sources differ.
6. **A plan shows what was meant.** It can confirm a place and warn of a blunder, and no more: the cinema was built 5 m from where it was drawn.
7. **A house in the right place with one wrong wall is a matter for the shells,** not for the places. `canon.py` tells the two apart.

## One base for everything we ever make

**The owner's order of 27 December: whatever the execution, a film, a flight, a still, a game, the page, a map, a later change, it stands on these layers.**

```
 what people see     stills · films · flights · the free walk · the page · maps and drawings · a printed model
 ─────────────────────────────────────────────────────────────────────────────────────────────────────────────
 light, life, camera  layers 10 to 12, chosen anew for each
 time and change     1933 · 1938 · 1943 · after 1949 · today · the future: thin sheets laid over the base
 the base            layers 0 to 9 as they stood in 1938, locked
```

1. **Nobody keeps a town of their own.** Blender, Unreal, the page and any game read the base through one export. A film may leave something out of its picture. It may not move it.
2. **Every change of the town is a sheet laid over the base,** with a name, a year and a list of what it adds, hides or replaces. The bomb damage of 1943 is one, the ward beds after 1957 another, the restaurant in the Mercato a third. Take the sheet away and 1938 is there again, untouched.
3. **Every output carries the number of the base it was made from.** `canon.py version` gives it. A picture, clip or build with an older number is out of date, and the page refuses it.
4. **The same control points are tested in every medium.** After an export twenty points of the town are measured in the new program and compared with the canon. A centimetre is allowed. The list of objects has to match both ways, because a thing that was renamed comes back or vanishes without any warning. Names never change after a lock.

## How far to trust each thing

Every element carries its labels with it into every version, as a property of the object that Blender, Unreal and the page can all read.

**What it rests on.** The letter names the kind of source. It doesn't say how good it is.

| Grade | Name | Means |
|---|---|---|
| A | photographed | a photograph of its own time shows it |
| B | measured | measured on what still stands: `unaltered`, `altered` or `not checked` since 1938 |
| C | drawn or written | the architects' sheet or a document of the time says so. It tells what was meant, until a part of it has been compared with what was built |
| D1 | the same hand | taken from other work of the same architects |
| D2 | the same place | taken from the same place and years, by other hands |
| D3 | the practice | taken from manuals and catalogues of the time |
| D4 | judgement | ours, for details only |
| E | imagined | ours, for the future |
| ? | not known | said plainly, so that nobody hides a gap in D |

**How sure we are:** `firm`, `fair`, `weak` or `can't tell`, with one reason. A blurred photograph from two kilometres is A and weak. A sharp sheet with a written measurement is C and firm. Two readers say it without seeing each other's answer, and the lower one stands.

**About which part.** Four questions, because they come from different sources: *was it there? where? what shape and size? what surface and colour?* A shell answers all four. A chair needs one line.

**What it was.** Design: `built`, `never built` or `proposed`. Its life: when it went up, was altered, was lost.

- **The weakest answer decides what may rest on a thing,** and the strongest never speaks for the rest.
- **A thing never borrows the grade of the thing it stands on.** A chair of grade D2 in a room of grade B is D2.
- Nothing below C, and nothing weak, may be used to place something else. A palm in a painting doesn't move a kerb.
- **Grade E stays out of 1938** and lives on the sheet of the future alone.
- Before the war at most a detail is D, never the thing that the picture is about. If the subject itself is D, the picture isn't made until something better has been found.
- The town coloured by grade is a tool that we use now, for each question by itself. There is never one mark for the whole town: such a number doubles or halves with the weight that somebody gives to ornament.
- Captions stay clean. What is known, and how, belongs one touch away, in a view that is proposed for the page and the walk and waits for the owner.

## Opening it again

**Changed on 2 January 2027, on the owner's word that we keep surveying the same ground over and over.** Until then any find at all opened a whole layer, and so none ever closed.

1. **The margin is part of the lock.** A thing is locked as *here, and out by no more than this*. A new reading inside the margin changes nothing and isn't worked on.
2. **Only a contradiction opens it:** a source that none of the readers had, which misses by more than the margin, read by two. Then that one thing opens, and what touches it. The layer stays shut.
3. **Something more isn't something wrong.** Another old house, another wall: it goes on the list for the next edition.
4. **Not known is an answer.** When two readers have looked through every source in the house and can't say, it is written down as not known, with its margin, and closed. It opens again only for a new source, never for another look at an old one.
5. **Each layer has one closing list,** [closing.md](../canon/closing.md). Nothing may be added to it except by rule 2.

Whoever finds such a contradiction writes it into `canon/open.md`, with the picture that shows it. Mending round a fault from the layer above is not allowed: a road narrowed to make a cinema fit is how the fault stayed hidden.

## What the two faults have taught

- **A round number is a guess.** The cinema stood at 2748, −3896, a point set down in the first week to get started, and everything after it was measured from there.
- **What is curved is stored as a curve.** Points are for measuring. Where the turn between two neighbouring pieces can be seen, it isn't finished.
- **Agreement inside our own model proves nothing.** The street was laid to the right place, the building to the wrong one, and the test between the two was never made.
- **Two readers who start from the same number are one reader.** That is why the second measures blind.
