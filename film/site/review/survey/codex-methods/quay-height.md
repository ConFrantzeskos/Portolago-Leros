# How far above the water was the quay?

**Not known.** One period view gives a possible drop of 12 or 24 pixels beside a figure about 15 pixels tall. The two readings refer to different edges of one dark band in the same photograph. Neither identifies the waterline securely. Even the narrower interval below cannot decide a 0.5 m tolerance. Keep the height field empty.

## What the photographs show

1. **Parade.** General State Archives, Leros, reproduced by [Hughes and Issaias, p. 1249, upper photograph](https://researchonline.rca.ac.uk/5784/1/Rationalising%20violence%20%20Leros.pdf#page=12). The parade caption and text identify this as fig. 7, undated, during Italian rule. The 1936 caption describes the other picture. In the upper left, beyond the crowd, a dark figure stands between two railing piers in projection. Its head merges with the door behind it and its feet approach the rail. I followed the base of the piers to the pale strip at x 149. The strip darkens at row 158 and is clear of the dark band by 170. For a reproducible check, the mean greys over x 148–150 at rows 146, 151, 158, 161, 170 and 173 are 154, 215, 106, 52, 135 and 198 on a scale of 255. The jetty on the left and rocks on the right make both the face and its reflection hard to separate. The pier base could also be set back from the outer lip.
2. **Lamp.** [Fondazione Neri, *Arredo & Città* 1/2017, p. 53, lower right](https://www.arredoecitta.it/wp-content/uploads/2017/11/AC-1-2017-pagine-doppie-alta-risoluzione.pdf#page=27), captioned Portolago, 1930s. A person in white stands just right of the round pier. The pier appears half as tall. The camera faces out to sea and the pavement hides the wall face. This is another exposure for the railing only. The original photographer is unknown.
3. **Rejected for height.** The [1940 oblique](https://www.gd15.it/wp-content/uploads/2023/06/80.of_.leros_.battle_opuscolo-ITA.3-1.pdf#page=11), also in the local archive as `aerial.jpg`, shows the jetties and the strip of rock. The view along the wall cannot separate horizontal rock width from vertical drop. In [Kogiopoulos, p. 61](https://www.hippocratesfoundationlibrary.gr/files/books/selides_apo_ti_neoteri_istoria_tis_lerou.pdf#page=61) the photographer is inland of the edge. The unloading scene on p. 153 has no secure match to this stretch of the town quay.

## What a person could tell us

| Exposure and span | Pixels | Fraction of nearby figure, with pick limits | If 1.70 m tall, with scenario limits in metres |
|---|---:|---:|---:|
| Parade, pier base to upper band edge | 12 ± 4 | 0.80 (0.42–1.45) | 1.36 (0.63–2.76) |
| Parade, same base to lower edge | 24 ± 5 | 1.60 (1.00–2.64) | 2.72 (1.50–5.01) |
| Parade, railing pier alone | 11 ± 4 | 0.73 (0.37–1.36) | 1.25 (0.55–2.59) |
| Lamp, railing pier alone | 64 ± 5 | 0.50 (0.44–0.57) | 0.85 (0.66–1.07) |

The figures span 15 ± 4 and 128 ± 6 pixels respectively. I allowed two rows each side of blurred endpoints, three for the diffuse band and the pier foot in the lamp view, four for the shoes there. These are judgement calls. The limits allow all endpoint combinations. The last column assumes the same local scale for both verticals, with 1.50 and 1.90 m as trial alternatives for the standing figure. Those heights are D4 assumptions. The two people need not be of equal stature.

The intervals **only** describe sensitivity to those choices. Unknown depth, posture, the identification of the figure, possible occlusion, tide and the date of the exposure remain outside them. No finite bound on the true height follows. The pier fractions overlap too broadly to calibrate the view. Neither photograph transfers a level to mean sea or to other parts of the quay.

## Repeat the check

Use the embedded JPEGs at original size, counting columns and rows from zero at top left. These commands read the cited PDFs kept outside the public files. The first image is 1217 × 768, the second 936 × 636.

```sh
pdfimages -f 12 -l 12 -j rca.pdf parade
pdfimages -f 27 -l 27 -j neri.pdf lamp
# parade-000.jpg and lamp-002.jpg
python3 quay-height.py
```

The CSV gives the centre column for each feature and the row picks with absolute half widths. The program reports centre, low and high. Before reading the table it must recover a planted 1.35 m drop beside a 1.80 m rod, including the exact endpoint range, after translation and enlargement too. A six-pixel false edge must lie outside the interval. Reversed spans, a vanishing denominator, negative doubt or a missing pick must stop a reading. A first weakened test could mistake reversal for a zero edge, so those probes now run separately. These tests check arithmetic only.

## Handover

- **What** — Layer 2, local freeboard in one exposure. Presence of wall and railing A, fair. Location along the curve A, weak. Height and surface ?, can't tell.
- **Sources** — Parade and lamp above. One possible view of the drop.
- **Sheets** — Verified, layers, land, streets and camera. The conditional range fails to resolve the allowed doubt.
- **Seen by** — Codex, blind, 27 December. Readings found. Arithmetic checked. No second reader.
- **Inferred** — Identity of the small silhouette, possible water edges, pick allowances, equal scale and human heights.
- **Needs** — A side view with an unobscured water contact under a measured vertical, or a survey section with a stated water datum. No level for the model.
