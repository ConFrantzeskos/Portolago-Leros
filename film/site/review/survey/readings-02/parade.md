# What the 1935 parade can settle

**Keep the level strip by the drain for the trial. Test the road and the warehouse separately.** Both large discrepancies fall outside the photograph. The print shows the parade, the drain and the unfinished warehouse side. It does not show the ground under the store.

## What is above each point

These are the earlier bare trials with the school alone, then with the barracks and Gonià added. The old avenue is present in both. Heights are in metres above sea. Use the ground mesh in [the shared survey check](../../../../../pipeline/engine/mesh_audit.py) for the underlying level. Use [the sections](../sections_33.py) to find what actually covers it.

| E, N | Survey | Without the naval group | With group | First visible surface |
|---|---:|---:|---:|---|
| 2290, −3966.25 | 3.627 | 3.699 | 0.962 | Tiled roof at 8.75 |
| 2280, −3942.5 | 3.547 | 1.036 | 1.036 | Ground |
| 2330, −3935 | 2.475 | 0.804 | 0.804 | Ground |

- The 2.665 m difference is 2.49 m **inside** the warehouse footprint, at sheet (−6.13,72.58). It is 20.61 m west of the parade limit in [drill.py](../../../../../pipeline/vision/drill.py). Raising it to match the survey would put earth through the assumed store floor. The footprint and floor remain different questions.
- At E 2280 the 2.511 m difference persists without those buildings. The point is 19.89 m outside the warehouse, 5.36 m from the old avenue axis. E 2330 is 5.97 m off that axis. Both fall inside the old 14 m reservation. Repeat after the [street trial](avenue.md). The old road is a candidate cause. A before-and-after change to that road is needed to prove it.

All six 90 m sections give 361 hits each at 0.25 m spacing, with no holes. Of the 2,166 hits, 151 are tiled roof and three ironwork. The model is continuous even where the ground is wrong.

## Where the 85 metres end

[Seven longitudinal strips](parade-levels.csv) use the same section reader in barracks coordinates, at 0.25 m intervals. Between y 16 and 101, x 37.93 gives 341 bare ground hits at +1.028 to +1.048 m. At x 42 the high point reaches +1.788 at y 95.5, only 4.07 m to the side. Keep that rise open near the adjoining house. At x −42 the rise reaches +1.381 at the inland end. The current 0.35 m westward fall needs review. The store and barracks now share the +1.10 m datum, although the comment in the grading code describes a lower store. The picture does not justify extending a flat plane over the whole area.

## A check on the print

X0055 and I0009 refer to one AIAL photograph, 1093 × 800, dated 4 November 1935 in the filename. Do not use the [staged viewpoint](../../../../../pipeline/vision/barracks.py) as the camera of the original. Its author moved it forward by 7.55 m. I fitted [16 marks](parade-camera.csv) on the back wall with the shared `fit_camera`. The picture centre was fixed at (579,387), allowing for the mount.

The fit gives E 2407.55, N −3927.12, Z 10.18 m, bearing 216.27°, down 5.67°, roll 1.28° and focal length 1378.71 pixels. RMS 0.83 px. All 16 survive the outlier test. Formal standard deviations in E, N and Z are 1.19, 1.66 and 0.81 m. Omitting one control moves the plan position by up to 1.45 m. This single facade was itself modelled from this photograph. The [builder's fit](../base-plan.md) is about 6 m away. The count and small residual therefore overstate the precision.

[Six points on the strip of covers](parade-covers.csv), held out and put on +1.04 m with `ray_to_z`, reach y 95.3 on this fit, 96.4 with a free image centre and 93.1 with radial distortion. They do not recover a constant x. The fitted x at the last pick ranges from 33.5 to 36.2 m against 37.93 in the model. The radial trial improves RMS by just 0.02 px and increases maximum omission shift to 4.65 m. Hold the drain's exact position, the last metres and the small changes of level open. In all three fits the two largest discrepancies project right of x 1528. The entire page ends at x 1092.
