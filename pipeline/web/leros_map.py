"""The small map of Leros on the page: coast, contours, the gun batteries and the places to come.

    python leros_map.py > leros.svg.txt

Prints the drawing for film/site/index.html. The coast is OpenStreetMap's and the heights are Copernicus. The batteries
are read off an Italian map of the island's anti-aircraft defences (its legend speaks of autumn 1943), fitted to this grid by
eleven named hilltops: they miss by 6 to 101 m, 54 m on average. It shows 24, the number the navy's own history gives."""

import json
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "pipeline" / "atlas"))
from grid import utm  # noqa: E402

BATTERIES = {
    "Farinata": (-4030, 831), "Ciano": (1057, 1166), "Lago": (4097, -1491), "Ducci": (-495, -5563), "San Giorgio": (2642, -7413),
    "PL 248": (793, -3504), "PL 113": (4176, -4982), "PL 262": (3143, -7174), "PL 749": (-4407, 3980), "PL 989": (-3823, 2898),
    "PL 888": (-746, 2875), "PL 899": (376, 2992), "PL 906": (-2699, 164), "PL 763": (1656, -857), "PL 211": (1083, -1210),
    "PL 127": (2505, -1805), "PL 690": (2909, -812), "PL 306": (3688, -3361), "PL 508": (539, -3308), "PL 250": (389, -5953),
    "PL 227": (93, -6036), "PL 432": (3884, -5995), "PL 388": (5428, -6755), "PL 281": (5640, -7115)}
# Name, place on the grid, which side the name goes, and the numbers of the entries it stands for
PLACES = [("Agia Marina", 2740, -1080, "r", "1, 7–9"), ("Katsouni", 93, -6036, "l", "2"), ("Lepida", 3162, -5357, "r", "3"), ("Temenia", 3330, -4560, "r", "4, 5"),
          ("Monte Patella", -264, -4513, "l", "6"), ("Merikia", 1506, -4378, "b", "10"), ("San Giorgio", 2295, -5968, "b", "11"), ("Partheni", -1421, 2419, "b", "12")]
X0, Y1, U, WIDE, HIGH = -6300, 5750, 15.0, 853, 1010
WEST, NORTH = 26.75, 37.22


def flat(ring):
    return np.array([((x - X0) / U, (Y1 - y) / U) for x, y in ring])


def path(rings, eps, least):
    d = ""
    for r in rings:
        r = np.asarray(r, np.float32).reshape(-1, 1, 2)
        if cv2.contourArea(r) < least:
            continue
        r = cv2.approxPolyDP(r, eps, True)[:, 0]
        if len(r) > 2:
            d += "M" + " ".join(f"{a:.1f},{b:.1f}".replace(".0", "") for a, b in r) + "Z"
    return d


def main():
    main_isle = json.loads((ROOT / "data/island/osm/leros.geojson").read_text())
    shape = main_isle["features"][0]["geometry"] if "features" in main_isle else main_isle.get("geometry", main_isle)
    ring = shape["coordinates"][0] if shape["type"] == "Polygon" else max((p[0] for p in shape["coordinates"]), key=len)
    coast = flat([utm(*p[:2]) for p in ring])
    # The surface model, resampled on the drawing at four points to the unit
    dsm = np.asarray(Image.open(ROOT / "data/island/copernicus/leros-dsm.tif"), np.float32)
    n = 4
    gx, gy = np.meshgrid(np.arange(WIDE * n) / n, np.arange(HIGH * n) / n)
    lon0, lat0 = 26.85, 37.15
    a, b, c = (np.array(utm(*p)) for p in ((lon0, lat0), (lon0 + 0.05, lat0), (lon0, lat0 + 0.05)))
    M = np.linalg.inv(np.c_[(b - a) / 0.05, (c - a) / 0.05])
    d = np.stack([gx * U + X0 - a[0], Y1 - gy * U - a[1]])
    lon, lat = lon0 + M[0, 0] * d[0] + M[0, 1] * d[1], lat0 + M[1, 0] * d[0] + M[1, 1] * d[1]
    z = map_coordinates(dsm, [(NORTH - lat) * 3600 - 0.5, (lon - WEST) * 3600 - 0.5], order=1, mode="constant")
    inside = np.zeros(z.shape, np.uint8)
    cv2.fillPoly(inside, [np.round(coast * n).astype(np.int32)], 1)
    find = lambda m: [c / n for c in cv2.findContours(m.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0]]
    near = cv2.dilate(inside, np.ones((13, 13), np.uint8))
    land = path([coast], 0.55, 0) + path(find((gaussian_filter(z, 2) > 1.2) & (near == 0)), 0.6, 9)
    soft = gaussian_filter(z, 9)
    lines = "".join(path(find(soft > h), 0.8, 120) for h in (60, 120, 180, 240, 300))
    guns = "".join(f"M{x:.1f} {y - 6.5:.1f}l6 10.4h-12z" for x, y in flat(BATTERIES.values()))
    out = [f'<svg viewBox="0 0 {WIDE} {HIGH}" role="img" aria-label="Map of Leros with twenty-four Italian gun batteries and the places on this list">',
           f'  <path class="i-land" d="{land}"/>', f'  <path class="i-lines" d="{lines}"/>', f'  <path class="i-guns" d="{guns}"/>']
    x, y = flat([(2640, -3760)])[0]
    out.append(f'  <g class="i-town"><circle cx="{x:.0f}" cy="{y:.0f}" r="8"/><text x="{x + 14:.0f}" y="{y + 5:.0f}">Portolago</text></g>')
    for name, px, py, side, number in PLACES:
        x, y = flat([(px, py)])[0]
        at = dict(r=(x + 13, y + 5, "start"), l=(x - 13, y + 5, "end"), b=(x, y + 32, "middle"))[side]
        out.append(f'  <g class="i-place"><circle cx="{x:.0f}" cy="{y:.0f}" r="5"/><text x="{at[0]:.0f}" y="{at[1]:.0f}" text-anchor="{at[2]}">{name} <tspan>{number}</tspan></text></g>')
    print("\n".join([*out, "</svg>"]))


if __name__ == "__main__":
    main()
