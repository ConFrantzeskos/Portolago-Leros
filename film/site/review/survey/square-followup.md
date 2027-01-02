# The tenth camera and the two readers

**The new photograph exposes the end of the hotel coping.** It also exposes a problem. The nine-camera solution, supplemented with only the town hall and cinema in this view, predicts the front span within 1.3 pixels. It makes the return **9.7 pixels too long**. I would check the depth of the tower and the adjacent lower roof before changing the frontage.

[The 31 new marks](codex-methods/piazza11.csv) · [Ten-camera trials](codex-methods/piazza-trials.md) · [First nine](square-joint.md) · [86 pairs of readings](codex-methods/two-readers.csv)

## One new view

Antigravity found [AIAL, Piazza Littoria, p. 11](https://www.gd15.it/wp-content/uploads/2023/06/80.of_.leros_.battle_opuscolo-ITA.3-1.pdf#page=11). I measured the 613 × 400 photograph in the PDF, object 181. It shows pedestrians in front of the cinema and daylight between the upper coping and the cinema. Cars and the palm distinguish it from [the other square print](../../archive/square.jpg). The lower return at about (395,185) does not have the same skyline as the upper band. I took the end of the latter at (385,179). The other reader took (383,182).

I had seen the first eight E63 rows for this view before making the table. I then read the hotel and cinema on the unmarked photograph before comparing their numbers. I corrected the second and third arcade jambs after inspecting the large residuals. The E63 readings do not enter the fit. The 23rd AIAL print was already `hotel23` in the first nine. [AIAL 19](https://www.aial.gr/wp-content/uploads/2023/03/mostra_razion.-19.jpg) shows the paired round lights and a canopy on the cinema side. The foliage hides the far building. I have no secure Mercato corner in it. It stays out of these figures.

## Predict the hotel before using it

Use 21 marks on the hall and three on the cinema in the new view. Omit all seven hotel marks from its fit. The other photographs and priors stay in. The earlier procedure for estimated weights still sees the initial approximate camera. With two free tower spans, the predicted tips are (287.4,182.5), (335.7,172.5), (394.3,175.6). I read (289,184), (336,175), (385,179). Horizontal spans in pixels follow. These are differences in x, measured on the same print.

| Trial | Front | Return | Far corner Δx | Far corner Δy |
| --- | ---: | ---: | ---: | ---: |
| Print | 47 | 49 | — | — |
| Two spans free, 8.24 × 8.20 m | 48.29 | 58.66 | +9.31 | −3.41 |
| Square tower fixed at 7.30 m | 42.91 | 53.50 | +2.44 | −1.50 |
| Square tower free, 8.21 m | 48.10 | 58.77 | +9.32 | −3.36 |
| Square tower fixed at 8.50 m | 49.72 | 60.39 | +11.37 | −4.01 |

The [width trial](codex-methods/piazza11.py) repeats the [earlier square-tower test](square-hotel.md) with the old width prior removed. Removing the older square view as well leaves a +9.29 px miss in x at the free width. Dropping both cinema canopy tips in this view instead gives +9.43 px. The 7.30 m option favours this one corner but costs 35.05 more in the wider survey with these seven marks withheld. It also shortens the front here by 4.09 px.

## All ten cameras

Restoring all seven observations gives a median 1.79 px and RMS 2.79 px in this view. The far corner still misses by 7.67 px. The tower measures 8.20 × 8.10 m with independent spans or 8.14 m constrained square. Do not adopt either yet.

- The 425 observations retain the earlier five disputed identifications outside the fit. Adding the new picture changes each of the six sheet origins by at most 0.04 m. Hall turn rises from 11.77° to 11.89°. The planted shift comes back at 0.90 m, or 0.899 m relative to the other five with photographs alone.
- The Mercato tower error with every aerial Mercato mark withheld changes from **5.13 to 5.67 px RMS**. Both predictions fall left and high. The original nine-camera view stays under **Square Survey** for direct comparison with the first review. The [additional trial](codex-methods/piazza-trials.md#withheld-ring-against-the-earlier-marks) records the new offsets without adjusting the print.
- The new camera is near the earlier one. This is a useful check of what the cinema conceals from there. It adds little leverage on the absolute positions of the town.

## Two readers on the same prints

I paired 86 nominally corresponding marks from [E63 at 4c6caa2](https://github.com/ConFrantzeskos/Portolago-Leros/blob/4c6caa2/film/site/review/survey/square-points-antigravity.csv) and the two Codex tables. No offset, scale or registration was removed. Deltas in the [cross-reference](codex-methods/two-readers.csv) are E63 minus Codex. The last column is their Euclidean distance. These are checks on interpretation. The two numbers for one point never count twice. Different views have different pixel scales.

| Print | Pairs | Median separation, px | Largest discrepancy | px |
| --- | ---: | ---: | --- | ---: |
| Square | 13 | 4.12 | Cinema west canopy | 9.22 |
| Casa | 6 | 7.46 | Portal upper left | 10.30 |
| Hotel | 11 | 3.61 | Tower foot | 16.49 |
| Aerial | 17 | 7.28 | Market tower NW | 14.04 |
| Car | 10 | 3.86 | Hotel far foot | 8.06 |
| Jetty | 10 | 2.12 | Fourth porthole | 5.10 |
| AIAL 23 | 7 | 3.16 | Market tower SE | 5.39 |
| AIAL p. 11 | 12 | 2.24 | Cinema west canopy | 4.47 |

The old square has a 4 px median upward shift in E63. In the 1940 print the median component differences are −4 and −2 px. The same label need not mean the same edge of a trim or the base of the same pier. I excluded the covered hotel tip, the two withdrawn Casa identifications, the two rejected Querini points on the jetty and unmatched points such as the differently named customs corners. The long and short edges of the Mercato give a [separate check on the disputed corner](market40.md#tower-detail).

Run `python3.12 -B film/site/review/survey/codex-methods/square-joint.py --piazza` for the ten-camera trials and `python3.12 -B film/site/review/survey/codex-methods/piazza11.py` for the width table. The default survey still reproduces the nine-camera result.
