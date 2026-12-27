# I.N.C.I.S. sewer and enclosure plans, blind reading

**Found, grade C for the drawn marks.** Neither reproduction identifies its zero. I see no stated sea level, tide, benchmark description or common reference between the two drawings. Positive numbers alone cannot locate a floor above the sea. The sheets describe proposed work. They do not establish execution or a present height. Leave east, north and up unset.

## Sources and results

**R51.** Eleni Raspollini, [Politecnico di Torino thesis, 2020](https://webthesis.biblio.polito.it/16504/), PDF page 44, printed page 86, figure 51, captioned 1:200. Object 527 is the 952 × 748 embedded raster, first output from Poppler `pdfimages -f 44 -l 44 -png`. The plan reads *Gruppo Case Ufficiali — Recinzione e Fognatura*. The right edge cuts through a second sewer callout. The supplied identification as sheet 28 cannot be confirmed from this crop. PDF pages 45 and 46 have the petty officers' contemporary location image and house plans, without the corresponding sewer plan.

| Officers' plan | Circle centre x, y | Interior label read beside P.Pav. | Reading caveat |
|---|---|---|---|
| Tipo A¹ | 127, 341 | +5.38 | Clear at enlargement |
| Tipo B | 366, 358 | +4.70 | Clear at enlargement |
| Tipo B¹ | 732, 357 | +3.[2]9 | Tenths may be 1. The circle touches the leading digit. |
| Tipo A | 452, 586 | +4.[2]9 | Turn clockwise. The tenths resemble the 2 at 601, 221 more than the 3 at 246, 215. |

The interior abbreviation appears to refer to floor level. That interpretation comes from its recurring position inside every outline. Outside circles include +4.00 and +3.60 at B's two lower step approaches, and +2.69 and +2.22 near B¹'s rounded ends. The drawing does not clearly distinguish existing from proposed surfaces. At 541, 448 the open circle on the dashed line has *fondo fogn.* +1.28, a sewer invert. Diameter symbols mark 0.50 and 0.30. These are different quantities from the surface marks.

**A25.** AIAL, [exhibition photograph 25](https://www.aial.gr/wp-content/uploads/2023/03/mostra_razion.-25.jpg), [gallery](https://www.aial.gr/razionalismogallery2/), native 815 × 600. The top right of the drawing carries **29**. The title names the petty officers, enclosure, drainage and external plumbing, with *Prop. b.* and *Scala 1:200*. Six houses appear. The CSV identifies them by their positions on the image to avoid depending on small superscript type numbers.

I could not read any complete floor value on 29 confidently. Several numbers merge with a circle and the heavy wall. The four exterior strip marks below the row of three houses look like +5.3[9], +4.09, +4.[4]9 and +4.0[7] from left to right. All four require confirmation. The words *fondo fognatura* accompany several numbers, including a possible +1.9[9] by the right junction, where +1.90 remains possible. The main line has diameter digits 100. A decimal point between the 1 and first 0 cannot be resolved. I have left the string as seen.

## Reading the CSV

- Each x, y locates a symbol centre in native pixels from the top left, x right and y down. Where the row describes text alone it locates that text. Allow about 3 pixels for a symbol and 8 for a text centre. These are finding aids. No perspective or map conversion was performed. The PDF page stretches R51 differently on each axis.
- `floor` indicates the interior P.Pav. mark. `floor candidate` indicates a similar interior mark without a confidently readable abbreviation. `exterior` and `strip` describe location inside a plot or on the strip between street outlines. Neither specifies kerb top, road crown or natural soil. A circle identifies the value but need not be a surveyed point at its precise centre.
- Decimals use dots regardless of the drawn separator. Brackets enclose tentative digits. A question mark is unresolved. A caret introduces a raised glyph, preserved without assigning it a decimal place. A tentative reading remains uncertain even if no digit can be singled out. Errors could include a full unit or more. The drawings supply no bound on absolute error above sea level.
- I read the marks visually at native size and enlarged in whole pixels, rotated tilted labels, and compared strokes using a second interpolated view. No OCR, generative restoration, other survey or numerical interpolation was used. The image viewer crop was tested on a known 16 × 8 intensity ramp. A crop at 7, 3 returned 55 and 56, each repeated three times in each direction at 3×. Poppler and native image metadata agreed on dimensions. Repeated views of one drawing are one source.
- A better scan showing a different stroke overturns any tentative numeral. A benchmark note or independently tied level is needed for the datum. The drawings cannot test each other's zero from the marks I can see.
