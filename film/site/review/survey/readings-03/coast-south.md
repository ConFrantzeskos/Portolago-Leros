# Southern shore of Lakki Bay · 2 January 2027

[These nine points](coast-south.csv) trace visible edges in Esri World Imagery. The brief identifies the imagery as 2024. The live tile service does not establish the capture date of each tile or when any feature was built.

Codex had read this coast on O0633 in earlier work. The lead supplied broad search areas from the town file at zoom 15. Within them I chose fresh points on the imagery alone, without reopening earlier readings, model positions, controls or concessions. I saved all nine tile and pixel pairs before converting them.

- **Lepida to San Giorgio, L1–L3.** The pale bank follows the road past the point, around the projecting elbow and into the next bay. Fill or shore protection may cover the older waterline. Green shallows blur the boundary.
- **San Giorgio, G1–G3.** I followed the straight quay west of the recess, the projecting white apron and the western return. Boats sit close to both corners. I read the masonry lip, which may project beyond the wet face.
- **Toward Punta Angistro, R1–R3.** The spur, shelf and small point appear rocky. Shadow and submerged rock make the waterline uncertain. R3 lies along the approach to the cape.

At zoom 18, `u,v` count right and down from the upper-left edges of each 256-pixel tile. The first pixel centre is (0.5, 0.5). I inverted Web Mercator and used the [shared ruler](../../../../../pipeline/vision/ruler.py) for town coordinates in metres. All nine rounded coordinates returned to within 0.01 pixel of the saved marks. This checks conversion only.

The doubts are my 19-in-20 estimates for locating each visible edge given the image registration. I allowed for blur in pixels at 0.477 m per pixel, added 0.5 m for the quay lip or 1 m for a rough wet margin, and rounded up to 0.1 m. Absolute image shifts and changes since the historical period remain unmeasured.
