# Casa del Balilla · The two windows on the curve

29 December 2026 · proposal for the shell · [sources and dates](../evidence/balilla-sources.md) · [positions of the walls](balilla-planes-29.md)

From the balcony the left window of the round room is 38 pixels wide and the right one 48. Between them lie 44 pixels of solid wall. Walk back to where the postcard was taken and the three spans read 42½, 47½ and 48. A narrow raised strip divides the wall. A short band over the windows and the sill below stop together, about 40 pixels before the top coping ends. Both photographs show this. The single sweep of glazing in the model loses the solid middle.

## Readings

[Curve](balilla-round-29.csv) · [Wing from the air](balilla-air-29.csv) · [Two views from the east](balilla-rear-29.csv) · [Metres on the faces](balilla.csv)

Three readers worked separately on those three groups with no proposed lines. Native pixel centres from the upper left, down positive. Estimated picking errors in pixels. Zero in a section column means the reader chose that column. Different samples of the same line share its blur. On the east prints corners go clockwise from top left. C4 follows successive bends. On the air picture U1–5 and D1–4 follow the top and bottom rows from left to right.

- **A** is the air photograph of about 1940. **N** and **E** are O0626 and O0638, provisionally late 1940s. **R** is O0619, possibly pre-raid. The extent of the 1939 work is unknown. On A, N and E the principal openings and canopy agree in number.
- **S** is W0145 looking along Via Querini, about 1938. **B** is X0038 fig. 202 in the [trial camera](balilla-stand-29.csv). **I** is the postcard X0015, AIAL 18, captioned 1936. B and I are different exposures. B uses the high hall. I uses the hall, the three arch crowns and the middle of the Customs window and bands. Neither can certify the hall. I cannot certify the arches. Its south roof corner misses by 11.1 pixels and the Customs jambs by 6.2 and 4.4. Give I little weight for dimensions. No new camera installed.
- Metres on the Balilla sheet. Along is x increasing south, except on the north face where it is y increasing east, and on the round room where it is arc length from the east tangent round the north end to the west. Up is the bottom of the visible opening above local zero, or the height of the named point. A blank is hidden. H1 ends at the roof in front. Margin estimates the uncertainty of a common position in metres. It is no guarantee for an unseen sill or a weak camera.

## The rim

[Three interpretations](balilla-rim-29.csv) · [Earlier intersections](balilla-intersections-29.csv)

On A the dark patch ends at (442,929) and (565,931). Keep those ends on the outside and the low face comes out at y12.00. Take them on the inside of the coping, 0.55 m back, and the answer is 12.54. The faint turns of the outer edges at (434,934) and (572,937) give **12.67**. The three little window heads, unused for those trials, give **12.69–12.70**. I take y12.69 and height 5.21. Without A the two lower views alone give 13.44 and 5.39. Both see the face at much the same angle.

W1 with open leaves measures 2.31 m across on A. Between the jambs N gives 1.17, E 1.09 at the head. Two open leaves show clearly in E. D1 stands over the stair. Three small high lights follow. Beneath the windows four low rectangles reach almost to the ground. The last looks pale in both N and E. Its filling is uncertain. At W4 the centre falls at x10.92 on A, 11.57 on N, 11.10 on E. Most of the difference is common to the row. Moving each light to fit one print would spoil the others.

[Canopy and stair](balilla-canopy-29.csv). Two free posts, 5.05 m apart under a thin slab. A return post stands clear in E. The postcard carries its second pier at x158, near y7.7 on the building. P1 and P2 in the table give the tops and visible feet separately. Their feet fall 0.6–0.7 m behind the tops in the joint solution. Shade masks the bottoms. Keep the posts upright. The stair rises to the right. Six bright strips in N, seven dark marks including the landing edge in E. The slope in A has two edges. The table tests the darker one, whose lower end misses by 7.6 pixels on A. The exact tread count and landing depth remain open. No solid guard above the flight shows on N or E.

## The round room and porch

[Omit one view](balilla-curve-29.csv). Test both rim extrema in A and the straight edges at (705,818) and (710,849). Fit the visible outer lip in B and I at the observed columns, with their left and right tips. Use 2, 1.5 and 5 native pixels respectively as working scales. The radius stays between 2.41 and 2.51 m in pairs. Height is weaker. A alone puts the top at 5.39 against 5.74 in B. Use 5.73 for the first build. Intersect the new rays at the masonry cuts with the nearer side of the cylinder. Choosing the inset would lose another 4–5½ pixels in width. The two windows centre about 2.49 m apart along the curve.

The front base reads 1.38 m in S, 1.46 in I and 1.69 in B. The foot below it in B appears some 0.5–0.6 m above the walk. Give the direct view and postcard more weight. Try 1.45. A rectangular frame stands back under the first arch, its top about 5.18. Two separate arched doors stand behind the other two. X0003 p. 223 right, G0113, shows the side arch and **two** openings one above the other on the south flank. On the original 375 × 257 embedded picture the dark strips are near x341–345 and y52–78, 97–121. That print establishes a separation. It provides little width. The dark patch near the west corner does not yield readable lettering.

## Repeat before building

Run [balilla_openings_29.py](codex-methods/balilla_openings_29.py) from the root with a work folder and optionally `--look`. Keep X0015.jpg in Codex beside the Builder print folder. I inspected the seven bench proposals and five unrolled sheets. Proposed lines include hidden edges. Use the built shell for visibility. The local numerical library again raised warnings on the large array products. Checked all 2,956,458 projected samples in batches over 50 against component products and sums, positive depths, finite results, maximum difference zero. The four tables repeated byte for byte.
