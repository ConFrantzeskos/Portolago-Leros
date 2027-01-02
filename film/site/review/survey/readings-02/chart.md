# Porto Lago before the town · X0017, Figure 3

**One source, checked by reader 02.** The survey aboard *Dante De Lutti* is dated 1924. The Istituto Idrografico della Regia Marina published chart no. 372 at Genoa in August 1925, scale 1∶10,000. The reproduction in *Rationalising violence: Leros*, p. 1245 (PDF p. 8), credits the General State Archives, Rhodes. I read only this figure against the project grid, coast and club footprint. The holdouts test registration. They supply no independent evidence of the old shore.

## Houses and the club

**I initially counted 14 possible building marks including the approach, eight of them in a clear row.** I followed the water from the sharp garden corner eastward to the road descending from Temenia. The isolated garden square, the group by *Asta Bandiera* and inland marks on the way to *Molino* fall outside this count. A joined shape counts once. Even the clearest rectangles give no number of dwellings or proof of use.

| Group | Approximate centres (u,v) in the original raster | Reading |
| --- | --- | --- |
| Main row, 8 | (1199,594) (1213,593) (1225,591) (1232,590) (1248,593) (1258,594) (1267,594) (1278,597) | Fair. Compact dark blocks distinct from the stippled ground. The first touches a line. |
| Behind that row, 2 | (1209,587) (1255,587) | Weak. They thicken the ends of lines beside hatched plots. |
| Ends of row, 2 | (1188,601) (1289,602) | Weak. Each merges with a bend or junction. |
| Southwest approach, 2 | (1160,626) (1169,619) | Weak. Solid enlargements against garden boundaries. |

The **isolated square** in the garden immediately west of town centres on (1129.2,626.4), or approximately **(2449, −4014) m**. Its centre lies about 46 m inland from the chart edge, 53 m inland from station 394 on the later naval quay and 28 m northwest of the later club centroid. At grayscale below 128 the mark occupies 40 pixels within columns 1126–1132 and rows 624–629. Its 7 × 6 px envelope scales to **18 × 16 m**. Cutoffs of 75 and 160 give envelopes of 6 × 6 and 7 × 7 px. Allow about 16 m for locating the symbol (largest hold plus one pixel, rounded up). The footprint and actual wall lengths remain unknown. A separate square much farther west at Merikia (812,861) is outside this frontage.

The **officers’ club** footprint from `places.toml`, transformed by `canon.on_grid`, has centroid (2473.0, −4028.6) m or (1138.4,631.8) px. Its extent spans u 1133.8–1142.7 and v 626.5–637.2. A small, tapered dash at (1139.7,633.3) falls inside it. Similar dashes repeat in the garden. **I see no distinct building block there.** The isolated square’s nominal ink envelope misses the footprint by just 3.5 m, far within registration error and the club’s own 4 m allowance. The chart cannot establish absence, continuity or identity.

## Water’s edge

**The later naval quay lies about 25 m farther out at station 275 and 21 m at 300.** These are the only sampled gaps larger than the working uncertainty. Dropping any one fit point gives 23–28 m and 21–25 m respectively. This suggests a local extension, with weak confidence in the cause. The town wall runs from −10.9 m to +15.3 m on its regular stations. At the join with the mole the +21.7 m gap falls within a 23 m allowance. No town or mole station resolves a shift. A small gap cannot prove an unchanged edge.

[Measurements at 25 m intervals](offsets-25m.csv) follow the three `edge.toml` lines in their stored order, starting separately at zero. Each includes the exact end, so two common joins appear twice (49 rows, 47 locations). The first naval station is at the south end. Town stations run eastward and around the horn. The mole starts at the end of the town wall.

I followed the water-facing ink beside the soundings, skipping projecting stems and avoiding offshore dots. Each station on the curve from `canon.line` is paired to the nearest point of the traced shore by Shapely. The signed shortest distance `later_seaward_m` is positive when the later station lies to the right of the directed trace, on the sea side, and negative inland. A 1 m chord centred on the nearest chart point gives the local direction. At a corner this measures separation from the corner. It gives neither fill width along a prescribed bearing nor the amount reclaimed.

`screen_m` rounds up the largest hold error (13.10 m), plus one pixel for a clear stroke or two for crowded ink, plus the later line’s stated allowance (0.5 m town, 1 m naval, 4 m mole, larger at a join). A signed gap inside this screen remains unresolved. These are empirical margins. The seven holds cannot support a 95% bound, and errors on neighbouring stations share the fit. Extra decimals make the calculation repeatable. The final columns give ranges across eight omitted-control fits and a separate affine sensitivity check.

### What looks built on the chart

- **Likely natural, fair.** Broken, hatched rock rims frame the west end and the east return. The small smooth spit between ruled lines and the eastern rock remains unclear.
- **Likely artificial, weak.** At the flagstaff, along the garden, up the western approach and on the eastern diagonal, straight paired lines and sharp corners suggest a worked margin. A road beside a natural bank could give similar marks. Masonry, a quay wall and its date cannot be inferred from those lines alone.
- **Unclear.** The smooth town arc has narrow strokes projecting into the water near u 1188, 1232–1235, 1246 and 1253. They suggest local works. They do not settle the intervening bank. The short western face and bends also lack a diagnostic symbol.

These classes in the CSV refer to the **1924 trace**. All three later comparators are built edges. The traced pixels below run in order. Interpolate straight between observations and join successive groups. The two rock groups, west-pier and spit use the two-pixel allowance.

```text
rock-west      1040,743 1048,744.5 1054,746 1057,743.7 1060,741 1061.8,738 1062.2,733 1062.6,726 1061.9,719 1061,715 1059.8,712 1057,708 1053,704
short-face     1051.6,699 1051.8,689
base-turn      1050.5,687 1048,684 1046.6,681 1046,678.5 1046.6,675 1048,671 1049,669 1051.5,665
flag           1057,660.6 1063,655.4 1069,652.3
base-bend      1073,648.5 1077,645.6 1081,643.7 1086,642.6
garden         1094,642.6 1102,643 1114,644 1126,644 1134,643.7 1142,644.5 1147,645
west-approach  1153,638.6 1159,632.5 1165,628 1169,624.5 1171,622.2 1175,615.1 1179,610.4 1183,607 1188,604.5
west-pier      1193,600.5 1199,599.4
town           1208,598 1217,597.4 1225,597 1233,597 1241,599 1249,599.4 1259,600.5 1262,601 1263,598 1266,598 1271,599.3 1277,601.4 1283,602.4 1288,605.8
east-face      1295,611.6 1304,618.4 1313,626.3 1317,629
spit           1317,632 1315.2,636 1312.4,641 1311.4,645 1310.3,649 1308,653 1305.5,657 1303,661 1302.5,663 1304,668
rock-east      1307,666 1313,661.7 1317,660.4 1325,660 1331,660.3 1338,655.9 1344,654
```

## Registration on the project grid

The embedded figure measures 1871 × 1779 px. Pixel (0,0) is the upper left pixel centre. u increases right and v down. E and N are local metres in UTM 35N less (484248.950, 4113389.371). I selected eight natural features for a single planar similarity and reserved seven others before fitting. No front under test entered the fit. I set rejection limits of a reversed orientation, over 2% disagreement with the metric bar or any hold over 30 m for a broad comparison.

The shared `photogrammetry.align_sim3` fit on (u,−v,0) gives

```
E = −513.873684 + 2.62455185 u − 0.00163137 v
N = −2368.518742 − 0.00163137 u − 2.62455185 v
```

**Scale 2.62455 m/px**, rotation −0.0356° after reversing v. The 1,000 m bar spans about 381 px (u 958 to 1339, v 1466–1468). Treating the printed Molino position 37°07′46.00″ N, 26°50′37.67″ E as modern WGS84 with `grid.utm` gives (1876, −4146) m, about 1.26 km from the fitted symbol near (1380,579). I excluded it. The reason for the discrepancy is unknown.

**Fit RMS 8.22 m (3.13 px). Held RMS 9.68 m (3.69 px), median 9.68 m, maximum 13.10 m.** The holds average +4.1 m east and −2.7 m north. They include uncertainty in matching generalized coast shapes and in the reference points themselves. A separate affine fit raises held RMS to 13.00 m and moves the trace by up to 8.6 m. Omitting each fit point in turn moves the similarity trace by at most 3.9 m. The reading fails the 2 m natural-shore and 0.5 m wall tolerances.

IDs below are zero-based vertices in `land.toml` under `shore`. W = `punta_cazzuni_to_merikia_rock`, M = `merikia_to_gonia_rock`, T = `temenia_bight`, E = `east_shore_rock`, S = `san_giorgio_to_punta_angistro_rock`. Residuals are fitted minus reference.

| Set | ID | u | v | E | N | ΔE | ΔN | Miss m | Miss px | Feature |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Fit | W3 | 310 | 1310 | 297.9 | -5811.9 | -0.3 | +4.7 | 4.7 | 1.80 | West turn of entrance spur |
| Fit | W20 | 373 | 1145 | 459.8 | -5368.0 | +3.4 | -6.2 | 7.1 | 2.71 | East tooth of western rock |
| Fit | W41 | 580 | 954 | 993.1 | -4874.5 | +13.7 | +1.2 | 13.8 | 5.24 | Western elbow before Merikia |
| Fit | M0 | 896 | 907 | 1836.9 | -4746.6 | -0.7 | -3.8 | 3.9 | 1.49 | Squared rock at eastern end of Merikia |
| Fit | T18 | 1442 | 613 | 3271.7 | -3981.5 | -2.0 | +1.8 | 2.7 | 1.01 | Northern bend of eastern beach |
| Fit | E17 | 1325 | 862 | 2958.6 | -4640.1 | +3.7 | +7.1 | 7.9 | 3.03 | West cusp above small inlet |
| Fit | S9 | 886 | 1269 | 1820.2 | -5701.0 | -10.8 | +0.5 | 10.8 | 4.12 | Eastern of the twin southern noses |
| Fit | S25 | 552 | 1435 | 939.6 | -6130.5 | -7.1 | -5.2 | 8.7 | 3.33 | Point inside Angistro |
| Hold | W7 | 327 | 1258 | 336.2 | -5672.8 | +6.1 | +2.1 | 6.4 | 2.45 | Tooth north of entrance spur |
| Hold | W46 | 640 | 937 | 1155.8 | -4829.6 | +8.5 | +0.8 | 8.6 | 3.26 | East end of rock shelf |
| Hold | M15 | 981 | 784 | 2062.0 | -4414.9 | -2.5 | -12.9 | 13.1 | 4.99 | Turn of rock under track |
| Hold | T12 | 1403 | 632 | 3174.1 | -4022.6 | -6.8 | -6.9 | 9.7 | 3.69 | Notch in north side of bight |
| Hold | T29 | 1482 | 726 | 3374.5 | -4276.9 | +0.0 | +0.5 | 0.5 | 0.21 | Southeastern beach bend |
| Hold | E4 | 1390 | 823 | 3120.4 | -4527.7 | +12.5 | -3.1 | 12.9 | 4.91 | Rounded southern toe of east rock |
| Hold | S23 | 589 | 1469 | 1019.1 | -6225.4 | +10.5 | +0.5 | 10.5 | 4.00 | Inner corner opposite Angistro |

## Handover

- **What** · Independent reading and 25 m comparison of the naval quay, town wall and mole.
- **Sources** · X0017, Figure 3 alone. The grid and canonical lines provide the reference geometry.
- **Sheets** · Verified, layers and land. Tests recovered a known planar transform, detected a planted 31 m error, checked the UTM central meridian and quarter-circle length, and reversed the offset sign when the trace reversed.
- **Seen by** · Reader 02, blind. Checked on the source raster. No second root.
- **Inferred** · C, fair for ink positions. D4, weak for house use and shore construction. Building dimensions and continuity are unknown.
- **Needs** · An unrelated survey or dated view of this frontage to test the offsets and interpret the marks. No change to the model.

## Comparing the two counts

**We found the same eleven marks along the later town front.** The extra three in the first list above belong to the walled gardens in [the first inventory](../chart-1924.csv). I compared the two sets by nearest centre after both were written. [All fourteen pairs](chart-match.csv) are unique. The eight in the main row correspond to 26, 29, 25, 24, 27, 28, 30 and 31. Behind them are 21 and 22. The eastern end is 34. The western bend is 33 and the two approach marks are 39 and 36. These last three account for the whole difference. This confirms the count of symbols. The weaker ones still touch boundaries.

The raw differences range from 4.13 to 6.88 m. All fourteen fall east of their partners, median +5.77 m east and +1.37 m north. This common shift explains why a count can agree while a wall position cannot. [The builder](../chart-1924.md) used a local correction from houses. The blind fit used only the coast. I kept the original fit and the signed offsets. Do not apply a correction from these same fourteen and then cite them as independent controls.

The isolated garden square is a separate fifteenth point, No. 38. Its two estimates differ by about 6 m. Neither reader sees a second large block on the club site. A symbol missing at this resolution does not date the villa. The readings agree that part of the naval quay projects into the earlier water. I cannot confirm the distance along its whole length from my fit.
