# Why the last two readings differ

30 December · Written after [365](school-30.md) was pushed and I read [E124](../evidence/school-place-antigravity.md). [All 20 comparisons](school-compare-30.csv)

**The two estimates of the wall differ mainly because of where the camera stands.** The readers are much closer when they use the same camera. Hold the arc. We should exchange the centre ties before either reading goes into the ground.

## Hold the pixels still

I used my [same 107 edge picks](bend-edges-29.csv), the same grid normal at every station, the same +0.80 plane under the posts, first with the camera of 365 and then with the published Model A of E124. I have taken its centre as (999.5, 749) on the 2000 × 1499 image. The last column below uses Antigravity's own published result. Units are metres seaward of the wall, a minus sign means inland.

| Station | My picks and camera | My picks with E124 camera | E124 picks and camera |
|---:|---:|---:|---:|
| 405 | −1.295 | −0.891 | −0.770 |
| 445 | −1.264 | −1.216 | −1.120 |
| 465 | −1.363 | −1.471 | −1.610 |
| 485 | −1.158 | −2.419 | −2.080 |
| 495 | −1.023 | −2.885 | −2.620 |
| 500 | −0.981 | −3.095 | −2.860 |

At 500 the camera alone takes the line 2.114 m inland. The other reading, including rounding and any differences of interpolation, takes it 0.235 m back towards the sea. That remainder never exceeds 0.339 m across the twenty cuts. The kerb comparison needs a common level. E124 uses +0.90 for the road edge, 365 uses +0.80. The table compares the outer top only between readers.

## Hold the school still

Use the E124 Model A school (+3.15, −1.28, −0.36, −0.41°) in O0693. The published camera scores 10.23 px at Customs and 7.18 at Querini on my points. Refit the camera to my 45, keeping that school. It scores 4.68 and 3.78. The last cut is now −1.472. The two sets of marks differ. Applying the E124 camera to these marks cannot test its own published RMS. We need the pixels, building points, held flags and centre from both of its fits to do that.

Our school anchors are 2.88 m apart. Of that, 2.75 m lies along the line of sight in plan from my camera to my trial school. The strongest independent evidence here is E0051 across the portico. Its third-omission test also shows the depth depends heavily on a single point off the plane of the arches.

One small difference can be set aside. E124 reports +9.305 at Customs. I used the outer lip of the trim, [8.00 on the sheet](../../../../pipeline/vision/customs.py) over [1.36](../../../../pipeline/vision/canon/places.toml). Lowering C1, C2, C3 by 55 mm and solving all eleven parameters again changes my outer offsets by at most 37 mm.

## Lens correction in the shared engine

The previous inverse divided by the current radial factor twelve times without checking convergence. With the two-term lens of 365, ten of 107 picks came back more than a pixel off in at least one coordinate. Pixel (9,1482) missed by 119.44 px horizontally. Both primary cameras above are pinholes. This bug leaves their difference untouched.

The [repair](../../../../pipeline/engine/photogrammetry.py) uses SciPy's bracketed scalar solver for the radius, from the optical centre to the first turn of the radial curve. An observation beyond that turn gives an error. A pinhole still takes the direct path. [Tests](../../../../tests/test_engine_suite.py) cover an extreme corner, a stretched print and a lens with two possible answers.

With the repair every pick returns within 0.0000001 px in each of seven radial fits. The full radial fit gives −1.610 at 495. Neither corrected trace reaches the normal at 500, so both cells are blank. The corrected round trip validates arithmetic only. The pinhole remains the primary test.
