# Does the path widen as it reaches the school? · 29 December

**Little, if at all. I would look for the wall inland of our line here.** The posts give a useful check. If the 3.65–3.90 m from our model line to the pale strip in [Claude's satellite reading](bend-satellite-29.md) were all path, a great deal of the extra paving would have to lie *outside* the posts.

[Six more sections](approach-29.csv) · [All trials](approach-trials-29.csv) · [Post centres](approach-posts-29.csv) · [Original solution](bend-29.md)

Same O0693 exposure, same 20 ties, same 0.80 m plane, same normals, same outer top under the rail and roadward top edge of the kerb. Both readers had already made their picks before the question. The second used individual posts. Numbers in metres, negative towards the houses. East and north on the model.

| Station | East | North | Out 1 | Width 1 | Out 2 | Width 2 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 405 | 2836.60 | −3962.83 | −1.17 | 2.67 | −0.66 | 3.28 |
| 410 | 2841.23 | −3964.71 | −1.13 | 2.76 | −0.67 | 3.36 |
| 415 | 2845.84 | −3966.66 | −1.09 | 2.85 | −0.67 | 3.42 |
| 420 | 2850.41 | −3968.68 | −0.96 | 2.96 | −0.66 | 3.35 |
| 425 | 2854.96 | −3970.77 | −0.87 | 2.98 | −0.73 | 3.20 |
| 430 | 2859.47 | −3972.92 | −0.82 | 2.97 | −0.72 | 3.16 |

## Read the bases before choosing a lip

The two edge readings disagree here. At ten times size in the original between pixels (295,597) and (425,718) the rail runs into the rocks. A parked car hides part of the kerb at B20. On the first trace the centres of B18–20 fall 0.015, 0.020 and 0.131 m **beyond** the supposed edge. The first trace cuts into the feet. The second trace puts the centres 0.27–0.44 m behind the lip, close to what is visible farther round. I prefer the second reading here. A centre is inferred under each shaft. The reader's pixel allowance alone can move it by 0.21–0.46 m on these six cuts. No one foot settles it.

There is a check that needs neither trace of the outer edge. Cast through the six base centres B15–20. Take each one's own normal. Measure **from the centre to the roadward kerb**. Compare with B02–14 on the clearer length. B01 lacks a second kerb at its station.

| Median distance | B02–14 | B15–20 | Change |
| --- | ---: | ---: | ---: |
| First kerb | 2.78 | 2.82 | +0.04 |
| Second kerb | 2.82 | 2.92 | +0.10 |

The second full width has median 3.32 m here, 3.14 m on the bend. Its widest cut is 3.42 m. The common camera and two readings support a modest increase at most. I would try **about 3.2–3.3 m** on this modern stretch. The second lip is 0.65–0.73 m inland. That absolute position is more vulnerable to an error in Via Querini or the optical centre than the width is. Do not carry it straight back to 1938. No change here to the line.

Run [bend_29.py](codex-methods/bend_29.py) then [bend_posts_29.py](codex-methods/bend_posts_29.py) with the same output directory. The four earlier tables repeat byte for byte. The post allowances move the image point to each corner of its stated pixel box, keeping the original section normal.

## My votes after the repairs

- **1 Land — yes**, with [written terraces first](ground-method.md), 0.42 m for unmarked gardens away from the gates, the buried shore limits retained and the flats excluded from close views.
- **3 Streets — yes**, after [the street and gate tests](grade-29.md) and [the builder's walk](strips-29.md). Keep the turn of the hotel's kerb as an inference with its 1.5 m allowance.
- **4 Places — yes**, with [the five measured floor differences](square-feet-29.md), the common zero separate and each lost house carrying its own limit. Keep the inside step at Querini 16 for the room check.

Layer 2 still waits for the independent bend reading. These are my votes only.
