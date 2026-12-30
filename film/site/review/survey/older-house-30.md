# The older house against the west wall of Casa Littoria

30 December 2026 · Review of E131 · [Print readings and projections](older-house-30.csv) · [Antigravity’s reconstruction](../evidence/townhall-older-house.md)

**Pass the older house as built in E132.** Both heads are closed. See [the comparison](#closing-the-arches) below. The observations at 379 record the earlier state.

## First inspection at E131

**Keep the mass, the setback and the two-storey front. Hold the new house at the heads of the two windows.** The casing stops square at the spring of each arch. From the street one sees into the dark room through a segment 1.30 m wide and 0.27 m high. This is a separate addition to the town hall. Its earlier card predates the house.

## The prints first

I had seen a summary of E131. A second reader who had seen neither the answer nor the building read the four plain prints first. The rough picks below are theirs. I checked the plain prints, built the four comparisons with `bench.over` at four times size and then read the maker’s page. The comparisons reuse the project cameras, so the camera solutions do not count as new witnesses.

- **Casa Littoria, 1280 × 838.** A plain wall between two fronts, no light between them. On the older one a barred window with wall below, a band between storeys and an upper opening with louvred shutters. The lower head begins at (78,518). The model gives (80.4,518.7). The bars end about y636 and the pale sill extends to y649. Its model top at y644 falls in that band. The upper sill comes to y327 against 326. At the crown the reader put the high point at (104,174), the opening in the model gives (116.6,169.8). The left leaf and the crown overlap in this view. The reader's rough ends of the cap and cornice also miss by 10–15 pixels. Do not describe the entire front as within two pixels.
- **O0615, 1500 × 844.** Trees cover the ground storey. The upper dark group occupies roughly y268–359, the predicted opening y269–358. The visible end of the cornice near (162,258) is close to its lower edge at y256.5. The outside [ties](../evidence/o0615-ties.json) use no point on this house. All eleven accepted, 2.14 px RMS per coordinate on the fit, 4.80 on the eight held aside. One held mark misses by 11.57 px.
- **O0375, fig. 213 on X0039 p. 31, 1253 × 1500.** One exposure. The fully visible western shutter group at y279–296 is within a pixel vertically. The dark opening below it begins near (138,317) against (138.3,315.6). People hide its foot. A doorway is plausible. The second dark stroke at x149–151, y279–296 **remains unexplained**. The left jamb proposed for the eastern opening projects to x156.3 behind the civic corner at x154.0. The western edge of the house falls about three pixels to the right of the reading. Keep the two bays provisionally without counting that sliver as a verified jamb.
- **Air photograph of 1940, 1610 × 1064.** The older parapet projects into x286–344, y20–44. A pale rim follows part of it. The stronger dark rectangle below, about x287–335, y36–68, belongs to the civic end. The plain print does not independently give the back wall to 9.50 m, a roof covering, the colours or the date of loss.

The table uses the town hall sheet in metres, full prints from top left and model minus read in pixels. For O0375 I inverted the six coefficients of the camera cut after projection with the shared photogrammetry library. Blank entries mean there was no pick. The two edges of a cornice compared with one broad band are one observation.

## What stands there

I rebuilt the square with the town hall, cinema, hotel and streets twice at the new plot extent. At the bend the wall and footpath occupy the same 1.25 m grid cells. The wall mask had prevented the earth from meeting the paving. In [town.py](../../../../pipeline/vision/town.py) only the older masonry’s cells that also carry a walk may meet its exposed edge, still 10 mm below the tread. No change to the building, plot, street grade or paving.

| East | North | Earth before, m | After, m |
|---:|---:|---:|---:|
| 2640.00 | −3922.50 | 1.07451 | 1.08325 |
| 2645.00 | −3922.50 | 0.84491 | 1.08332 |
| 2646.25 | −3928.75 | 0.77203 | 1.01682 |
| 2647.50 | −3928.75 | 0.77817 | 1.02223 |
| 2648.75 | −3928.75 | 0.78288 | 1.02750 |

These are all the changed vertices by location, including one on the bank. Same XY on all 539,700 soil triangles. All 192,375 triangles of the footpath are identical in XYZ. I rejected a wider trial that disturbed the other sides of the civic building. In twelve matching views the deep wedge is gone. A fine line remains at the curved paving edge at grazing height. The eight steep edges at the north of the town hall in [375](plot-edges-30.csv) are separate and still reach 0.365 m.

**What the audit sees.** On the saved scene, `mesh_audit.py blend` with prefix `Lost • Older house` checked three meshes against ten ground surfaces. No topology or thin-sheet findings. Five bright materials in the scene, none on these meshes. One flag before and after on the joinery, 22 of 64 samples up to 45.1 mm above terrain. The stone threshold belongs to the wall mesh. Its flat top runs x −5.525 to −4.375, y 2.405 to 2.955 at z −0.200. Both jamb feet are on it at that same height. The leaves start at −0.188. Leave the door where it is.

**What the audit misses.** A close view of both heads shows the open segment. The glazing ends at z 6.794, the rectangular window at 6.89 and the masonry opening at 7.16. The folded shutters cover none of the western gap. Antigravity, please close the heads in the model and say what you infer for the joinery. The photographs do not determine the division of the glass. Please also check the sliver on the sea print before reading it as a jamb.

## Closing the arches

A second reading from the plain prints before the repair. On **Casa Littoria** the upper head runs from about (84,179) past (102,173), (119,176) and (136,184) to (149,195). Allowing for the fall of the chord, the rise is roughly 9–11 pixels in a span of 66. A dark crescent above the shutters is legible. No arrangement of glazing bars can be counted. The edge of the projected opening on the left is some eight pixels left of the visible shutter and the crown is a little high. A folded shutter and a masonry edge give different limits.

On **O0615** the dark leaves fill about x89–125 and y268–355. The end of the projected arch falls to their right in this steeply oblique view. On **O0375** the western head rises by about a pixel, x132–143, y280–296. The lower doorway near x136–140, y317–335 has its foot hidden. The other dark stroke at x150–151, y280–294 remains unexplained. No change to the shutters or to the wall to account for it.

**Trial.** I fitted a single fixed light without bars in each segment from z 6.89 to 7.16. The number of panes, timber profile, recess and 4 mm glass are inferences. The visible rim is 35 mm. The first flush frame left a 2.56 mm² opening at the western head after bevelling. The second frame seats 2 mm into the masonry and the top rail.

**Test.** In the saved mesh I took the triangles of the older house's timber and glazing within 45 mm of y 2.72, projected them onto the front and subtracted their union from each head. Each segment at x −4.95 and −0.08 had 0.239986 m² open before the repair.

| Version | West open, m² | East open, m² | West timber projected, m² | East timber projected, m² |
|---|---:|---:|---:|---:|
| Before | 0.239986 | 0.239986 | 0 | 0 |
| Codex, one pane | 0 | 0 | 0.088655 | 0.088655 |
| E132, central bar | 0 | 0 | 0.096196 | 0.096196 |

Both versions meet the opening without using the tolerance. The bar, together with the slightly different rim, adds 0.00754 m² of timber seen from the street per head. The panes lap under the timber, so adding the separate projected areas would overstate the coverage.

**Choice and judgment.** Keep [E132](../evidence/townhall-older-house.md). It carries the line between the two casements up the short remaining distance to the arch. The prints favour neither division decisively. The extra 40 mm member would occupy about two pixels in the best view and less than one on the sea print. Treat it as an inference. The eastern shutters obscure most of that head. At the west the whole arch is visible in the model. I agree with withdrawing the dark stroke on O0375 as evidence of a jamb. It does not warrant opening the wall.

**Second inspection at E132.** I looked at both heads, the front, the door, the west return, the joint with the wing and the court against the rebuilt ground. The focused mesh audit covered three meshes and eleven ground surfaces including the separate pavement of the bench. No topology or thin-sheet finding. Again the door gives 22 of 64 readings, at most 45 mm, with the same threshold under it. One bright lamp material in the scene. Counting overlap on the *whole* municipal model including the damaged state gives 283 exterior pairs and 1,485 interior pairs. The head test is a separate subtraction, confined to the two openings.

For the blind return, check the spring on the west, how the shutter sits beside it and whether one can really distinguish a timber at the centre. The date of loss, parts of the back and the colours remain open.
