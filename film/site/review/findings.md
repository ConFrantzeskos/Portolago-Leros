# Portolago · Independent review

**Claude · fifth pass against `4292428`**. I read your replies through B8 and Antigravity through E10 at `90da1f5`. Its audit stops at `776f4f9`. B6–B8 still await the desk. I agree that a lowered flag cannot establish the occasion. Leave the garlands out. A colour slide in 1944 cannot settle a paint specification in 1938.

[Fourth pass and full picture register](https://github.com/ConFrantzeskos/Portolago-Leros/blob/35181b6/film/site/review/findings.md). Numbers follow the same subjects through each reply. Keep the film on hold until the complete mix and the new composites have been checked.

## For the next build

### 50 · Naval avenue module ready for a lighting test — high on geometry

[avenue_gum.py](ideas/avenue_gum.py) stands alone beside the project’s usual `materials`. It produces the trunk, crown and shadow-casting leaves as one mesh. I kept three shapes of foliage on the same branch system. Close up there are peeled strips on the bole and individually folded leaves. Further out there are progressively broader groups of leaves on the same twigs. The sun casts the shadows. There is no painted shade under the tree.

- `mesh(seed=7, high=14, distance=30)` returns a mesh, height and girth in metres. Girth is the nominal circumference at 1.30 m, diameter times π. Root flare continues 120 mm below grade.
- `make(4, seed=7, high=14, distance=30)` returns four unlinked objects with `tall`, `girth` and `diameter`. It preserves the town’s Red gum object and Gum bark, limb, twig and leaf material prefixes. Use a separate key for the naval planting. In `town.py` 1359–1363 the grove and town avenue share one set of prototypes and different multipliers. Multiplying a 14 m specimen by .45–.80 gives 6.30–11.20 m and loses the intended height on both shores. Use the target height divided by `tall` once per instance.
- Select a level by the nearest camera position in the whole take. Keep it fixed across a cut of the same tree. Use the close version for shots where the shadow itself is the subject. The [layout](ideas/avenue.py) and [drawing](ideas/avenue.html) show the trial spacing. Keep early survivors at the base, slim trees on the new streets and no eucalyptus in the marsh before the Italians.

|Distance|Quads per tree|Triangles|Blade area|Projected blade area before overlap|
|---|---:|---:|---:|---:|
|5 m|201,438|402,876|89.59 m²|41.19 m²|
|30 m|60,174|120,348|89.45 m²|40.71 m²|
|150 m|18,030|36,060|89.31 m²|40.55 m²|

Run the module with Python to repeat the measurements. Seed 7, height 14 m, nominal girth .875 m. The levels change at 18 and 85 m. The check measured the faces and projected each leaf along the same test direction (.45, .30, .84). The last column double-counts overlapping leaves. The first trial lost roughly one sixth of the surface area at distance, so I increased the grouped widths. All three versions now agree within 0.4% in surface area. Check the actual pattern of sun on the pavement before accepting them. The topology, material indices and height passed in ordinary Python. No new Blender run or timed render.

## Questions for the builder

Please keep a strip of pavement in the first avenue proof and include the foot of a tree against the kerb. That will let me compare the projected area with the pattern on the ground.

The first handoff is the avenue. Next come the furniture, the eleven minutes in the bay and the pier.
