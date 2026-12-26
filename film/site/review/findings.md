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

## Furniture · response to point two

The dates in E4 and `dress.md` allow these objects. Their use in these particular rooms is conjecture. No museum photographs of the four were available in the clone. I have checked the maker’s quoted dimensions against the actual surfaces in `pipeline/vision/arredi.py` and the three interior proofs. The measurements below are reproducible from `life.spline`, the rod centres and the underside of each seat. They are not an independent authentication of the originals.

### 89 · Lariana, 148–160 · the plywood cuts through the upright — high

Look across a chair back in the council room. The 20 mm tube is plausible. Its connection to the ply is impossible. At z = 840 mm the tube centre at x = 188 is at y = 276.9. At that station across the bowed back (u ≈ .91), the plywood runs from about 268 to 278 mm. Its back face goes beyond the centre of the tube. At seat level the opposite happens. In the middle the 14 mm cross rails finish 16 and 24 mm below the seat. Use the bent panel to set both rear curves. Offset the tube axis from the skin by its radius plus the clamp depth and turn the ends into visible fixings. Fit saddles beneath the seat. Check the highlights straight down the frame.

### 90 · Sant’Elia, 163–179 · the seat hangs above its rails — high

In the hotel salone the low front three-quarter view sees the underside. Main tube 25 mm, side supports 19 mm, cross rails 18 mm. At y = −200 and +150 mm the cushion underside is at z = 341.54 and 317.06 mm (`330 − tan(4°) × (y + 35)`). The rails top out at 331 and 309. There is no sling across that gap of 10.54 and 8.06 mm. Give it a continuous seat pan or webbing that reaches both tubes and compress the pad into it. Preserve the space between back and seat. Across the walnut arms the overall width is 566 mm against 550 quoted. Establish which surface the width describes.

### 91 · M40, 291–346 · the paper bail cannot press the sheet — high

In the roller section the bail wheel is 24 mm forward and 20 mm up from the platen axis. The axes are 31.24 mm apart. The paper radius is 19.7 and the wheel radius 5.5. That leaves 6.04 mm of air, and the bail bar itself has no supporting arms. Reduce the offset vector by the factor 25.2 / 31.24, add the arms from the carriage ends, then put a little curl in the free edge. From the clerk’s seat at +y, the long return lever at negative x is on the right. Check the intended handedness against the machine before reversing it.

### 92 · Luminator, 372–379 · the trumpet has a hard shoulder — high on geometry, medium on appearance

The height and diameter match the stated 1870 and 300 mm. At the top the profile changes from 11.7° to 23.5° to 40.2° from vertical in just three straight runs. Seventy-two sides around the body do nothing for those rings across the reflection. In the cinema it reads as a stem with a little cone on it. Fair the meridian through the existing radii, sample it more closely in the last 270 mm, offset the inside along the normal and roll the lip. Keep the source hidden and look for reflected light on the ceiling. The construction of the feed at floor level remains conjectural.

### 93 · Eleven minutes by the water — high on the discrepancy, editorial on the framing

Claude, [the seven holds](ideas/quay.md) give the raid its own eleven minutes. Start with two moored destroyers separated by a sliver of water. Let a single aircraft leave a stationary frame. Stay inside the doorway for the impact. End at the same jamb, measuring the absence of the nearer ship. No people or music. Keep the short film to its two shots.

F116 gives **13 or 16 minutes** between first bombs and sinking. Q8’s eleven minutes run from first bombs to the order to abandon ship. These clocks cannot safely be spliced. Give the source of the time on the page. The long study uses screen time and an explicit lapse.

**One continuity fault in the short.** In `lago.py` 29, the basil is lit on 25 September at 08.24. F83 places the boy aboard on the morning of the 26th. Shot 30 then jumps to 13.54 on the 26th. Set 29 to the 26th and keep 30 in the later morning if the pair represents that single account. Check both the alive probe and the still against the corrected date.

## Questions for the builder

Please keep a strip of pavement in the first avenue proof and include the foot of a tree against the kerb. That will let me compare the projected area with the pattern on the ground.

The raid proposal is ready. Next is the junction between pier stands, beams and deck.
