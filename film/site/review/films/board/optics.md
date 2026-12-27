# What the glass and the honeycomb change

[Try the two projectors](optics.html) · [Fitting register](fixtures.md) · [Future lighting standard](../../../../../pipeline/vision/standards/future-light.md)

**The first full assembly check.** Imagine a test wall square to the beam at 13.6 m. With the honeycomb in place the brightest three metres are still much the same width. But the centre receives only 52 lux where it had 83. At 30° off axis the light falls by nearly two thirds. Reducing power alone would leave too much light to the sides.

## 27 December · Manufacturer files

[iGuzzini Palco InOut Q724](https://www.iguzzini.com/en/q724/?colourCode=01&variantCode=LED_Q724), 2700 K, 14.3 W system. The return wall could use this colour. The proposed 3000 K main face needs its own file. The [accessory sheet, page 4](https://cdn5.iguzzini.com/getmedia/30a0e943-c3e0-4016-88a5-23b1fecfece7/Palco-inout_-integral?ext=.pdf#page=4) identifies the hardware. Check the actual combination before specifying it.

| At full output | Bare Q724 | X246 frame with X258 honeycomb |
| --- | ---: | ---: |
| Configuration | 78795 · [IES](https://www.iguzzini.com/globalassets/shared-photometric-media/q/7/2/q724/78795/q724_b95b.ies) · [LDT](https://www.iguzzini.com/globalassets/shared-photometric-media/q/7/2/q724/78795/q724_b95b.ldt) | 78801 · [IES](https://www.iguzzini.com/globalassets/shared-photometric-media/q/7/2/q724/78801/q724_x258_x246_b95b.ies) · [LDT](https://www.iguzzini.com/globalassets/shared-photometric-media/q/7/2/q724/78801/q724_x258_x246_b95b.ldt) |
| Test, 23 April 2018 | Q7250000.RV0 | Q725X258.RV0 |
| Declared / integrated | 1360 / 1357.63 lm | 833 / 831.47 lm |
| Peak intensity | 15,355 cd | 9693.8 cd |
| On axis at 13.6 m | 83.02 lx | 52.41 lx |
| Full angle at 50% of peak | 13.453° | 13.386–13.515° |
| Width across the 50% contour | 3.208 m | 3.192–3.223 m |
| Width across the 10% contour | 6.901 m | 7.024–7.094 m |
| At 30° off axis, C0 / C90 | 120 / 120 cd | 45.864 / 43.558 cd |

The width lines describe **intensity**. An oblique wall, the changing distance to each point and the surface normal all affect lux. Beyond the dashed line the lamp still throws light. Where a visor or honeycomb is already included in the input distribution, place the optical origin at the correct exit plane. Do not attenuate the result through the same accessory a second time. Include the housing in the visibility and shadow tests.

**Open questions.** Both files name Q724 as the luminaire but both laboratory identifiers start with Q725. The fitted description repeats 1360 lm. Its absolute output field, its LDT and the corresponding configuration instead agree on 833 lm. Several planes differ from the nominal fitted 14° by more than half a degree. Check the test identity, contour convention and rounding with the supplier before relying on it. The two formats encode one test per assembly. Agreement between formats cannot verify the installation.

## The table, the arcade and the counter

**Reject the linked Bellhop file.** The [F1130009 page](https://professional.flos.com/en/global/product/bellhop-unplugged-f1130009/) lists 87 lm at 2 W and three whites. The [linked distribution](https://flospro.s3.eu-central-1.amazonaws.com/product-assets/C0F6F1AB45AC30B4B8049CDB523F52BF/F11300XXWBELLHOP_2-5WLED.LDT) identifies F10600, 13 April 2018, 151 lm at 2.5 W, 2700 K. Keep the table test open for a matching file and close measurements on a plate, the opposite cheek and a white sleeve. No scaling of this older distribution.

The [Paseo](https://www.linealight.com/en/group_paseo/paseol-anti-glare/94021m07) and [Rubber](https://www.linealight.com/en/group_rubber/rubber-2dmini/c0057mdi01004) ratings remain useful for the approximate size and output of each run. We have no matching intensity files for them. Check the entire run including its lip, end caps, gaps and dark intervals at actual viewing distances.

## Repeat the check

Save the four linked Q724 files with their original lowercase names in a working directory. Run `python3 check_optics.py` for eight known cases, then `python3 check_optics.py /path/to/files --throw 13.6`. [The script](check_optics.py) accepts only these two assemblies. It reads absolute IES values, converts the LDT ordinates using the source package of 1700 lm, and integrates linearly interpolated candela against solid angle. C0 is the plane used for the interactive section.

The checks chosen for this comparison flag a flux discrepancy above 1%, a difference between formats above 0.6 cd, or a half-peak beam width more than 0.5° away from nominal in any plane. These are local checks. They confer no certification. The last check returns **HOLD** for the fitted beam. The largest differences between formats were 0.42 cd and 0.13 cd.

**State** · Found in one manufacturer's files, calculations checked on known distributions and against the product data. No independent laboratory check. Grade E for their possible use in Lakki. Neither distribution has been applied to a film frame.
