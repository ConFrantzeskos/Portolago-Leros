# A day of measuring in Lakki

Everything we know about where the town stands hangs on one satellite picture. A surveyor with a satellite receiver and a level can put that right in the town itself. This is the list to take along: [the table](points-in-lakki.csv), with empty columns for the results, and the plan below. Nobody has been asked and nothing is booked; who goes, and when, is the owner's decision.

![Plan of Lakki with the points to be measured](points-in-lakki.png)

**Red, K: check points, 51 of them.** They were named before anything was measured, and they never enter a sum. They only say how far our map was off. The American standard of 2024 asks for 30 at least, spread over the ground.

**Black, S: for the sum, 48 of them.** With these the town is put in its place once more, and once only.

If the day is too short, do the red corners first, then the thresholds, then the rest.

| What | How |
|---|---|
| Corner of a house | where the two walls meet at the ground, on the plaster. If the corner is hidden or rebuilt, take the next sound one and say which |
| Sea wall, kerb | any spot on the old edge within a few strides of the mark. What counts is the line |
| Threshold | top of the stone in the doorway, and the pavement before it. On the plan the mark stands on the building, not on its door |
| The water | its height at the wall, with the hour, two or three times in the day |
| Every point | one photograph with the staff on the spot, and a yes or no: is this still the old fabric? |

**As good as:** 5 cm in place and 2 cm in height is more than enough. Places in EGSA 87 or UTM 35, heights in the State's own system, and a note of which. A State bench mark, if one can be found in the town, is worth an hour by itself, because nobody knows how high the architects' zero stood above the sea.

**Good manners:** all of it can be done from the street except in the hospital's grounds and on the naval side, where somebody has to be asked first. Nobody goes into a garden uninvited.

**Before anybody goes** ([Codex's review of the list](readings-03/field.md)):

* S03 is grey. The cinema's side portico stood there and is gone. Photograph the spot and measure nothing.
* K47 to K49 were added at the hospital, the far end of Regina and the far end of the naval quay, because the checks left those rims bare.
* K50 and K51 are cuts across two kerbs that our pictures couldn't settle: north of the customs house, and the Mercato's south-east turn.
* K01 to K34 and K47, K48 are corners and tell the miss both ways. The others tell only how far the line is off. The two kinds are never averaged.
* If a point has gone, write *gone*. A substitute gets a number of its own, a photograph, and is chosen before anybody sees a difference.
* The cinema's floor was raised by 25 cm in the restoration, so S42 is today's height and not that of 1938.
* At the Mercato take the old wall itself, not the lowest step and not the glass of a shop that was filled in later.
* Wall foot, threshold and street are three heights. Write all three.

The list is made by [points.py](../../../../pipeline/vision/points.py) from the town as it stands in `canon/`, and the coordinates are only good for finding the spot.
