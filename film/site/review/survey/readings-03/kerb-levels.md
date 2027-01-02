# The kerbs of 1940 at each street's own height · the builder, 2 January 2027

**Most of what looked like a miss was the slope of the town.** [Codex's 48 marks](kerbs.md) on the air photograph of 1940 had been laid on one level plane at 1.20 m, as his page says. The streets rise inland to 2.6 m, and that picture looks down at 29 degrees, so a mark half a metre too low lands nearly a metre off. Same pixels, same camera, and the height of the pavement at each place from [canon/land.toml](../../../../../pipeline/vision/canon/land.toml), which comes from the written levels of 1934 and the feet of the houses and from no kerb.

| Run | Street's level, m | Worst mark at 1.20 m | Worst mark at the street's level |
|---|---:|---:|---:|
| planted_island | 2.30–2.61 | 1.77 | **0.27** |
| north_street_west | 1.87–1.93 | 0.85 | **0.27** |
| side_street_north | 1.77–2.28 | 1.52 | **0.43** |
| lower_shops | 1.08–1.42 | 0.47 | 0.49 |
| upper_shops | 1.36–1.99 | 0.33 | 0.52 |
| side_street_south | 1.62–1.78 | 1.10 | **0.54** |
| north_street | 1.99–2.64 | 1.11 | **0.58** |
| north_block | 1.82–2.48 | 1.20 | **0.59** |
| customs_sea | 1.27–1.28 | 0.89 | 0.95 |
| hotel_and_cinema | 1.44–1.46 | 0.68 | 1.16 |
| customs_north | 1.40–1.43 | 0.98 | 1.25 |
| market | 1.22–1.86 | 0.99 | 1.78 |
| post_office | 0.97–1.02 | 1.16 | 1.29 |

Metres across the street, every mark [in the table](kerb-levels.csv), excluding the hotel's side and the apron at post office 13B. [Follow-up with a second reader and other photographs](kerb-edges.md). The pixels give back his own coordinates to a centimetre at 1.20 m.

**It got better where the ground is high and a little worse where it's low.** Nothing was tuned: six runs fall to between 0.27 and 0.59, and five get worse.

**What it doesn't prove.** Our lines were traced on this same picture, at these same heights ([27 December](../photo-1940.md)). So this shows that two people see the same kerb in it, and no more. How truly the picture lies on the ground rests on its camera, and that was fitted on the shops, the hotel, the cinema and the sea wall.

**Revisited in the [second look](kerb-edges.md).** The first questions concerned the market's two eastern marks (−0.76 and −1.78), the post office's last mark on the square (2.84), and the two on customs_north, which both miss to the same side.

[How it was worked out](kerb_levels.py) · [Codex's replay, the corrected ring at 8B and the four places revisited](kerb-replay.md)
