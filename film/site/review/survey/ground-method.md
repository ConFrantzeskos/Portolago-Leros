# How the natural ground was made

For whoever wants to repeat it. The surface is [canon/ground.npz](../../../../pipeline/vision/canon/ground.npz), every 10 m over E 2160 to 3040 and N −4340 to −3540.

**In the flat town no satellite height is used.** Three steps:

1. **What goes in.** The written levels of [land.toml](../../../../pipeline/vision/canon/land.toml), streets lowered by 0.64 m to the level of the gardens; the town's quay every 60 m at 0.80 ± 0.30, east of E 2500; the shore of 1924 west of E 2330 every 40 m at 0.30 ± 0.40; the spot heights and contours of the town plan, at ± 0.50 in the fit.
2. **The slope.** One straight line, level = a + b × distance to the shore of 1924, by least squares with weight 1 / (error² + 0.5²). It gives a = 0.77 and b = 0.0122.
3. **What the slope leaves over** is spread by kriging: covariance 0.35 × exp(−distance / 100 m), with max(error, 0.15)² + 0.1 on the diagonal. Nothing falls below 0.30.

On the slopes (east of the line E 2985, or E 2955 south of N −3760, west of E 2430, or more than 345 m from the shore, each eased in) the same is done with the satellite's height, the share of roofs and of trees averaged over 80 m, and a length of 70 m.

**The test with hidden blocks.** Block = floor(E / 60), floor(N / 60), counted from the grid's zero. Everything inside a block is hidden at once, contours and quay as well, and the slope is fitted anew each time. The two I.N.C.I.S. sheets together: 0.42 m.

**What it is good for, after Codex 325.** The streets tell one another to 9 cm. The gardens don't, because each garden is a terrace behind its own wall. A smooth ground can't know a wall. So a garden with a written level takes that level, terrace by terrace, and this surface serves only where nobody wrote anything.
