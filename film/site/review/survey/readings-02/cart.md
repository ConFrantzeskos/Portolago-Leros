# I0029 | The ruined house beyond the cart

**The visible ruin lies on bearings of roughly 75° to 80° clockwise from grid north.** The right edge of the print cuts through masonry. Neither end has a clear foot.

| Mark on the 929 × 600 print | x, y from upper left | Bearing | Elevation above eye |
|---|---|---:|---:|
| Left wall near the roof | 786, 202 | 75.3° | 2.9° |
| High broken projection | 839, 179 | 77.1° | 3.7° |
| Last clear upright | 919, 196 | 79.9° | 3.1° |
| Right edge of the print | 928, 197 | 80.2° | 3.1° |

Sources — I0029, I0051, G0114 and X0116 are one print. The window triples on the wings and the pair over the entrance identify the front of the sailors’ barracks. Only its geometry supplied camera points.

Camera — A centred fit puts the eye at E 2291.5, N −4080.8, +3.4 m, facing 63.6°, down 1.0°, roll +1.6°, focal length 1545 px. These are trial values. A shift of the assumed centre changes the axis much more than the ruin’s bearings.

Checks — The shared photogrammetry tool recovered a known test camera. Thirty-three arch and sill marks gave 2.2 px RMS per coordinate. Twenty-eight withheld marks gave 3.4 px, including a 16 px miss at (325,236) among palm leaves. Omitting the near wing moved the eye nearly 10 m and the right bearing down 1.6°. Fitting lens distortion raised that bearing 1.8° and worsened the withheld check. Allow roughly 2° for these choices.

Inferred — The left roof mark rises about 5 m above the eye for every 100 m of horizontal range. The last upright rises about 5.5 m per 100 m. The horizon is near y 281 on the left wall. With the barracks yard level assumed, choosing y 290 or 300 for the buried foot changes range from about 400 to 190 m.

Seen by — Independent reader 02, found. No earlier camera or ruin bearings consulted.

Needs — A second view or a measured point on the ruin for range and absolute heights.

## Comparing the sight lines

[Camera marks and starting values](cart-ties.json) reproduce the fit with the shared [photogrammetry library](../../../../../pipeline/engine/photogrammetry.py). From the repository root, read the JSON as a dictionary and pass it to `fit_camera`. Use `pixel_ray` with the resulting camera and the four original marks. Azimuth is the angle from north towards east. The listed standard errors for the eye from the fit are 1.16, 0.67 and 0.19 m in E, N and Z. They omit the alternative control and lens choices above.

After measuring, I compared the [first reading](../base-plan.md). Both fits put the visible masonry between about 75.3° and at least 80.2°. The first reading gives 75.4° to 80.3°. This agreement uses the same print and barracks. **The distance is much less certain.** If I take the proposed 185 m and assume +1.10 m at the barracks, the eye is 2.32 m above that ground. The left mark would be about 11.6 m above it and the high projection about 14.3 m. Changing the distance by 20 m changes those heights by about 1.0 and 1.3 m. They cannot fix the scale on [the club drawing](dates-scale.md) or replace an independent reading of O0410.
