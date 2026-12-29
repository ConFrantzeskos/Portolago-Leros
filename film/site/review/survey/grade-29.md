# The street between the villas · 29 December

**Read [the questions](../evidence/streets-29-questions.md) first.** The old model put the south walk 1.336 m below the north one at E2706 and E2704. The two written heights put it 10 mm above. The new model gives **8.28 mm above**. These are staggered points. They do not give a crossfall at one station.

The plan stays put. On the existing field grid, the road, kerb and walk take the paved heights through forty passes. The slopes still ease into the ground. The quay and building feet still take precedence. At the three groups of housing use the house, from [places](../../../../pipeline/vision/canon/places.toml), for that last operation. The whole outline, including a garden wall, still blocks the road. Applying the change only to villas left a 186 mm error at E2912 beside the flats. Two final smoothing passes and the actual crossfall still count.

## All 22 marks

[Before](street-marks-29.csv) · [After](street-after-29.csv) · [Method](codex-methods/marks_29.py). Read from the stored mesh of the 2,218-object town with both street changes and before altering A1 and B. Metres on the common local zero.

| E | N | Sheet | Old walk | New walk | New less sheet, mm |
|---|---|---|---|---|---|
|2704|−3759|3.29|4.05852|3.28403|−6.0|
|2671|−3762|3.29|4.08922|3.28714|−2.9|
|2706|−3768|3.30|2.72278|3.29231|−7.7|
|2912|−3687|4.49|4.71440|4.48486|−5.1|

Only these four struck the walk itself. Two hit kerbs. The other sixteen give carriageway or earth. The final four numeric columns of the CSV include a separate search for nearby paving, with its own coordinates. Never promote the nearest reading. Two searches failed. At E2905 N−3727 even the nearby walk lies 43 mm below the mark.

## Stepping inside

[261 controls](fronts-29.csv) include 225 for the five fronts. [19 separate pairs](pairs-29.csv) put one ray indoors or on a landing and the other on the public side. The first range below is the actual walk minus the street reading at the corresponding control. The next is inside minus outside at a **different** set of paired rays. The separation is in the table of coordinates, from 0.5 m to over 4 m. A slope and a step can both contribute. A negative pair alone cannot show interpenetration.

| Front | Walk hits | Control error, mm | Rise in pairs with a walk, mm | Evidence and limits |
|---|---|---|---|---|
| Hotel | 17/18 | −12.7 to +20.0 | −4, −1, +12 | Finished hotel print, pier feet 1.04–1.11 on the sea side and 1.00 by the tower. Near level at the arcade. |
| Cinema | 27/27 | −32.2 to +18.2 | +19, +8, +5 | Five ground photographs in places. Side portico climbs 164 mm over 25.32 m. |
| Town hall | 8/21 | −15.6 to +27.9 | +178 | Ten-picture solution. The quay photograph alone gives 1.30 ±0.40. Floor 1.404, nominal rise about 164 mm. Two other outside rays strike road. |
| Customs | 4/7 | −12.8 to +15.4 | +163, +158 | Three recent prints and 1940. Street towards the sea agrees within 0.10 m. About one 150 mm step. Third ray misses paving. |
| Via Querini | 121/152 | −24.5 to +38.6 | +70 to +71 at six shops, +111 at the door | Two period street prints and the rise northwards of 1.25 m per 100 m. Shop and door in the model call for about 66 and 106 mm respectively. |

Thirteen Town Hall control rays on road give −10 to +19 mm against nominal street less 130 mm. Five at Querini give +51 to +79 mm on the same assumption. Keep these apart from a walk test. The three earlier Querini paths are closed and give lips of 15.8–30.6 mm over 2,611 stations. Whether each strip belongs there remains open.

The common zero cancels in a pair. The prints already helped to set these heights. This checks the construction against that reading. It cannot supply a second historical witness or the missing error on a particular step.

## On foot

[133 stations](walk-29.csv) at 0.25 m east intervals, E2674 to 2707 on the north side. Every ray struck pavement, 3.260–3.317 m, with at least 53 mm clearance over the soil. Eye 1.60 m above the walk. Five unaltered workbench views, as specified in the questions. The fence fills the left of the first view. At 8 and 16 m the gap to the fence opens. At 24 m the dark rectangle lies in the gutter. At 33 m the near fence has ended and the church is visible across the crossing. This tests five frames and a continuous series of ground samples. Body clearance beside the posts still needs checking.

[Seven gate sections](gates-29.csv), 0.10 m stations from 2 m outside to 9 m inside. Compare the walk 0.30 m outside with the path 0.30 m inside. At A1 no public paving struck within 2 m. At B the two rises are +80 and +444 mm, yet both paths climb to the same first tread at 4.25 m. At A the first approach hits paving only 0.40 m out. The other rises 321 mm. At B1 the north path is 253 mm below its walk, the south 302 mm above. Check actual treads separately where the centre ray misses a turn. The plots and gates cannot pass as a group.

Rebuild with town.py bare and both street changes. Run [section_29.py](section_29.py) with --verify, [marks](codex-methods/marks_29.py), [doors](codex-methods/doors_29.py) and [gates](codex-methods/gates_29.py). The first 261 rows of the section output contain the controls. All checks here are the maker's. I support the street heights where the rays actually strike a walk. I hold the gardens, the three quay reaches and the full set of places for the reasons above and in [the previous vote](bare-29.md).
