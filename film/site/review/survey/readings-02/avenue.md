# The avenue into Gonià

**Move the centre north for the trial. Allow about 8 m for the carriageway.** Only one station gives two probable kerbs. It is east of the crossing. The western readings mix walls, verges and paving. Keep the change outside the measured street network.

The [naval plan](roadplan.md) and [1943 mosaic](roadphoto.md) were read separately, using existing control points. Compare [the five stations](avenue.csv) in metres. The different photos of the base do not have half-metre accuracy. The decimals allow the calculation to be repeated. [The readings](https://github.com/ConFrantzeskos/Portolago-Leros/issues/1#issuecomment-8297669312) preceded [the builder's figures](https://github.com/ConFrantzeskos/Portolago-Leros/issues/1#issuecomment-8297790314).

| E | Middle on plan N | Middle of pale strip N | Trial N |
|---:|---:|---:|---:|
| 2300 | −3934.6 ±4 | −3926.4 ±5 | −3931.0 |
| 2340 | −3928.9 ±4 | −3922.5 ±6.5 | −3925.0 |
| 2370 | −3923.8 ±4 | −3918.3 ±5.9 | −3920.5 |
| 2400 | −3914.5 ±4 | −3911.2 ±7.8 | −3914.5 |
| 2450 | −3894.1 ±3 | −3892.2 ±6.7 | −3896.6 |

The two westernmost centres differ by 8.2 and 6.4 m. A four-pixel bright band can include a pavement or a roof. The builder reads about 8 m in that print where the full tonal width here reaches 14 m. The [two pale bars](mosaic-base.csv) cannot simultaneously serve as independent proof of the two buildings and of an empty roadway there.

## Try the line against standing walls

In [streets.py](../../../../../pipeline/vision/streets.py), way 303513038 has a 14 m reservation including two footpaths. The paved width is 9.8 m. Preserve the western end, replace the next bend by (2260, −3937) and (2390, −3917.5), and rejoin at the existing (2430.879, −3905.305). The five trial centres fall inside both sets of allowances. The test uses rectangles from [the missing list](../missing-1938.csv), rotated anticlockwise from east. Distances are normal to the nearest segment.

| Structure | Old axis to nearest wall | Trial axis to wall | Remaining after 4.10 m half-width | Remaining after 5.05 m including footpath |
|---|---:|---:|---:|---:|
| House by basin | 7.11 | 5.38 | 1.28 | 0.33 |
| Stores | 2.79 | 5.77 | 1.67 | 0.72 |
| Petty officers | 2.65 | 5.07 | 0.97 | 0.02 |

Narrowing in place to 8.2 m still crosses both long buildings. Moving the axis while retaining 14 m crosses all three. The joint trial of 8.2 m and 0.95 m footpaths passes `canon.run_over` and a stricter zero-overlap check. **Two centimetres at the quarters is no practical margin** against metre-scale errors. Inspect kerb returns and actual walls, then repeat the [ground sections](parade.md). None of this dates the long buildings.

## A second test at Regina

[O0365](regina365.md) gives two bright-edge gaps of 4 and 4.5 pixels, or roughly 8 and 9 m using the supplied block length. Roof edges alone cannot establish the clear street width. [O0338](regina338.md) cuts off before the site. Keep this street unresolved.
