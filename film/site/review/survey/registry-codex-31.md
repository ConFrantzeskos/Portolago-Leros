# Which line is the wall of the G.I.L.?

**Keep the shell where it is.** The register draws the east edge further out at one end. A single width hides that difference. The sheet can send us to a photograph to look for a change of line. It cannot tell us whether we are seeing a wall, a step, an overhang or an error in the drawing.

## Reading before comparison · 31 December 2026

O0746, land registry sheet reproduced by Bonis and Mitta, figure 50, page 54. Date about 1938, unconfirmed. The copy is 861 by 525 pixels. The brief and team thread gave candidate dimensions. I measured independently with the other reading closed. This is one witness. No dimension on the G.I.L. is written in metres on this copy.

### Three cuts across the outline

Pixel coordinates run right and down from the upper left, starting at zero. At the south end the inner west line meets the diagonal return near column 520. The parallel line at 515 runs on beside the street. Choosing it adds more than three metres.

| Cut | Left pixel | Right pixel | Length in pixels | Scaled metres |
|---|---|---|---:|---:|
| Near the top of the main rectangle | 521, 329 | 547, 332 | 26.17 | 16.6 |
| Below the lettering | 521, 344 | 544.5, 347 | 23.69 | 15.0 |
| South return | 520, 351.5 | 543.5, 355.5 | 23.84 | 15.1 |
| Same end carried to the street line, rejected | 515, 351 | 543.5, 355.5 | 28.85 | 18.3 |

The longer west edge from (523,315) to (520,351.5) scales to 23.2 m. The clear run on the east from (547.5,323) to (543.5,355.5) gives 20.7 m. They have different starts. The outline's rough middle is E 2875, N −3905 on the town grid.

One pixel either way on each end changes a length by up to 1.27 m along its axis. Two pixels either way allow 2.53 m. The lettering, broad ink and possible inclusion of a landing matter more than the last decimal. The two parts cannot establish a step of a particular depth.

### How I placed it

The reproduction has no legible scale bar. I used two points apiece on six other buildings from the town at 158df7b. The [twelve points](registry-controls-31.csv) are rounded readings of the outlines. The G.I.L. and all the other houses had no part in the fit. The town supplies the scale, so this exercise cannot independently prove that scale.

One similarity from `pipeline/atlas/align.py`, with the image vertical reversed, gives 0.633383 m per pixel and a turn of −1.649°. For image point (u,v) the equations in metres are

    E =  2543.31608 + 0.63312084 u − 0.01822315 v
    N = −3682.13750 − 0.01822315 u − 0.63312084 v

The root mean square distance to the twelve points is 2.25 m. Leave both points of each building out together and predict them from the other five buildings. The distance rises to 2.58 m, worst 4.77 m at the south end of the school. The scale over those six trials ranges from 0.63187 to 0.63573. No stretching, local shifts or discarded points. A known half-scale quarter turn recovered the test point and detected a planted 2 m error.

### Where to look for older houses

The [78 marks](registry-codex-31.csv) include adjoining units, a clipped outline, the seven named buildings, two crossed marks and shapes that may be boundaries. **They are search positions.** The 16 western, 24 northern, 19 eastern and 12 shop marks have local row numbers. C01 to C07 are the named group. A question mark flags a doubtful transcription. F numbers are marks on this sheet, separate from the film facts. A missing size means that the edge of the page cuts the shape.

The middle is the estimated centre of the enclosing rectangle, rounded to a metre. Long and short sides describe the envelope, including returns. The last decimal records the conversion for checking. Allow several metres, especially away from the six controls. The northern houses and the eastern paths are outside their spread. A boundary or shared number alone cannot prove a building stood or identify its use. Seek corresponding roofs on the air photograph before putting any of these points in layer 4.
