# Four directions before comparison · 2 January 2027

**None of the four long edges resolves a turn of two degrees.** We saw eaves. At this scale neither exposure separates the base of the long wall from its shadow. A turn of 2° displaces the opposite end of a 20-pixel run by only 0.70 pixel.

| Palazzina | 2024 grid direction | Straight portion | 2021 grid direction | Main risk |
|---|---:|---:|---:|---|
| 06 | 76.02° ±4.5° | 11.24 m | 77.64° ±10.01° | An offset at the white end changes the longer fit by 3.61°. |
| 07 | 78.69° ±4.2° | 9.67 m | 77.64° ±11.27° | The shadow bends before the north end. |
| 08 | 102.73° ±3.7° | 10.70 m | 106.02° ±12.49° | Two straight portions are offset near the head. |
| 09 | 115.10° ±9.4° | 4.72 m | 107.26° ±25.11° | Only nine rows between endpoints. Exclude from the fit. |

Angles increase counterclockwise from grid east, modulo 180°. The two decimals help reproduce the conversion. The limits reflect repeatability on an apparent straight. Overhang and roof changes are additional risks. The shorter north rim of 09 gives 29.94° in 2024 and 25.61° in 2021. Adding 90° would assume a square return.

## 2024 · GeoEye

[Long edges and sensitivity runs](long24.csv) · [Native peaks](long24-picks.csv) · [Earlier procedure](turns.md#repeat-the-reading)

Use [X0410 and X0411](../../../../../research/catalogue/codex.csv), Esri zoom 18, column 150627. The origin is the top left of row 101912. Negative v extends into row 101911. Pixel centres have a half offset. X0340 covers this location. A zoom 19 check returned a no-data tile. No finer image was used.

Take the western boundary of the longest visibly unbroken light run. For the long and extended checks visit each integer row from v0 through v1. For the short edge visit columns u0 through u1. Interpolate the search centre at each half pixel. On 8-bit luminance take the largest positive first difference within the listed radius meeting the threshold. Locate the maximum between pixels by fitting a parabola to that peak and its two neighbours. The slope is the median of pair slopes and the intercept the median residual. Project the fitted endpoints through the [shared ruler](../../../../../pipeline/vision/ruler.py).

Compare three disjoint samples by integer index modulo three, then remove each fifth of the ordered samples in turn. Take the largest angular departure, add the effect of shifting the ends oppositely by half the listed drift along either pixel axis and add 0.2° for the image. Round up to 0.1°. The 194 returned samples include repeat windows. No extra witness arises from those windows.

## 2021 · WorldView

[Original endpoints and directions](long21.csv) · [Intensity transitions](long21-transitions.csv) · [Check in image coordinates](long21-fit.csv)

X0367 and X0373 are the corresponding tiles from Wayback 12457. The second reader froze the endpoints by eye, then tested the same pixels by gradient. The two equal rounded manual vectors for 06 and 07 separate on that check. The angular sensitivity is the arcsine of twice the endpoint allowance divided by line length. These pixel allowances are judgements. Neither set is a calibrated confidence interval.

## Order

I knew the builder reported a 1.5° to 2.2° discrepancy across the group and had seen the earlier eave pixels. The 2021 reader knew the sites from the locator search and had seen the short end of 09. I recorded my 2024 result before looking at the 2021 return. Neither of us opened the new angles, roof comparison or offers. [The first return](https://github.com/ConFrantzeskos/Portolago-Leros/issues/1#issuecomment-8301332849) precedes comparison. The original 2021 coordinates are the first twelve columns of long21.csv. With an LF after each line their SHA-256 is `19c38424b5bbabed926c1a15583a9dec1c3f925a054cdde44666c74d18903ba6`.
