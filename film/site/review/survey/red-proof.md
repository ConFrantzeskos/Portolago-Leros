# Reading the red lines on the 1940 print

**Failed against the photograph.** All four examples have visible errors. The renderer and my code can place the very same line on the wrong side of a wall. The [full-size return](blind-codex.toml) identifies the misses for ten buildings.

**Check the shop section before moving the street.** The red shop roof sits about seven pixels high, even where the line at the bottom of the shop and the kerb both agree with the photograph to within two pixels. The cinema roof runs low on both sides. Sliding the whole image to help one would hurt the other.

[Claude’s full-size proof](../evidence/town-1940.jpg) · [Original](../../archive/aerial.jpg) · [Camera](photo-1940.md) · [Mercato check](market40.md) · [Measurements](codex-methods/proof-read.py)

In the [local comparison](codex-methods/market40.html.in), select **Inspect failed alignments**, **Kerbs** and **Show Claude’s model in red**. The building buttons inspect the four areas below. **Inspect town errors** opens the full frame. Hold the picture to see only the original. The red view comes from c98b867. No geometry, camera, image pixels or light settings were changed here.

## Test the display first

The JPEG is 3220 × 2128, twice the dimensions of the print. Its pixel centre j corresponds to (j − 0.5) / 2 in the smaller image. On 10,091 model points the projection used for **Kerbs** and [the builder’s formula](../../../../pipeline/vision/proof.py) agree to better than 0.000001 px. That checks the formula. The camera can still be wrong.

To check the actual red image I measured the shortest distance from the projected outline to a red pixel. All figures are in pixels of the original. The last column deliberately shifts the projected curve down five pixels before testing again.

| Feature | Samples | Median | Maximum | Median with planted shift |
| --- | ---: | ---: | ---: | ---: |
| Tower coping edges | 200 | 0.21 | 0.34 | 1.24 |
| Outer rim | 260 | 0.20 | 0.34 | 3.92 |
| Middle step | 332 | 0.21 | 0.35 | 3.83 |
| Upper step | 375 | 0.20 | 0.33 | 0.29 |
| Opening | 421 | 0.20 | 0.33 | 0.49 |

I used the middle 80% of each straight edge and the frontmost seven-pixel band on each projected ellipse. **The last two tests fail to distinguish the shifted curve.** Nearby lips, the palm and the ring’s other edges supply plenty of red pixels. I would exclude vegetation for the proof and retain a separate layer of building edges. The outer rim and coping do test the registration. Their small errors here measure agreement between two displays of the model. The actual print still shows [a 6.23 px tower miss and up to 10.23 px on the outside rim](market40.md#the-sea-wall-and-kerbs).

## Read the roofs and the ground separately

Vertical differences are red minus print. Positive means too low. For each site I selected windows after looking at both images. I read the strongest transition of the expected sign on the unmarked original, the brightest part of the kerb, and the middle of the nearby red stroke in the proof. These are repeatable comparisons on a shared print, with some kerbs already used to set the camera.

| Feature | Sections | Median Δy | Range of medians in 15 tests |
| --- | ---: | ---: | ---: |
| Via Querini east range, near roof band | 9 | −7.25 | −7.25 to −7.00 |
| Same columns, shopfront bottom | 9 | −0.25 | −0.25 to −0.25 |
| Same columns, kerb | 9 | +0.25 | +0.25 to +0.50 |
| Customs, front roof band | 3 | −8.50 | −8.50 to −8.50 |
| Cinema, far coping | 4 | +9.13 | +9.00 to +10.22 |
| Cinema, near coping | 4 | +9.50 | +9.38 to +9.50 |

- **Via Querini.** The nine columns run from x711 to 851. Taking roof minus bottom separately at each column gives a median of −7.00 px. One vertical metre at the [model’s nominal 8.80 m top](../../../../pipeline/vision/querini.py) shifts y by about 9.38 px there. The residual is equivalent to about **0.75 m extra height** with plan and grade fixed. This is a check on one frontage. The lower edge includes dark thresholds and awnings. A projecting trim or a setback can move the apparent roof band. I would check the section and floor levels before cutting a wall.
- **Customs.** The front band lies low in the photograph relative to the model at x90, 165 and 198. The bottom of the same wall is close to the frame. I cannot establish its height from the roof miss alone.
- **Cinema.** From the curved end back, the far-edge misses at x365, 430, 500 and 621 are +12.25, +9.50, +8.75 and about +7 px. The near side at x400, 450, 524 and 570 gives +10.50, +10, +9 and +8.25. The two sides move together and the discrepancy diminishes towards the rear. Check turn, placement, height and the corrected length together. Do not infer a two-metre shortening from this pair of traces alone.
- **Town hall.** The return and long parapet disagree by different amounts. The earlier [two overhead measurements](hall-turn.md) put the surviving eaves near 11°. The foot remains a weaker constraint. Compare the same return after the joint adjustment.

For the 15 tests I varied the stripe width from three to eleven columns and the red-channel excess threshold from 23 to 42. That range tests the measuring procedure. It cannot bound the error from choosing a different stone. Run `python3.12 -B film/site/review/survey/codex-methods/proof-read.py` for every station. The reading is pinned to both original files by digest. [Regenerate the local viewer](market40.md#why-the-first-overlay-was-visibly-off) on this revision. No Blender run is required.
