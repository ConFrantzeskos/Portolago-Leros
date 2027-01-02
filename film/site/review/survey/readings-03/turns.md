# Four houses and nineteen roof lines · 2 January 2027

[The readings before comparison](https://github.com/ConFrantzeskos/Portolago-Leros/issues/1#issuecomment-8298860315) · [Grid endpoints and directions](turns.csv) · [Native windows, three passes and combined fits](turns-pixels.csv)

The Mercato's long east front reads **105.77° in the old photograph and 106.28° in the satellite view**. Its shop front is skewed on the architect’s axes. Feeding either angle straight into the building adjustment would turn the whole market about five degrees too far.

## Before opening the house tables

I knew these buildings from earlier project work. I used the photographs, the existing cameras and [the earlier search position Y03](../readings-02/plan-search.csv#L26). I did not consult the current four placement angles before filing the 19 lines. The cameras share control with the reconstruction. All three passes on any print are one reading of one exposure.

Here angles run counterclockwise from east, modulo 180°. The table also gives grid bearings clockwise from north, modulo 180°. **Doubt is in degrees** on this sheet. Endpoints describe edges at roof height. Do not use them as wall feet.

| Building and edge | 10 August 2024 | Air print called 1940 | O0338 |
|---|---:|---:|---:|
| Mercato east | 106.28 ±3.6 | 105.77 ±2.0 | |
| Querini north straight | 3.68 ±0.7 | 3.89 ±0.8 | |
| Querini seaward run | 176.07 ±4.3 | 175.12 ±1.1 | |
| Balilla high rear | | 76.71 ±2.0 | 76.75 ±5.2 |
| Mattantou west | 64.72 ±3.0 | | |

### Repeat the reading

- **G** is Esri GeoEye-1, zoom 18, upper left of column 150623 and row 101913. Use only tiles (150623,101914) and columns 150625–150627 in rows 101913–101914. Grid positions come from the inverse slippy-map equations and [the project grid](../../../../../pipeline/atlas/grid.py). A constant displacement at roof height cancels.
- **A** is [the full print](../../../archive/aerial.jpg), 1610 × 1064. **B** is O0338, also X0119 p. 6, 3000 × 1687 with black margins. Use [the shared camera library](../../../../../pipeline/engine/photogrammetry.py), `ray_to_z`, with the respective `oblique_1940` and `oblique_1933` cameras in the frame table. Z = 10 m is an arbitrary common level for each line. Changing it to 14 m moves both ends and changes the direction by less than 0.000001°. This does not hold for a sloping edge.
- Coordinates count right and down from the top left edge. Read native greyscale values. Take the longer pixel axis as the independent variable. Visit each whole column or row from the first to the last inclusive, sampled at its centre. At the interpolated line position search either side by the recorded radius. The sign multiplies the first difference in the other axis. Choose the strongest positive local peak reaching the stated contrast, interpolating its position by a parabola through the peak and its two neighbours. Skip weak, clipped or flat peaks.
- Pass 1 takes indices divisible by three. Passes 2 and 3 take the next two remainders. These sets are disjoint. Pass 0 fits all picks together. Use the median of all pairwise slopes and the median intercept of the residuals. MAD is the median absolute distance in the measured pixel direction. There were 1,902 usable samples in the 19 windows. Repeated samples along one edge are correlated.
- Allow the largest change from the combined fit over the three passes and five trials removing successive fifths of the sorted picks. Add the largest change on moving the ends oppositely by half the listed drift along either pixel axis. Drift reflects visible edge ambiguity, particularly parked vehicles and changes of coping. Add a working directional allowance of 0.2° for G, 0.5° for A and 1° for B, then round up to 0.1°. These are judgement estimates for nineteen chances in twenty, not calibrated coverage.

A few edges are especially vulnerable. The market's north composite changes level. On Querini, extending the lower east run into the bend and vehicle shadow gave 67.57° in the wider search. A shorter run gave 79.67°. I excluded both from the adjustment. The straight southern boundary near house 29 reads 8.15° and appears to be a yard wall. The bright main roof returns at 153.93°, compatible with the west side.

## After filing the marks

Use one direction per exposure for each building. Convert working 95% limits to approximate input standard deviations by dividing by 1.96 and rounding up to 0.01°. This assumes symmetric normal errors for weighting. The program has its own extra 0.4° term. The other segments check identification and carry no additional weight.

- **Mercato.** The [east wall](../../../../../pipeline/vision/asbuilt.py#L37) runs at 90° + arctan(0.0885) = 95.0575° locally. Subtract that from lines 2 and 5 of the CSV. The implied building turns are 11.22° and 10.71°. The latter differs from the standing table by 0.17°. The short rear edge reads 10.51°. The simplified footprint's circular end cannot supply the angle of this long straight.
- **Querini.** The [north front](../../../../../pipeline/vision/querini.py#L124) is already drawn on the grid. Its chord from (2775.87, −3865.37) to (2850.59, −3860.96) runs at 3.378°. Subtract this from lines 8 and 9. The implied additional turns are 0.30° and 0.51°. The seaward sequence bends, so keep lines 10 and 11 as a check. Its western chord from (2794.55, −3932.55) to (2822.30, −3934.98) gives 175.00°.
- **Balilla.** The upper hall is rectangular. Subtract 180° from lines 16 and 18 for the direction convention of its sheet. O0338 is a single second exposure however many copies survive.
- **Mattantou.** Add 90° to line 19. The weaker return on line 20 checks the identification. Both come from the same tile.

### Margins with and without the seven bearings

| Building | Whole outline before | After | Turn limit reached including offset |
|---|---:|---:|---:|
| Mercato | 2.94 m | 1.51 m | 1.93° |
| Via Querini | 2.41 m | 1.88 m | 0.94° |
| Balilla | 3.48 m | 2.67 m | 1.94° |
| Mattantou | 1.43 m | 1.18 m | 2.51° |

These are conditional results of the project adjustment at d54e64fa with just the seven new directions switched in and out. **All four remain open.** The comparisons changed neither a placement nor a tolerance. The second installation reproduced the figures to 0.001 m and 0.001°. The first issued floating point warnings on matrix products. Both solutions were finite with positive semidefinite covariance. No individual position residual tripped the local test. The global sum of 131 falls below the expected 171–251. That calls for scrutiny of the weights and correlations before treating the margins as measured accuracy.
