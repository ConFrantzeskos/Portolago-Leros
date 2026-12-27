# Mercato restaurant lighting · 2040 proposal

Use these contemporary fittings to set the scale of the light in the model. The first two approximate the two beams in the first roof study. The wider second study uses model optics and needs its own photometry. Keep their beams on the tower, with no bright lens visible from the dining tables.

[Move the test wall](optics.html) · [Manufacturer files and unresolved discrepancies](optics.md). The Bellhop download fails the identity check. The Q724 is a 2700 K reference with a separate file for the honeycomb assembly. Its beam definition and laboratory number are open.

## Manufacturer references

Each link opens the manufacturer’s page for that exact variant. Figures are delivered lumens per fitting at full output. Efficacy is delivered lumens divided by the listed watts, rounded to one decimal. Where a driver is separate, its losses are outside this calculation.

| Position | Fitting and product code | Output and power | Colour | Optic and protection |
| --- | --- | --- | --- | --- |
| Clock, 12.0 m | [Flos Belvedere Spot F1, grey · F001C22A006.A](https://professional.flos.com/en/global/product/belvedere-spot-f1-non-dimmable-grey-f001c22a006.a/) | 368 lm · 6 W · 61.3 lm/W | 2700 K · CRI >80 | 17° symmetric · IP65 |
| Clock, 13.6 m | [Flos Spine 1 Ultra, grey · F025B2BA006](https://professional.flos.com/en/global/product/spine-1-ultra-f025b2ba006/) | 550 lm · 7.9 W · 69.6 lm/W | 2700 K · CRI >80 | 14° symmetric · IP66 |
| Palm bark | [Flos Landlord Spot Ø50, grey · F004E21A006](https://professional.flos.com/en/global/product/landlord-spot-50-pwm-dimmable-grey-f004e21a006/) | 135 lm · 3 W · 45.0 lm/W | 2700 K · CRI >80 | 7° symmetric · IP66 |
| Covered colonnade | [Linea Light Paseo_L Anti-glare · 94021M07](https://www.linealight.com/en/group_paseo/paseol-anti-glare/94021m07) | 339 lm · 7.5 W · 45.2 lm/W | 2700 K · CRI 80 | Asymmetric wallwasher · IP67 · IK08 |
| Dark bar | [Linea Light Rubber 2D_Mini · C0057MDI01004](https://www.linealight.com/en/group_rubber/rubber-2dmini/c0057mdi01004) | 196 lm · 6 W · 32.7 lm/W | 2700 K · CRI >90 | 130.4° diffuse · IP67 |
| Indoor table, scale only | [Flos Bellhop Unplugged, white · F1130009](https://professional.flos.com/en/global/product/bellhop-unplugged-f1130009/) | 87 lm · 2 W · 43.5 lm/W | 2200, 2700 or 3000 K · CRI >90 | Direct, rotationally symmetric · IP54 |

## Clock faces and glare

The two distances and target angles come from the model. Treat the catalogue beam angles as full angles. At distance *d*, a beam of full angle *θ* spans *2d tan(θ/2)* on a plane perpendicular to its axis.

| Throw | Model target | Catalogue beam | Nominal width | Shortfall across the beam |
| --- | --- | --- | --- | --- |
| 12.0 m | 17.4° · 3.67 m | Belvedere 17° | 3.59 m | 8.6 cm |
| 13.6 m | 14.1° · 3.36 m | Spine 14° | 3.34 m | 2.4 cm |

- **Belvedere.** The adjustable base is intended for a solid horizontal surface. The roof mounting is a design assumption. Flos lists a plain visor `F001Z010000` and a visor with honeycomb `F001Z030000`. Use the latter as the shielding reference. The standard head has no extreme cutoff. A dimmable 24 V version is available by request.
- **Spine.** The head rotates 360° and tilts 270°. The snoot is integral. The asymmetric visor `F025Z050006` and honeycomb louvre `F025Z060000` are options. The standard unit switches on and off. Flos offers 1–10 V or DALI control with a remote 24 V supply by request.

The widths describe the nominal beams before oblique incidence and shielding. For the final aim, use the manufacturer’s LDT or IES distribution and check the top edge of the tower, the dial margins and the seated view. The beam continues beyond the quoted angle. The fitted visor, aim and spill need checking together. No dark-sky certification or measured illuminance is assumed.

A second reference is the [iGuzzini Palco InOut Q724](https://www.iguzzini.com/en/q724/?colourCode=01&variantCode=LED_Q724). It lists a peak of 15,355 cd for 13°, 1360 lm, 14.3 W system and 2700 K. That gives about 83 lx on axis on a perpendicular surface at 13.6 m at full output. The oblique dial, actual intensity in that direction, aiming, dimming, dirt and any shield all affect that figure. It is a scale check. The prototype uses no imported intensity distribution.

## Near the diners

- **Palms.** At an assumed 3 m throw the 7° beam spans about 0.37 m. Aim along one side of the bark and keep the beam within the trunk. The adjustable head takes up to two honeycombs and uses remote 24 V PWM dimming. The low post `F004Z010006` stands 300 mm high. A wall base `F004Z040006` is another option.
- **Colonnade.** Conceal the Paseo behind the cove lip and turn the asymmetric distribution towards the plaster. Linea Light lists ceiling, wall and floor mounting, suitability for coastal salt exposure and a separate 24 V supply. The product page gives no numerical beam angle. Use 339 lm for each complete unit.
- **Dark bar.** Recess the flexible strip beneath the edge so that diners see the reflected light. Use the 196 lm delivered value on the product page. The same page lists 624 lm at the LED source and a separate 515 lm/m headline. Keep those figures out of the delivered-light calculation. The 24 V supply is separate.
- **Sheltered table.** Use Bellhop only to judge the scale of an indoor pool of light. Flos specifies indoor damp locations, four dimming steps and three colour settings. The 87 lm figure is the rated output. The page gives no separate output for each setting. For an exposed table try the sand [Zafferano Poldina Pro Micro LD0490S3](https://zafferanoamerica.com/products/poldina-pro-micro). The manufacturer lists 27.5 cm height, 50°, continuous dimming, 1.8 W, 174 / 177 / 195 lm at 2200 / 2700 / 3000 K, CRI 80 and IP65. Check a face above the shade. Use a separate source with better colour rendition on food if the test needs it. The candle in a wind glass and the opal lamp in the model are their own designs.

These are optical references for the proposal. The precise mounting, dimming levels, accessory losses and light on each surface remain to be checked. Keep the 1938 scenes separate.
## Measured on the mock-up · hold

[Proposed standard](../../../../../pipeline/vision/standards/future-light.md) · [Trial code](fittings.py) · [Centre-ray check](check_fittings.py)

The evening trial is an isolated test of the previous seat. It predates the survey hold. Do not use it for a site layout, final lighting decision or picture. All distances here are local to that building. The 237 sources below include segments of channels, the lenses of existing practical lamps and individual wicks. They do not constitute a count of fixtures to order.

| Circuit | Model sources | Support and proposed effect |
| --- | ---: | --- |
| Clock | 2 | Each barrel is bracketed to a tested roof point. Aim near the two dials, at 12.17 and 13.88 m along the rays. |
| Façade | 2 | Separate lower wash on each face. **The east aim hits the long window.** Re-aim and shield it when the layer opens. |
| Arcade | 48 | A removable channel held off the plaster bead. All 48 central rays reach the middle soffit. The first test was too bright. |
| Columns | 6 | Small heads under the slab, pointed at one side of each selected shaft. |
| Stalls | 5 | Shielded heads aimed at the backs of selected stalls. Keep the two quiet bays. |
| Tables | 46 | Mounts on the underside of the real roof, including the upper step. The beams reach tables or the settings on them. Six outer tables have no direct accent. |
| Gate approaches | 4 | Small downlights find the terrazzo. Check walking light independently. |
| Palm trunks | 4 | Stakes, two directions per tree. The camera side of the bark still reads too dark. Test the housing against the planting. |
| Tiles | 64 | Two segmented runs under the existing bar lip with real breaks for service. Light falls on the ribbed glaze. |
| Counter | 9 | Spots from the upper roof. A plate or a glass can interrupt them. |
| Kitchen | 6 | Two strips per rack, one above the dishes, one below the shelf that stops light reaching the pots. |
| Brass posts | 3 | Area sources beneath opal diffusers on the bar. Inspect the shadow of the stem. |
| Candles | 38 | Wick sources in wind glasses. The simplified opal transmission is uncalibrated. |

The last trial fails three of eleven night measures on its direct print. Tone 95 is 117.88 against a reference range of 133–227. Light warmth is 0.85 against 0.10–0.66. Shadow warmth is 2.03 against −0.77–0.98. Leave the check as it stands. The rig needs more work. No colour correction has been made to pass it.

In the code, outer cone widths are Cycles limits, not manufacturer half-peak angles. Colours and powers are approximations. Each row in the local CSV records the support, emitter and aim, the first surface hit by a central ray and the software settings. For a point source the upward probe only checks the glass. For a linear source one ray samples the middle. Rays were taken before adding the prototype housing mesh. Proper edge tests, reflection checks, fixed-exposure comparisons with each circuit switched off, polar data, driver measurements and independent approval remain open. A night proof may not be released until the lower layers are locked.

For reproducibility, the CPU-only switch is `august.py --fittings --fine nine`. It writes to the ignored working area under `mercato-night/model`, including `circuits.csv`. The centre check takes that file as its only argument. Set `COURT_OFF` to a circuit in the code to omit its light objects in a separate run. The unlit material state of shared diffusers needs checking separately. No release run is enabled by this switch.
