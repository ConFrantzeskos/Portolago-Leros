# Thirteen points on the east side of Lakki Bay

**Found, 2 January 2027.** [Thirteen blind picks](coast-east.csv) on Esri World Imagery, grade B, describe the visible edge at the water. I used the [bay chart](../../../archive/bay-chart.jpg) for names only. The town tiles at x150626–150627, y101914 match the archived 2024 images pixel for pixel. I used the same imagery layer throughout. The exposure date of each outlying tile was not independently checked.

- **Town approach, T1–T3.** These original rows keep the Temenia key. They cover the bend on the town side of the ferry berth with the two red vessels. All three edges look built, with rough stones at T1 and T2 and a smooth face at T3.
- **Temenia bight, T4–T6.** Use these three for the bay beyond the ferry berth. T4 is a pale point below the road, with a detached mark in the shallows. T5 is the tip under a round tree on the north side, possibly faced. T6 is the inward bend beside the slipways on the east side towards the marina. The ground there looks levelled.
- **East shore, E1–E3.** Three projecting rock edges south of the marina. At E2 the main rock has two small bright marks just offshore. I kept to the continuous face. E3 lies below the broad bend in the road.
- **Head of Lepida, L1, L4, L2 in shore order.** From the lip before the road fork, the edge passes a small corner south of the short jetty and turns inward to the east corner. L2 may have been faced or filled. L3 marks the start of the long naval frontage. Trees and shallow water obscure part of that spur.

I fixed the zoom 18 tile and pixel addresses before conversion in each pass. The second pass extended coverage with T4–T6 and L4. Pixels run right and down from the tile's northwest **edges**. The [ruler](../../../../../pipeline/vision/ruler.py) returned all thirteen synthetic marks within 0.01 m. Shifting each test mark four pixels moved it at least 1.90 m.

The nineteen-in-twenty estimates apply to reading this image in its own grid. I allowed three pixels on each axis at the sharp face, four or five for stone and broken edges, and six in the shadow. Doubt is the greatest distance to a corner of that box plus 0.01 m, rounded up to tenths. Tide, absolute map offset and the position of an earlier shore remain unknown. No mark establishes when the edge took this form.
