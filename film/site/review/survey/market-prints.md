# Mercato · which pier would we move?

**Hold the corner.** In the south-east view a 26 cm shift can appear to cure the discrepancy. Change only where the photographer stood, using the tower, and the same move puts the middle shaft as far to the right of its mark as it is now to the left. There is a larger problem in matching this print to the camera. [One list for the builder](market-shell.md).

## Which photograph

- **NE** · [Market print](../../archive/market-1936.jpg), 1217 × 913. Captions differ by a year, 1935 or 1936. The [register](../../../../pipeline/vision/canon/photographs.md) says west. The eye recovered from [print-1936](../../../../pipeline/vision/moves.py) is at local (+67.817, +26.331, 2.040), looking across the east front from the north-east. The [builder's account](../../../../pipeline/vision/fronts.py) agrees. Check whether the register meant another print.
- **SE** · [Arredo & Città 1/2017, p. 46](https://www.arredoecitta.it/wp-content/uploads/2017/11/AC-1-2017-pagine-doppie-alta-risoluzione.pdf#page=24), image object 150, 1047 × 711. [Archive credits](https://www.arredoecitta.it/wp-content/uploads/2017/11/AC-1-2017-pagine-doppie-alta-risoluzione.pdf#page=68). The saved south-east camera is at (+47.160, −25.720, 1.304) with a 47 mm lens. It supplies a wide view. The exact exposure and crop relative to Pellicciari p. 108 remain unproved. The second south-east witness cited in the code is AIAL’s *Leros, Battle 80*, taken after work began opposite. I have no matched marks from that view. Do not count three independent checks.
- Two readers each marked a print before seeing the projections, then inspected the lines at native size. I made the projections. Dates and the survival of each detail into 1938 remain open. These photographs already informed construction. Neither supplies independent street control. Three lateral marks and two vertical readings per print share features. They fall short of four securely identified independent checkpoints per camera.

## What the readers found

Pixel coordinates run right and down. Residuals are predicted minus read. Metres here are **equivalents in the image plane** at the depth of the model point. A metre on the ground can project to much less. The number after N or S runs from zero along each line of round piers in the [table](codex-methods/market-prints.csv), including the half piers. The broad rectangular pier is omitted.

| NE detail | Print | Saved camera, px / m | Aligned on roof alone, px / m |
| --- | --- | --- | --- |
| N1 axis at y640 | x753 ±2 | −1.05 / −0.021 | −4.91 / −0.100 |
| Edge of pale panel beside dark opening at y645 | x816 ±1 | −1.55 / −0.031 | −5.87 / −0.119 |
| N2 axis at y645 | x890.5 ±1.5 | +0.69 / +0.014 | −4.05 / −0.081 |
| N1 opening head | y591 ±2 | −11.59 / −0.234 | −3.84 / −0.078 |
| N2 opening head | y594 ±2 | −15.29 / −0.304 | −3.88 / −0.078 |

**Keep the split opening.** The reader confirmed two shafts with a panel edge between them. The pale panels start about 37 px below the top of the recess. The recess can hide the shaft end. People obscure the feet. The first comparison supports the lateral arrangement exceptionally well. Aligning the roof improves the heights and spoils that lateral agreement. Do not shorten the shafts. As a check on projection only, the earlier page render places N2 near x891 at print scale.

| SE candidate | Print | Aligned on roof alone, px / m | Tower trial, px / m |
| --- | --- | --- | --- |
| S2 at y545 | x293 ±1.5 | −73.09 / −1.325 | −36.27 / −0.652 |
| S3 at y550 | x473 ±1.5 | −79.55 / −1.397 | −37.32 / −0.652 |
| S4 at y618 | x602.5 ±2 | −64.82 / −1.192 | −26.86 / −0.492 |
| S3 foot | y638 ±2 | −2.65 / −0.047 | −2.62 / −0.046 |
| S4 foot | y634 ±2 | −3.21 / −0.059 | −3.36 / −0.062 |

**All three sideways misses exceed three times the allowance.** The coherent error across the row and its sensitivity to camera position put the print match, viewpoint and bay identities in doubt. S3 is the clearest shaft. Only S4’s foot is good, beside a dark opening starting near x612. S2 could be joinery. Strips near x140, 204 and 252 make the absolute count uncertain. Neither fit is adequate to translate the frontage.

## The controlled change

I reused both level cameras, applying the difference between the camera sheet and the market coordinates once. The saved NE print has a native crop. The SE wide view misses the six extremities of the three circular roof lips by 117.54 px RMS in this scan. I aligned those six extremities with a single scale, turn and translation, with no frontage marks. In SE the scale is 1.3769 and roll −0.50°, leaving 1.88 px RMS. NE changes by a factor of 0.9943 and +1.51°, from 10.11 to 3.06 px RMS. These are fitted points.

After seeing the misses I tested one other variable. Orbit eye and aim about the ring together, holding lens, radius, level, height and print alignment. The circles conceal this change. Two opposite corners of the tower coping, the slit and long window give −2.092° in SE, from −2.39° to −1.56° omitting one at a time. The SW corner alone missed horizontally by +25.5 px (+0.89 m) before this, in the opposite direction to the row. Its miss falls to +7.3 px. This trial measures sensitivity only.

- Measured gaps between the SE axes are 180 and 129.5 px. The roof fit gives 173.55 and 144.23. The tower trial gives 178.95 and 139.96.
- Transfer the middle axis’s fraction of the outer span to the observed span. Its relative miss goes from −10.97 px (−0.193 m) to −6.33 px (−0.111 m). Leaving one tower mark out gives −0.099 to −0.131 m. The three reading allowances alone can change the trial by 3.28 px (0.057 m). The 0.10 m limit lies inside the uncertainty.
- In the calculation only, advance S3 by 0.26 m along the 2.3142 m radius and its tangent, towards S4. Its relative miss becomes +2.06 px with the roof fit and +6.30 px with the tower trial. Reverse the move and the trial gives −19.63 px. Advancing S2 instead moves its projected axis just 4.98 px and leaves S3 at −8.49 px. The earlier account names a corner column without a point key. **Ask for its exact survey station, corresponding photo mark, crop and AIAL comparison before moving either.**

## Replay

Run `python3.12 -B film/site/review/survey/codex-methods/market-prints.py` with NumPy and SciPy. It tests a known rotation and scale, collapsed controls, planted shifts and the vertical projection. It uses the saved table and [camera sheet](../../../../pipeline/vision/moves.py) of this review. To check the table, first measure the saved town with [market-parts.py](codex-methods/market-parts.py), then run [the print reader](codex-methods/market-prints.py) with `--measure` and compare its local CSV to the tracked one.

For local inspection use `pdfimages -f 24 -l 24 -png issue.pdf work/mercato-prints/neri` in an existing working folder and run the reader with `--overlay`. It checks both file hashes and writes NE.html and SE.html in work/market-edges. Toggle the camera, alignment and reader marks over the original. The fine grey lines show measured axes, circles and selected edges through obstructions. A full bare shell overlay and an independent camera test remain due.
