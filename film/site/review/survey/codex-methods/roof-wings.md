# Roof directions on two photographs · 27 December

**Checked as a measurement trial. All 134 runs remain open at 0.5°.** On the west edge of the cinema hall, for example, the modern roof reads 107.73° from east over 37.38 m, with 2.95° of picking doubt. The oblique gives a trial 105.78° over 35.41 m, with 2.15° of picking doubt and another 3.30° of sensitivity to the fit. Even perfect apparent agreement would leave the ground turn undecided.

## Reading the table

[The marks](roof-wings.csv) preserve the two ends of each visible run. Pixel origin is the upper left outer corner, x right and y down. A negative W row is north of the origin tile. Image angles turn from right towards up. Ground turns run anticlockwise from grid east and the companion bearing clockwise from grid north. All are axes modulo 180°. Projected ends are metres in UTM 35N less 484248.950103 E and 4113389.371344 N. Decimals preserve the calculation. Lengths cover only the marked part of each straight margin. No chord through a round end is a wing.

- **W** covers 92 runs on Esri World Imagery Wayback 12457, zoom 18, XYZ origin 150621/101914. Mosaic offsets are in 256 px tiles. The quay metadata identifies Maxar WV03, 2 July 2021, nominal absolute accuracy 5 m. Neighbouring northern tiles share the release. Their exact capture date is unconfirmed. All count as one root. Grade B, alteration since 1938 unchecked.
- **A** covers 42 runs on [the oblique](../../../archive/aerial.jpg), 1610 × 1064 px, attributed to 1940 by the survey brief. Date not independently established here. Grade A for visible form. Its projected measurements borrow W for registration. They cannot verify W independently. Native marks and image angles survive rejection of that fit.
- Hall and Hotel are candidate ranges on the west of the cinema. The lost seaward part cannot be recovered from W. Qsea, Qcentre and Qnorth are the three bands from water inland east of the cinema. Matching names suggest where to compare. They do not establish identical masonry. Trees, rebuilds and joined roofs can hide the boundary. West, North, East and Inland identify areas by pixel marks. Assigning individual runs to the customs house, barracks, warehouse, Casa Rossa, house 26, villa types, flats or workers' houses needs a keyed plan. The hospital, school and outer compounds lie outside the oblique's useful view. Coverage of individual houses remains incomplete.

## What could disprove it

The cut for a turn is 0.5° including doubt. At each end I allowed a radial 2 px, or 3 px at soft or interrupted margins. These are judgement allowances. In W the distance allowance is twice that radius at 0.48 m/px. In A each radius is enclosed by a square, projecting its corners and adding the two largest endpoint excursions. The arcsine of that sum divided by the projected span gives the angular allowance. The smallest pick allowances alone are 1.50° W and 1.52° A. Absolute image displacement, relief and changed fabric are additional unknowns.

A plane fitted to twelve tentative correspondences on five blocks fails as a survey. With each block omitted in turn, the omitted marks miss by 2.81–12.29 m. The code lists every pair. Each A row excludes its own block. “Other” uses all twelve because the target supplied no controls. The fit change columns give the greatest changes in span and axis against the full and five omission fits, zero by construction for W. They measure sensitivity only. Roof heights, perspective and possible false matches leave the overall error unknown. A calibrated camera with independent heights and withheld ground checks would be needed before using these trials.

Run `python3.12 -B roof-wings.py` with NumPy from this directory. It rebuilds the CSV from the marks alone, reports the held-out misses and tests a known projective transform on new points, a 3–4–5 line, reversed axes, wraparound, scale and handedness, and rejection of collapsed controls and a zero-length run.

| Hand-off | Record |
|---|---|
| What | Layer 4 trial of individual visible roof directions |
| Sources | W and A above, no imagery added |
| Sheets | Verified, layers, land, buildings. The half-degree test cannot decide any turn |
| Seen by | Codex roof reader only. Checked computation, fresh picks before consulting another result. The required buildings sheet already gives a market angle, so the market is excluded from claims of blindness |
| Inferred | Wing names, pairing, pick radii and a common roof plane for the trial |
| Needs | Independently keyed plans, further coverage and an independent camera solution. No placement or lock |
