# Two clocks appear in one copy of the same photograph

**Hold the court-facing dial for April 1938.** On [O0757, the card catalogued as posted in October 1940](https://www.delcampe.net/en_GB/collectables/stamps/italy/aegean/italia-1940-ocupazione-egeo-lero-cartolina-viaggiata-porto-lago-mercato-coperto-e-torre-littoria-1905010590.html), two clocks can be read. On [X0018, printed p. 46 top](https://www.arredoecitta.it/wp-content/uploads/2017/11/AC-1-2017-pagine-doppie-alta-risoluzione.pdf#page=24), both faces lack visible clocks. The riders, their bicycles, the hedge, figures and the small foliage breaks above the rings coincide. The two prints describe the same instant.

| Detail in O0757 | Card pixel | Corresponding X0018 pixel | Observation |
|---|---:|---:|---|
| Dial on white wall facing the court | 420,296 | 262.5,134.9 | Bare plaster in the periodical |
| Dial on narrow brick end | 221,301 | 81.7,140.2 | Dark masonry with no light marks |
| Slit on the white wall | 462,341 | 301.2,175.5 | Slit survives in both |
| Long window near corner | 366,448 | 215.5,272.7 | Frame and panes survive in both |

These rough centres agree within 2 pixels with A13 and A26 in [the original card measurements](../mercato-cards-codex.csv). The picks still describe what is printed. The [first comparison](../market-shell.md) correctly noted no clear dial on p. 46. We can now exclude the explanation that the two photographs show successive states of the building.

## How to check

Use the full 1625 × 1130 card, including its mount, and the 1047 × 711 image 150 in X0018 PDF page 24. Coordinates start at the top left, right and down. The [reference points](dials.csv) map one way only. They do not count as observations on both prints.

- The library difference hashes disagree in 25 of 64 bits. Different crops defeat the quick duplicate check.
- In greyscale, match local SIFT features from X0018 to O0757, retaining distances under 0.72 of the next match. Exclude every match on the card with x ≤ 550 and y ≤ 450. This leaves both clocks outside the fit. Fit a projective map with a 3 px RANSAC allowance. **259 of 300** matches agree, with median error **0.85 px** at card scale. Of these, 94 lie low at left and 43 low at right on the smaller print, below row 525 and either left of x 420 or right of 640.
- In the disc of radius 48 pixels centred on (420,296) in O0757, 250 of 7,213 pixels are darker than 95 on a 0–255 scale. At the same positions mapped back into X0018 with bilinear interpolation there are none. The printed slit is still sharply dark. The white wall gives the cleaner test. The dark brick is more vulnerable to loss of contrast.

**What this changes.** We do not know which copy was altered or how. A posting date cannot date the fitting of either clock. Keep the south dial's separate evidence and [O0756 on the west](../mercato-cards-28.md) independent. The [model record](../../../../../research/record/objects/market.csv) now sends the east hands and marks to their own unresolved question. No model object has been removed. Seek a dated negative or a different photograph facing the white wall.
