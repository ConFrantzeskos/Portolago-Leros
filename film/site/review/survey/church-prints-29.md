# San Francesco · which view belongs to the school?

**Remove O0616 from the school brief.** Keep it for the church. The [catalogue](../../../../research/catalogue/builder.csv) puts the school behind San Francesco. [Antigravity's E96](https://github.com/ConFrantzeskos/Portolago-Leros/blob/24c58d2/film/site/review/evidence/panorama-1939-40.md) excludes it from X0016. These are two versions of the same exposure, as in [file 05](../../../../research/dossiers/05-photographers.md). Link O0616 to X0016 and the back E0008. Retain both fronts since different details survive.

## Two tests of the identification

1. On X0016 (1625 × 1051) I kept the rectangle x620–1260, y175–520 around the church and low wing out of the fit. Of 966 mutual SIFT matches, 749 fell outside. A single affine map fitted 671 of those within the RANSAC tolerance of 3 px. Of the 217 unused matches in the rectangle, 192 then fell within 3 px on O0616 (1500 × 844), median error 1.44 px. The six openings round to the bend and two beyond are particularly clear on the card.
2. From E3020 N−3850, E96's approximate station, bearings clockwise from grid north span **207.96°–228.00° for the school** and **291.72°–303.45° for the church**. At 289 stations in a square extending 40 m either way, every 5 m, the smallest gap between the two outlines was 44.54°. The entire proposed field is about 31°. Caserma Regina at 295.14°–301.88° can lie behind the church. The hospital at 276.08°–282.22° lies far to the left. Bearings alone cannot identify a particular roof. This is a test of E96's proposal, with no new camera registered.

The map from card (x,y) to hill (u,v) in original pixels, black margins retained, is

    u =  0.934180675 x + 0.013076185 y −  0.13519034
    v = −0.011447035 x + 0.935705303 y − 11.74137690

## What the three readers could see

Each read one plain print before comparing it with the model. First pixel centre (0,0) at upper left, x right, y down. Allowances describe the uncertainty in finding the edge. They say nothing about the camera.

- [O0616 from the hill](church-hill-29.csv) · 123 church marks and 28 possible ties elsewhere. On the tower the face turns near (673,184) and ends at (694,182). The left cap merges with the background. Keep the weak x633 line separate from the bright edge at x615. Three narrow openings on the nave. Two diffuse patches give no additional openings.
- [O0624 from the avenue](church-avenue-29.csv) · 34 points and segments at 1200 × 760. A clear head above the dark recess. The triangular shadow gives no sill. Three small marks on the nave give heads only. Trees hide the feet.
- [O0638 from the east](church-east-29.csv) · 39 marks at 1200 × 761. Both ends of the slot head can be measured. The outer right includes the return. Leave out the cross and base here.

Read with the [front and ruined flank](church-views-28.md). The avenue and eastern photographs are later than the completed church. No conclusion on what stood in 1938 follows from a later cross or intact parapet.

## The tower misses in opposite directions

I projected the corners in [church.py](../../../../pipeline/vision/church.py) with the two registered cameras. The [ten comparisons](church-tower-29.csv) retain the full error. F and B mean front and back, L and R the two ends of the opening. Positive is right and down. The cross is separate.

| Print | Masonry points | Mean model minus print, px | RMS distance about that mean, px | Cap errors relative to the opening alone, px |
|---|---:|---:|---:|---:|
| Avenue | 5 | +30.60, +16.10 | 0.72 | 1.06, 0.72, 1.20 |
| East | 4 | +6.33, −2.93 | 0.55 | 1.07, 0.68 |

The last column uses only the mean offset of the two opening ends to predict the cap errors. The cap was held out. The small residuals test local proportions. The building still misses the print by the full amounts above. The cross centre in the avenue misses by +24.13, +11.07 and needs its own check against the earlier front.

**Keep the tower where it is for now.** Raising it would worsen the eastern miss. Check both cameras on independent neighbours, then the church's position and common ground level. No camera, outline or height changed here.

[Repeat the tests](codex-methods/church_prints_29.py) from the project root with the O0616 original, X0016 front and a work directory, in that order. OpenCV 4.12.0. The script checks both digests, writes all matching pairs locally and reads the current outlines and cameras. Reference state cc4db8c. No new photograph to deposit.
