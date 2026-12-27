# Town hall · the long surviving front

**The two eaves agree to three tenths of a degree.** Their grid turns are 11.08° in 2024 and 10.80° in 2021. The common short strip at the foot differs by **3.7°**. I would use the two roof directions in the square adjustment with a scale of at least 1.4° each. I would give the proposed paving line no separate weight until another reader can follow the foot through the tree. The [joint turn of 11.77°](square-joint.md) is compatible with the eaves. These readings share imagery with that work.

I used the south line facing the piazza along sheet y = 20, east of the dark break at x ≈ 1147 on the image, stopping before the curved end. I took “long surviving front” to mean this straight run of about 20 m. Directions are counterclockwise from grid east. A constant translation and one lean at one height cancel between the ends. Mixing a parapet and its foot would spoil that property.

| Date and trace | Pass 1 | Pass 2 | Pass 3 | All picks together | Span east |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2024 piazza eave | 11.12° | 11.06° | 11.19° | 11.08° | 20.02 m |
| 2021 piazza eave | 10.72° | 10.78° | 10.83° | 10.80° | 20.02 m |
| 2024 possible foot, common west strip | 9.86° | 10.55° | 11.54° | 10.35° | 7.63 m |
| 2021 possible foot, common west strip | 6.36° | 6.98° | 6.62° | 6.63° | 7.63 m |
| 2024 bright lower transition, long | 11.26° | 11.31° | 11.57° | 11.35° | 20.02 m |
| 2021 bright west joined to dark east, tentative | 9.88° | 10.29° | 9.59° | 9.93° | 17.63 m |
| 2024 north return for comparison | 9.64° | 9.47° | 10.00° | 9.73° | 16.20 m |

The west strip is the brightening onto pale paving. A strong second band occurs beside the tree in the east. Joining that band to the western foot on 2021 reduces the apparent long-line discrepancy to 1.4°, at the cost of assuming two different transitions are one edge. By itself the dark east trace gives 7.27° and 10.60° on the two dates. That is why I would decline to use it as an established foot. A one-pixel transverse error at one endpoint costs 1.36° across the long line and 3.56° over the short one. The 0.28° agreement measures repeatability between these prints.

[212 measurements](codex-methods/hall-turn.csv) · [Replay and source check](codex-methods/hall-turn.py). I split integer columns x = 1152…1194 into three disjoint sets by the remainder after division by three. Each pass spans the front and uses separate raw samples. The three passes share a reader and an exposure. In each column I selected a local maximum of the signed difference of adjacent rows in mean RGB and located its peak with a three-sample parabola. I fitted the median of pairwise slopes after converting each position to grid metres. Changing the search window’s starting fall from 0.18 px per pixel to 0.12 and 0.24 gives 11.08° and 11.16° in 2024, 10.80° both times in 2021. No model edge is fitted to a picture.

The tiles are [GeoEye 2024 north](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/18/101913/150625), [south](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/18/101914/150625), [WV03 2021 north](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/12457/18/101913/150625) and [south](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/12457/18/101914/150625). The signed y origin is the north edge of row 101914. The x origin is the west edge of column 150621. Supply the four original JPEGs in this order to `hall-turn.py --pick` to check the readings. The CSV alone suffices for the angles.

**Planted error with photographs alone.** As the [updated method](../../../../pipeline/vision/standards/layers.md) requires, I also removed both satellite dates, January and all four dimensional observations, then placed the same 0.90 m east error in the hall marks. The [recovery](codex-methods/square-trials.md#planted-shift-with-photographs-alone) is 0.804 m east on the weak map reference, **0.897 m east relative to the other five**, 0.041 m south. All sources together return 0.90 m east. The absolute frame floats more than the relative distances.
