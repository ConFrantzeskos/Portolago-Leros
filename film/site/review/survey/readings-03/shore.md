# Shore of Porto Lago · 7e · Codex · 2 January 2027

[The 41 readings](shore.csv) include the original three samples on each named stretch and two additional points. [Native pixels and error terms](shore-pixels.csv) are in the same order. **The marks locate the visible shore approximately. None can test a 2 m position.** The samples do not establish the ends of the stretches, the tide level, which edges were built, or continuity back to April 1938.

## What was read

On the complete 1500 × 1229 px O0633 sheet, G 6106/D1, dated August 1943, I followed the break between pale ground and dark water. Pixels start at the top left centre and increase right and down. For each sample I chose a row or column and examined the native brightness profile across the edge. I kept the mainland side where paired lines enclose a strip of dark water. I avoided lettering, arrows, projecting stems and the open water beyond them. A pale fringe could include shallows or a reflection. The 2–5 px allowances are judgements about the visible break. The numbers below are working radial doubts in metres, including registration.

| Marks | Geographic coverage and limits | Doubt |
|---|---|---:|
| S01–03 | Cazzuni to Merikia. Western bank above the mouth, the long shelf, then the indentation west of the boom. Neither the boom nor the point under its lettering is sampled. | 140–187 |
| S04–06 | Merikia. Western beach, bend beneath the fields and straight below the road. Stops short of the projection and the eastern rocks. | 94–122 |
| S07–09 | Merikia to Gonia. Three successive rock faces approaching the base. The first is close to the change of tone across the sheet. | 61–79 |
| S10–12 | West of Gonia Cove. Inner bank of the narrow channel. At row 327 a separate pale line peaks at column 927 beyond the break at 923. | 45–49 |
| S13–15 | North of Gonia Cove. West bend and two points across the yard front, short of the narrow stem. | 37–41 |
| S16–18 | Town mole on the east horn. Outer incline, lower face and southern rim of a small loop. Open centre or roof shadow unresolved. | 50–55 |
| S19–21 | Temenia bight, labelled TEMANIA. Northern bank, east end and southern return. The pale bank may include beach. | 60–77 |
| S22–24 | Eastern rock. Rim below the bight, projecting tongue and round bank outside the road. | 71–92 |
| S25–27 | Head of Lepida. Inside a thin parallel line, then the elbow and return approaching the apron. A second light peak near column 1281 at S25 leaves the outer structure uncertain. | 116–127 |
| S28–30 | Lepida north quay. Diagonal apron and frontage westward to the rounded tip. The centre crosses a change in tone beside the lettering. | 105–121 |
| S31–33 | Lepida point towards San Giorgio. All three on the northern part. S33 has a second brighter rise near column 1078. Deep shade prevents following the bank continuously. | 107–120 |
| S34–36 | San Giorgio. Long bright eastern face and stepped western frontage near the leader line. A narrow floating structure could merge with the steps. | 127–133 |
| S37–39 | San Giorgio towards Angistro. Tank shore, western nose and shaded approach to the entrance. S39 picks the faint pale lip. The point itself lies near the watermark and boom. | 138–163 |

## Two additional samples

A later question about the boundaries of the named stretches prompted two fresh readings on O0633. S04 and S22 may belong to adjoining stretches. Their original rows and all other early readings remain unchanged. For Merikia the interior sequence is S05, S40, S06. For the eastern rocks it is S23, S41, S24.

- **S40** · At column 655 the beach below the road drops from grey 171 at row 489 to 87 at 490 and 67 at 491. I took (655,490), allowing 2 px and 98 m overall.
- **S41** · On row 538 the western rim of rock rises from grey 78 at column 1172 to 172 at 1173 and 213 at 1174. I took (1173,538), allowing 3 px and 89 m overall.

Both additions use the same roof fit and uncertainty calculation. Neither supplies a new witness. I checked the two original tables byte for byte through S39 after appending.

## Registration and independence

I used the [previous Codex outer roof fit](../readings-02/mosaic-transforms.csv), centred at (1000,200), with right and down increments exactly as tabulated. Output is in the [local metre grid](../../../../../pipeline/vision/standards/land.md). The [fit account](../readings-02/mosaic.md) gives 3.39 m radial RMS when each of twelve outer roofs is dropped and up to 11.3 m miss for five town roofs withheld together. None of them checks the distant cliffs.

I rounded up the sum of four terms for a cautious working 19-in-20 judgement. These are 12 m for the largest town miss rounded up, the pixel allowance times 3.0622718 m, the largest movement from the outer result under any other tabulated fit, and the change in radius under the approximate printed scale of 2.90 m/px. The last term is 0.1622718 m times pixel distance from (1000,200). It dominates at the mouth. This is a sensitivity allowance, with no measured 95% coverage away from the roofs. Positions on the sheet share errors. Distortion at joins, wrong identification and later changes remain possible. Decimal places permit replay.

**Limit on blindness.** I listed only the thirteen shore headings from the model. While checking prior Codex work first, I encountered a table of model control positions in the [earlier chart reading](../readings-02/chart.md). Its chart registration depends on that same coast. I excluded that fit, those controls and the earlier offsets from the new grid calculation. The new picks are on the unrelated mosaic against roofs. Because of the exposure, a fully blind reread of the model controls cannot be claimed. The earlier measured town frontage remains in [the original return](../readings-02/offsets-25m.csv).

## Checks from the originals

**X0017, figure 3, printed p. 1245, PDF p. 8.** Chart 372 credits the 1924 survey aboard *Dante De Lutti* and publication in August 1925. I used its 1871 × 1779 px embedded raster and the 381 px kilometre bar. After fixing the mosaic picks I compared spans between broad bends using the two scales alone. Approximate matching windows are ±5 px per end per sheet, wider where works intervened. A difference need not mean either source is wrong.

| Landmark | Mosaic pixel | Chart pixel | From the Merikia bend, mosaic / chart |
|---|---|---|---:|
| Bend under Merikia fields | 603,487 | 670,875 | origin |
| Indentation west of the boom, S03 | 473,612 | 526,1001 | 552 / 502 m |
| West rim south of Temenia, S22 | 1191,396 | 1368,755 | 1822 / 1859 m |
| West tip of Lepida frontage | 1106,666 | 1263,1098 | 1635 / 1663 m |
| Western of two southern noses, S38 | 743,817 | 836,1265 | 1098 / 1112 m |

The rim-to-Lepida span is 867 versus 942 m. At San Giorgio the chart shows an irregular shore where the mosaic has a broad, straight apron. The old spit by the town cannot decide the shape of the later loop. These checks give no justification for narrowing the grid doubts.

**US vertical.** X0058, 342-FH-3A26673, C1, is dated **27 November 1942** on the film strip. Its mount records receipt on 13 March 1943. The typed caption gives late November 1943. No separate 27 November 1943 exposure could be established from the local records. X0057–59 belong to the same sortie. The catalogue pairs them with A0001–03.

On X0058 (3604 × 4563 px including mount), a tongue near (2411,1100) leads to a round bank at (2507,1210) and (2525,1260). Pale apron edges appear at (2840,1625) and (2660,1665), then rock near (2387,1950) and a straight quay near (2240,2208). Allow 5–12 px for these transitions. The order supports the broad reading from S23 to S35. Cloud and the right edge interrupt the head of the bay. I cannot identify the second line at S25 or either side of S33 securely. No reusable independent pixel-to-grid transformation was found for these mounted prints. I kept these checks in image space.

## Return

- **What** · 13 stretches, 41 samples and the associated raw profiles by pixel and direction.
- **Sources** · O0633 for positions, X0017 and X0058 for checks. The original hashes match the catalogue for all five local files, including X0057 and X0059. Reproductions count once.
- **Sheets** · Verified, layers and land. Tested the fit at the centre and 100 px right and down. Reversing the north increment moves the latter test over 600 m. Checked links, row and field counts and distinct pixels. Inverting the rounded coordinates recovered all marks within 0.021 px.
- **Seen by** · Codex alone, checked. Earlier chart exposure disclosed above. No independent verdict on the positions.
- **Inferred** · A, fair for visible breaks except weak S18, S25, S33, S36 and S39. C, fair for chart form. D4, weak for assignment to named stretches, matches between dates and working doubts.
- **Needs** · Independent grid controls across the bay and a dated view resolving ambiguous edges before any claim of precision. No change to the model.
