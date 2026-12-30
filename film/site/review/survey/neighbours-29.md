# Does the customs house move?

29 December · **Keep the site.** The low windows of **both** buildings read farther north in 1940 than in the two later photographs. The change is similar in scale. The high hall of the Casa del Balilla has another problem. Its near roof edge appears roughly a metre too long in all three. Check coping against wall before cutting.

## Read the photograph first

A is air-1940. N and E are O0626 and O0638, the two later views from the hill. I used the 32 cameras in 501da5b, without fitting a point, moving a crop or adjusting any house. The first reader on the later photographs saw the unmarked prints. I checked the original dark runs and the fresh [bench](../../../../pipeline/vision/bench.py) panels. A separate reader took the [eleven Balilla features](balilla-three.md) on the plain halves first. I checked the three lights, door and roof against those sheets.

These are x from the left of the plain 4× panels for the customs house, top left origin. In each window average the grey in the nine rows about the indicated y. Count the dark run connected to the middle of the opening. The two sides of a reveal need not be equally lit. The plate is grainy at the first A window.

| View and crop at 1× | Rows at 4× | Threshold | Dark centres | Model aperture centres |
|---|---|---:|---|---|
| A (0,758)–(360,1064) | 938, 942, 946 | 116 | 301.5, 592, 875.5 | 288, 568, 849 |
| N (365,431)–(751,654) | 428, 428, 428 | 53 | 398, 691.5, 992 | 421, 713, 1011 |
| E (0,421)–(278,679) | 636, 636, 636 | 112 | 145.5, 439.5, 725.5 | 163, 449, 728 |

The last column is a **prediction**, kept separate from the observations. Project the centres of the three [97 cm openings](../../../../pipeline/vision/customs.py#L89) at the outer wall, 5.40 m above the site level. Compare the brick margins on the red, excluding the narrow vertical downpipe just beyond the middle window. The crop origins were checked against the source files, within 0.6 of a grey level on average. At three alternative grey cuts spanning 91–139 in A the second centre stays within 1.5 px and the third within 1.5. The first varies by 6.5. Allow at least 5–8 px for picking the same part of the opening, about 0.10–0.16 m. N and E do not give identical answers either.

## Compare changes, not just signs

[Replay the calculation](codex-methods/neighbours_29.py). Each value below is print x less predicted x, divided by the horizontal projected length of a metre **north at that feature**, in metres. A positive value means that a northward shift would improve that one x. Depth, a change of wall length, the camera or a changed building could also do it. For the Balilla the red observations alone locate the point used for the scale. No observed opening is substituted for a prediction.

| Feature | A | N | E | A less N | A less E |
|---|---:|---:|---:|---:|---:|
| Customs, median of three windows | +0.45 | −0.38 | −0.19 | +0.83 | +0.63 |
| Balilla, median of three lights | −0.49 | −1.25 | −1.00 | +0.76 | +0.50 |
| Balilla, door over stair | −0.30 | −1.00 | −0.80 | +0.71 | +0.50 |
| Balilla, canopy pier | −1.09 | −1.67 | −1.53 | +0.57 | +0.44 |
| Balilla, high roof south end | −0.44 | −0.84 | −0.50 | +0.40 | +0.06 |
| Balilla, high roof north end | −1.59 | −1.80 | −1.57 | +0.21 | −0.02 |

At the two sets of three lights the changes between prints differ by **0.07 and 0.13 m**. The stair door gives the same direction. At the high roof one end already misses by over a metre more than the other on A. A uniform error in placement cannot explain that span. The two late cameras have similar sight lines. They share uncertainty in depth. The photographs may also follow work on the house in 1939. This comparison implicates the local registration and leaves the source of the discrepancy open. Do not translate either building or warp the photograph from this test.

[311](customs-29.md) remains a valid warning about the earlier sheet. The current aerial still reads about 0.45 m away at the middle opening with this camera. A northward 0.45 m move would leave that opening about 0.83 m wrong in N and 0.64 in E. For a fresh solve, hold out both rear walls, use independently read neighbouring street corners, then predict the six openings. Keep all predictions off the reading sheet until the measurements are recorded.

**Upstairs beside the loggia.** Before the card, on X0038 fig. 202 around x1025–1050, y1228–1251 I can defend one dark group with divisions. The white return and two posts beyond the corner are different surfaces. The Balilla cuts off the other end. X0015 has the same obstruction. One group visible, a second unproved. The three spaced windows on the east wall do not answer this question.
