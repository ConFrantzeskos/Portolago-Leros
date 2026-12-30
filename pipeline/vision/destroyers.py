"""The two destroyers that lay in the bay on Sunday 26 September 1943.

olga()       Vasilissa Olga of the Royal Hellenic Navy, 98.4 m. Lengths along the ship are read from a broadside photograph at speed
             (Laskaridis Foundation, 58027), heights from a wartime bow-quarter photograph scaled by the height of its deck. Good to about a metre.
             She wears the broken pattern of light and dark of that second photograph, the last paint on record. It is not known whether she
             still wore it in September 1943: in the one picture of her sinking she is a silhouette.
broken()     the first of them in two parts, for the end of her.
intrepid()   HMS Intrepid, of the British class built to nearly the same hull. Plain grey and without a number: her paint that day is not recorded.

Each stands with its waterline at z = 0, bow towards +x, port side towards +y, middle at the origin. No ship's company is shown.
"""

from math import cos, hypot, pi, radians, sin

import bpy
import numpy as np

import materials as M
from boats import Shell, times
from ships import plate, ring

HULL, PALE, DEEP, DECK, BOOT, UNDER, HOLE, STEEL, BRASS, GLASS, WIRE, CLOTH, WOOD, SOOT, FLOAT = range(15)

STEM, STERN, HALF = 49.2, -48.9, 5.05            # 98.1 m between the ends of the deck, 10.1 m in the beam
BREAK = 3.0                                      # where the forecastle ends
BOW, FOC, MAIN, TAIL = 8.6, 6.0, 3.0, 2.5        # height of the deck at the stem, at the break, behind it, at the stern

# The edges of the pattern on her port side, each (x at the water, x at the height of 5 m), read from the bow-quarter photograph.
PORT = [(39.6, 38.0), (18.0, 36.2), (13.6, 20.6), (8.8, 11.6), (4.6, 5.0), (-3.0, -3.0), (-11.0, -11.2), (-18.5, -20.5), (-26.0, -32.0), (-32.5, -46.0)]
# The starboard side was never photographed for us. The same hand, other places.
STARBOARD = [(43.0, 33.0), (30.0, 28.0), (12.0, 24.0), (6.0, 2.0), (-7.0, -4.0), (-15.0, -21.0), (-29.0, -27.0), (-37.0, -44.0)]


# ---------------------------------------------------------------- paint

def coat(name, light, dark=None, port=(), starboard=(), rough=0.5, rust=0.45):
    """Ship's grey after two years of war: plates that show their frames, salt, rust under every opening. With two colours, the pattern."""
    t = M.Tree(name)
    at = t.place()
    run = t.add("ShaderNodeMapping")
    run.inputs["Scale"].default_value = (1.0, 1.0, 0.09)
    t.link(at, run.inputs[0])
    broad, streak, fine = t.noise(at, 0.5, 5, 0.6), t.noise(run, 4.2, 6, 0.65), t.noise(at, 21, 5, 0.7)
    s = t.add("ShaderNodeSeparateXYZ")
    t.link(at, s.inputs[0])

    def sums(kind, a, b, c=None):
        m = t.add("ShaderNodeMath", operation=kind)
        for k, v in enumerate((a, b, c)):
            if v is None:
                continue
            if hasattr(v, "is_output"):
                t.links.new(v, m.inputs[k])
            else:
                m.inputs[k].default_value = v
        return m.outputs[0]

    def odd(lines):
        """1 where an odd number of edges lie ahead of the point."""
        total = 0.0
        ragged = sums("MULTIPLY_ADD", fine.outputs[0], 0.05, -0.025)
        for low, high in lines:
            edge = sums("MULTIPLY_ADD", s.outputs["Z"], (high - low) / 5.0, low)
            total = sums("ADD", total, sums("LESS_THAN", sums("ADD", s.outputs["X"], ragged), edge))
        return sums("PINGPONG", total, 1.0)

    if dark:
        side = sums("GREATER_THAN", s.outputs["Y"], 0.0)
        a, b = odd(port), odd(starboard)
        which = sums("ADD", sums("MULTIPLY", a, side), sums("MULTIPLY", b, sums("SUBTRACT", 1.0, side)))
        tone = lambda k: t.mix(M.shade(M.srgb(light), k), M.shade(M.srgb(dark), k), which)
    else:
        tone = lambda k: M.shade(M.srgb(light), k)
    c = t.mix(tone(0.88), tone(1.09), t.ramp(broad.outputs[0], 0.34, 0.66))
    c = t.mix(c, tone(0.66), times(t, t.ramp(streak.outputs[0], 0.56, 0.82), 0.5))
    c = t.mix(c, M.srgb("c9c7bd"), times(t, t.ramp(streak.outputs[0], 0.47, 0.22), 0.07))
    c = t.mix(c, M.srgb("7a4527"), times(t, t.ramp(streak.outputs[0], 0.60, 0.80), t.ramp(broad.outputs[0], 0.50, 0.66), rust))
    # Laps of the plating, and the frames that show through it like ribs
    joint = None
    for axis, step in (("X", 6.1), ("Z", 1.52)):
        q = t.ramp(sums("PINGPONG", s.outputs[axis], step / 2), 0.016, 0.004)
        joint = q if joint is None else sums("MAXIMUM", joint, q)
    c = t.mix(c, tone(0.6), times(t, joint, 0.45))
    b = t.shader(None, rough)
    t.links.new(c, b.inputs["Base Color"])
    r = t.add("ShaderNodeMapRange")
    r.inputs["To Min"].default_value, r.inputs["To Max"].default_value = rough - 0.10, rough + 0.16
    t.links.new(fine.outputs[0], r.inputs[0])
    t.links.new(r.outputs[0], b.inputs["Roughness"])
    frames = t.ramp(sums("PINGPONG", s.outputs["X"], 0.28), 0.0, 0.10)
    dish = t.noise(at, 1.1, 3, 0.5)
    t.link(t.bump(joint, -0.5, 0.006, t.bump(frames, 0.22, 0.006, t.bump(dish.outputs[0], 0.35, 0.03))), b.inputs["Normal"])
    return t.mat


def looks(kind):
    if kind == "olga":
        light, dark = "aeb4b4", "3c4448"
        hull = coat("Broken pattern on the hull", light, dark, PORT, STARBOARD)
        pale, deep = coat("Light grey upperworks", light), coat("Dark grey upperworks", dark)
    else:
        grey = "7f898c"
        hull, pale, deep = coat("Plain grey hull", grey), coat("Plain grey upperworks", grey), coat("Plain grey, in the lee", "747e81")
    return [hull, pale, deep, plate("Ship's deck", "4a4d4c", 0.72, 0.30, 1.5, 9, 0.05), plate("Boot-topping", "17191a", 0.42, 0.15, salt=0.03), plate("Red lead below", "5a2a22", 0.6, 0.1),
            M.paint("Dark in an opening", "0b0c0d", 0.9), M.paint("Gun steel, worked", "565b5c", 0.38, 0.75), M.paint("Ship's brass", "a88a4a", 0.32, 1.0), M.paint("Port glass", "161c1e", 0.06),
            M.paint("Rigging wire", "33332f", 0.6, 0.5), M.paint("Canvas cover", "8a8371", 0.92), M.timber("Ship's teak", "7a5b3c"), M.paint("Funnel cap and soot", "1b1c1c", 0.8), M.paint("Life-saving float", "8f9490", 0.85)]


# ---------------------------------------------------------------- the hull

def sheer(x):
    """Height of the ship's side at x, with the curve that brings the forecastle down to the main deck."""
    x = np.asarray(x, float)
    up = FOC + (BOW - FOC) * np.clip((x - BREAK) / (STEM - BREAK), 0, 1) ** 1.9
    low = MAIN - 0.22 * np.sin(np.clip(-x / 48.9, 0, 1) * pi) + (TAIL - MAIN) * np.clip(-x / 48.9, 0, 1)
    k = np.clip((x - (BREAK - 3.4)) / 3.4, 0, 1)
    bend = low + (up - low) * (1 - np.sqrt(np.clip(1 - k ** 2.2, 0, 1)))
    return np.where(x >= BREAK, up, bend)


def forecastle(x):
    return FOC + (BOW - FOC) * np.clip((np.asarray(x, float) - BREAK) / (STEM - BREAK), 0, 1) ** 1.9 - 0.02


def main_deck(x):
    q = np.clip(-np.asarray(x, float) / 48.9, 0, 1)
    return MAIN - 0.22 * np.sin(q * pi) + (TAIL - MAIN) * q - 0.02


def wide(x):
    """Half the breadth of the deck."""
    x = np.asarray(x, float)
    f = HALF * np.clip(1 - np.clip(x / STEM, 0, 1) ** 2.7, 0, 1) ** 0.80
    a = HALF * (1 - 0.42 * np.clip(-x / 48.9, 0, 1) ** 2.7) * np.sqrt(np.clip(1 - np.clip((-x - 43.4) / 5.5, 0, 1) ** 2, 0, 1))
    return np.where(x >= 0, f, a)


def water(x):
    """Half the breadth at the waterline, x running to the same ends as the deck's."""
    x = np.asarray(x, float)
    f = 4.95 * np.clip(1 - np.clip(x / STEM, 0, 1) ** 1.75, 0, 1) ** 1.08
    a = 4.95 * (1 - 0.56 * np.clip(-x / 48.9, 0, 1) ** 2.4) * np.sqrt(np.clip(1 - np.clip((-x - 43.0) / 5.9, 0, 1) ** 2, 0, 1))
    return np.where(x >= 0, f, a)


def skin(x, z):
    """The point of the side at station x and height z, as (x, y)."""
    b, w = float(wide(x)), float(water(x))
    if z >= 0:
        top = float(forecastle(x)) if x > 0 else float(main_deck(x))
        y = w + (b - w) * min(z / top, 1.0) ** (1.5 if x > 0 else 1.0)
        end = 48.4 + 0.8 * z / BOW if x > 0 else 47.9 + 1.0 * z / TAIL
        return x * end / (STEM if x > 0 else 48.9), y
    q = min(-z / 2.75, 1.0)
    y = w * (1 - q ** (2.6 if abs(x) < 25 else 1.7)) ** 0.6
    end = 48.4 - 5.5 * q ** 2 if x > 0 else 47.9 - 11 * q ** 1.4
    return x * end / (STEM if x > 0 else 48.9), y


def boot(x):
    """Top of the black band at the waterline: she rides a little by the stern."""
    return 0.32 + 0.85 * np.clip(x / STEM, 0, 1) ** 1.6


def hull(s):
    xs = np.unique(np.concatenate([np.linspace(STERN, STEM, 210), np.linspace(-0.6, 3.2, 30), STEM * np.array([0.985, 0.993, 0.998]), STERN * np.array([0.98, 0.99, 0.996, 0.999])]))
    up, low = 15, 9
    rows = []
    for x in xs:
        top = float(sheer(x))
        b0 = float(boot(x))
        zs = [b0 + (top - b0) * (1 - k / up) for k in range(up)] + [b0, 0.0] + [-2.75 * (k / low) ** 0.8 for k in range(1, low + 1)]
        zs = sorted(zs, reverse=True)
        rows.append([(*skin(x, z), z) for z in zs])
    g = np.array(rows)
    z = g[:-1, :-1, 2]
    look = lambda i, j: HULL if j < up else BOOT if z[i, j] > -0.30 else UNDER
    s.grid(g, look)
    s.grid(g * (1, -1, 1), look, flip=True)
    # Decks, cambered, from side to side
    for lo, hi, height, n in ((BREAK - 0.55, STEM - 0.05, forecastle, 90), (STERN + 0.02, BREAK + 0.2, main_deck, 110)):
        r = []
        for x in np.linspace(lo, hi, n):
            b, z0 = float(wide(x)) - 0.03, float(height(x))
            r.append([(skin(x, z0)[0], b * q, z0 + 0.09 * (1 - q * q)) for q in np.linspace(-1, 1, 9)])
        s.grid(np.array(r), DECK)
    # The bulkhead at the break of the forecastle, with its two doors
    x = BREAK - 0.5
    b, z0, z1 = float(wide(x)) - 0.05, float(main_deck(x)), float(forecastle(BREAK)) + 0.05
    s.grid(np.array([[(x, -b, z0), (x, b, z0)], [(x, -b, z1), (x, b, z1)]]), DEEP, flip=True, smooth=False)
    for y in (-2.6, 2.6):
        door(s, x - 0.02, y, z0 + 0.25, 180)
    # A rubbing strake at the edge of each deck
    for side in (1, -1):
        for a, c in ((BREAK, STEM - 0.3), (STERN + 0.3, BREAK - 3.4)):
            line = [(*skin(x, float(sheer(x)) - 0.05), float(sheer(x)) - 0.03) for x in np.linspace(a, c, 80)]
            s.bar([(x, side * (y + 0.015), z) for x, y, z in line], 0.05, 0.10, HULL)
        line = [(*skin(x, float(sheer(x))), float(sheer(x)) - 0.02) for x in np.linspace(BREAK - 3.4, BREAK, 26)]
        s.bar([(x, side * (y + 0.01), z) for x, y, z in line], 0.07, 0.07, HULL)


def ports(s):
    """The scuttles: two rows under the forecastle, one behind it, each with its rim and the little eyebrow that turns the rain."""
    rows = [(np.arange(5.6, 41.5, 1.92), lambda x: float(forecastle(x)) - 1.35), (np.arange(6.4, 33.0, 1.92), lambda x: 1.95 + 0.012 * max(0, x - 6)), (np.arange(-46.0, -27.5, 1.55), lambda x: 1.80), (np.arange(-1.2, -3.0, -1.2), lambda x: 1.80)]
    for xs, height in rows:
        for x in xs:
            z = height(x)
            for side in (1, -1):
                (a, b), (c, d) = skin(x - 0.1, z), skin(x + 0.1, z)
                n = np.array([-(d - b), c - a]) / hypot(d - b, c - a)
                p = np.array(skin(x, z))
                q = lambda k, up=0.0: (p[0] + n[0] * k, side * (p[1] + n[1] * k), z + up)
                s.rod(q(-0.03), q(0.030), 0.205, 0.195, HULL, 20)
                s.rod(q(-0.03), q(0.034), 0.150, 0.150, GLASS, 20)
                t = np.array([c - a, d - b]) / hypot(c - a, d - b)
                s.bar([(p[0] + n[0] * 0.04 + t[0] * 0.24 * cos(w), side * (p[1] + n[1] * 0.04 + t[1] * 0.24 * cos(w)), z + 0.24 * sin(w)) for w in np.linspace(0.5, pi - 0.5, 7)], 0.05, 0.02, HULL)


# ---------------------------------------------------------------- pieces

def prism(s, outline, z0, z1, wall, top=DECK, lean=0.0, smooth=False):
    """A deckhouse on the plan given anticlockwise. lean spreads the top outwards. z0 and z1 may be functions of x. wall may be a function of the side."""
    p = np.array(outline, float)
    n = len(p)
    mid = p.mean(0)
    q = p + (p - mid) / np.linalg.norm(p - mid, axis=1)[:, None] * lean
    lo = [z0(x) if callable(z0) else z0 for x, _ in p]
    hi = [z1(x) if callable(z1) else z1 for x, _ in p]
    for k in range(n):
        j = (k + 1) % n
        w = wall(k) if callable(wall) else wall
        s.grid(np.array([[(*p[k], lo[k]), (*p[j], lo[j])], [(*q[k], hi[k]), (*q[j], hi[j])]]), w, smooth=smooth)
    if top is not None:
        m = len(s.v)
        s.v += [(*q[k], hi[k]) for k in range(n)]
        s.f.append(tuple(range(m, m + n)))
        s.m.append(top)
        s.smooth.append(False)
    return q


def screen(s, line, z0, z1, look, thick=0.03, closed=False, lean=0.0, inner=None):
    """A thin bulwark along a run of plan points, seen from both sides, with a rolled top."""
    p = np.array(line, float)
    if closed:
        p = np.vstack([p, p[:1]])
    d = np.gradient(p, axis=0)
    n = np.stack([d[:, 1], -d[:, 0]], 1) / np.linalg.norm(d, axis=1)[:, None]
    a, b = p, p + n * lean
    put = lambda q, z: np.column_stack([q, np.full(len(q), z)])
    s.grid(np.stack([put(a, z0), put(b, z1)]), look)
    s.grid(np.stack([put(a - n * thick, z0), put(b - n * thick, z1)]), look if inner is None else inner, flip=True)
    s.bar([(*q, z1) for q in (b - n * thick / 2)], 0.06, 0.05, look)


def oval(x, y, a, b, n=28, power=2.0):
    return [(p[0], p[1]) for p in ring(x, y, 0, a, b, n, power)[:n]]


def box(x0, x1, w, r=0.0):
    """A plan from x0 to x1, w to each side, with corners cut by r."""
    if not r:
        return [(x0, -w), (x1, -w), (x1, w), (x0, w)]
    return [(x0 + r, -w), (x1 - r, -w), (x1, -w + r), (x1, w - r), (x1 - r, w), (x0 + r, w), (x0, w - r), (x0, -w + r)]


def door(s, x, y, z, face):
    """A steel door with rounded corners, its clips and coaming. face is the way it looks, in degrees."""
    a = radians(face)
    f, r = np.array([cos(a), sin(a)]), np.array([-sin(a), cos(a)])
    at = lambda u, v, k: (x + r[0] * u + f[0] * k, y + r[1] * u + f[1] * k, z + v)
    edge = []
    for cx, cz, w0 in ((0.21, 1.51, 0), (-0.21, 1.51, 90), (-0.21, 0.12, 180), (0.21, 0.12, 270)):
        edge += [(cx + 0.12 * cos(radians(w0 + d)), cz + 0.12 * sin(radians(w0 + d))) for d in (0, 30, 60, 90)]
    n = len(s.v)
    s.v += [at(u, v, 0.045) for u, v in edge]
    s.f.append(tuple(range(n, n + len(edge))))
    s.m.append(DEEP)
    s.smooth.append(False)
    s.bar([at(u, v, 0.02) for u, v in edge + edge[:1]], 0.05, 0.05, DEEP)
    for u, v in ((0.30, 0.35), (0.30, 1.30), (-0.30, 0.35), (-0.30, 1.30)):
        s.bar([at(u, v, 0.07), at(u * 0.55, v, 0.07)], 0.035, 0.03, STEEL)


def rail(s, line, closed=False, high=1.05, step=1.6, wires=3, look=STEEL):
    """Stanchions and wires along a run of (x, y, z)."""
    p = np.array(line, float)
    if closed:
        p = np.vstack([p, p[:1]])
    run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p[:, :2], axis=0), axis=1))])
    n = max(2, int(round(run[-1] / step)) + 1)
    w = np.linspace(0, run[-1], n)
    q = np.column_stack([np.interp(w, run, p[:, k]) for k in range(3)])
    for x, y, z in q:
        s.rod((x, y, z - 0.03), (x, y, z + high), 0.021, 0.015, look, 6)
    for k in range(1, wires + 1):
        h = high * k / wires - 0.02
        for a, b in zip(q, q[1:]):
            m = (a + b) / 2 - (0, 0, 0.018)
            s.rod((a[0], a[1], a[2] + h), (m[0], m[1], m[2] + h), 0.008, 0.008, WIRE, 5)
            s.rod((m[0], m[1], m[2] + h), (b[0], b[1], b[2] + h), 0.008, 0.008, WIRE, 5)


def ladder(s, x, y, z0, z1, along="x"):
    dx, dy = (0.19, 0) if along == "x" else (0, 0.19)
    for k in (-1, 1):
        s.bar([(x + dx * k, y + dy * k, z0), (x + dx * k, y + dy * k, z1)], 0.045, 0.02, STEEL, up=__import__("mathutils").Vector((0.01, 1, 0) if along == "x" else (1, 0.01, 0)))
    for z in np.arange(z0 + 0.25, z1, 0.28):
        s.rod((x - dx, y - dy, z), (x + dx, y + dy, z), 0.012, 0.012, STEEL, 6)


def raft(s, x, y, z, long, broad, tilt=0.0, side=1):
    """A Carley float: an oval tube with a grating slung in it. tilt leans it against something inboard, degrees from flat."""
    a, r = radians(tilt), 0.17
    put = lambda u, v, w: (x + u, y + side * (v * cos(a) - w * sin(a)), z + v * sin(a) + w * cos(a))
    line = [((long / 2 - r) * (abs(cos(t)) ** 0.62) * (1 if cos(t) >= 0 else -1), (broad / 2 - r) * (abs(sin(t)) ** 0.62) * (1 if sin(t) >= 0 else -1)) for t in np.linspace(0, 2 * pi, 41)]
    g = []
    for k, (u, v) in enumerate(line):
        e, f = line[(k + 1) % 40], line[(k - 1) % 40]
        d = np.array([e[0] - f[0], e[1] - f[1]])
        d /= np.linalg.norm(d)
        g.append([put(u - d[1] * r * cos(w), v + d[0] * r * cos(w), r * sin(w)) for w in np.linspace(0, 2 * pi, 11)])
    s.grid(np.array(g), FLOAT)
    for v in np.linspace(-broad / 2 + 0.25, broad / 2 - 0.25, 6):
        s.bar([put(-long / 2 + 0.25, v, -0.10), put(long / 2 - 0.25, v, -0.10)], 0.07, 0.03, WOOD)


def rope(s, a, b, sag=0.0, r=0.009, n=14, look=WIRE):
    a, b = np.array(a, float), np.array(b, float)
    p = [a + (b - a) * k / n - (0, 0, sag * 4 * (k / n) * (1 - k / n)) for k in range(n + 1)] if sag else [a, b]
    for u, v in zip(p, p[1:]):
        s.rod(tuple(u), tuple(v), r, r, look, 5)


# ---------------------------------------------------------------- arms

def big_gun(s, x, z, ahead=True, look=DEEP, face=None, lift=2.0):
    """A single gun of about five inches behind its shield, open at the back. lift: elevation in degrees."""
    k = 1 if ahead else -1
    P = lambda u, y, h: (x + k * u, y, z + h)
    s.rod(P(0, 0, 0), P(0, 0, 0.14), 1.55, 1.50, DECK, 36)
    s.rod(P(0, 0, 0.12), P(0, 0, 1.0), 0.62, 0.45, STEEL, 28)
    face = look if face is None else face
    # The shield: a front that leans back, cheeks, sloping shoulders, a roof
    w, h = 1.32, 2.15
    front = [(1.62, 0.16), (1.40, 1.55), (0.95, h)]
    cut = 0.42
    lines = []
    for u, v in front:
        lines.append([P(-1.45, -w, v if v < h else h - 0.08), P(u - cut, -w, v), P(u, -w + cut, v), P(u, w - cut, v), P(u - cut, w, v), P(-1.45, w, v if v < h else h - 0.08)])
    g = np.array(lines)
    s.grid(g, (lambda i, j: face if j in (1, 2, 3) else look), flip=not ahead, smooth=False)
    s.grid(g * 0.985 + np.array(P(-0.2, 0, 1.0)) * 0.015, look, flip=ahead, smooth=False)
    top = np.array([[P(0.95 - cut, -w, h), P(0.95, -w + cut, h), P(0.95, w - cut, h), P(0.95 - cut, w, h)], [P(-1.45, -w, h - 0.08), P(-1.45, -w + cut, h - 0.05), P(-1.45, w - cut, h - 0.05), P(-1.45, w, h - 0.08)]])
    s.grid(top, look, flip=ahead, smooth=False)
    e = radians(lift)
    B = lambda u, y=0.0, d=0.0: P(0.1 + u * cos(e) - d * sin(e), y, 1.28 + u * sin(e) + d * cos(e))
    s.bar([B(-1.75), B(-0.6)], 0.52, 0.50, STEEL)
    s.rod(B(-0.7), B(1.5), 0.25, 0.23, STEEL, 24)
    s.rod(B(1.4), B(2.7), 0.19, 0.16, look, 24)
    s.rod(B(2.6), B(5.0), 0.15, 0.115, look, 24)
    s.rod(B(4.95), B(5.05), 0.125, 0.125, look, 24)
    s.rod(B(5.052), B(5.054), 0.064, 0.064, HOLE, 20)
    s.bar([B(1.42, 0, 0.0), B(1.52, 0, 0.0)], 0.75, 0.70, look)           # the cover where the barrel passes the shield
    for y in (-0.82, 0.82):                                               # the layers' seats and sights
        s.bar([P(-0.35, y, 0.62), P(-0.70, y, 0.62)], 0.34, 0.05, STEEL)
        s.rod(P(0.2, y, 0.9), P(0.2, y * 0.6, 1.25), 0.03, 0.03, STEEL, 8)
        for q in range(18):
            a, b = 2 * pi * q / 18, 2 * pi * (q + 1) / 18
            s.rod(P(0.12 + 0.2 * cos(a), y * 0.92, 1.12 + 0.2 * sin(a)), P(0.12 + 0.2 * cos(b), y * 0.92, 1.12 + 0.2 * sin(b)), 0.012, 0.012, BRASS, 5)


def oerlikon(s, x, y, z, face, lift=35):
    """A 20 mm gun on its pedestal, trained towards face (degrees), under no cover: they were manned that morning."""
    a, e = radians(face), radians(lift)
    f = np.array([cos(a), sin(a)])
    r = np.array([-sin(a), cos(a)])
    P = lambda u, w, h: (x + f[0] * u + r[0] * w, y + f[1] * u + r[1] * w, z + h)
    s.rod(P(0, 0, 0), P(0, 0, 0.10), 0.34, 0.32, STEEL, 20)
    s.rod(P(0, 0, 0.10), P(0, 0, 1.22), 0.17, 0.11, STEEL, 16)
    G = lambda u, w=0.0, d=0.0: P(u * cos(e) - d * sin(e), w, 1.42 + u * sin(e) + d * cos(e))
    s.bar([G(-0.75), G(0.35)], 0.11, 0.15, STEEL)
    s.rod(G(0.30), G(0.55), 0.055, 0.050, STEEL, 12)
    s.rod(G(0.50), G(1.45), 0.027, 0.021, STEEL, 12)
    s.rod(G(0.36), G(1.0), 0.045, 0.045, STEEL, 12)
    s.rod(G(-0.05, -0.12, 0.23), G(-0.05, 0.12, 0.23), 0.16, 0.16, DEEP, 24)          # the drum
    s.rod(G(-0.72, 0.14, -0.05), G(-1.0, 0.16, -0.12), 0.02, 0.02, STEEL, 8)
    s.rod(G(-0.72, -0.14, -0.05), G(-1.0, -0.16, -0.12), 0.02, 0.02, STEEL, 8)
    for w in (-1, 1):                                                                   # two leaves of the shield
        q = np.array([[P(0.36, w * 0.09, 0.95), P(0.26, w * 0.62, 0.95)], [P(0.36, w * 0.09, 1.85), P(0.26, w * 0.62, 1.80)]])
        s.grid(q, DEEP, smooth=False)
        s.grid(q - np.array([f[0] * 0.02, f[1] * 0.02, 0]), DEEP, flip=True, smooth=False)


def tubes(s, x, z, count, look=DEEP):
    """A bank of torpedo tubes, trained fore and aft."""
    s.rod((x, 0, z), (x, 0, z + 0.45), 1.35, 1.25, STEEL, 36)
    for k in range(count):
        y = (k - (count - 1) / 2) * 0.68
        s.rod((x - 3.9, y, z + 0.98), (x + 2.6, y, z + 0.98), 0.315, 0.315, look, 24)
        s.rod((x + 2.6, y, z + 0.98), (x + 2.75, y, z + 0.98), 0.345, 0.345, look, 24)
        s.rod((x - 4.05, y, z + 0.98), (x - 3.9, y, z + 0.98), 0.36, 0.36, STEEL, 24)
        s.rod((x + 2.752, y, z + 0.98), (x + 2.755, y, z + 0.98), 0.27, 0.27, CLOTH, 24)
        s.bar([(x + 2.6, y, z + 1.32), (x + 3.5, y, z + 1.32)], 0.30, 0.03, look)       # the spoon at the mouth
    w = count * 0.34 + 0.08
    for u in (-2.6, -0.4, 1.7):
        s.bar([(x + u, -w, z + 0.62), (x + u, w, z + 0.62)], 0.16, 0.20, STEEL)
        s.bar([(x + u, -w, z + 1.32), (x + u, w, z + 1.32)], 0.10, 0.05, STEEL)
    s.bar([(x - 1.6, w * 0.4, z + 1.42), (x - 0.7, w * 0.4, z + 1.42)], 0.45, 0.35, look)


def funnel(s, x, z0, z1, a, b, look, rake=0.07):
    """An oval funnel with its bands, cap, steam pipes, siren and ladder. a, b: half length and half width."""
    lean = lambda z: x - (z - z0) * rake
    hs = [z0, z0 + 0.25, z0 + 0.26, *np.linspace(z0 + 1.2, z1 - 0.55, 6), z1 - 0.50, z1 - 0.48, z1 - 0.12, z1]
    ex = [0.12, 0.12, 0.0, *([0] * 6), 0.0, 0.05, 0.05, 0.02]
    g = np.array([ring(lean(z), 0, z, a + e, b + e, 48, 2.15) for z, e in zip(hs, ex)])
    s.grid(g, lambda i, j: SOOT if i >= 9 else look)
    s.grid(np.array([ring(lean(z), 0, z, a - 0.05, b - 0.05, 48, 2.15) for z in (z1, z1 - 2.2)]), SOOT)
    s.grid(np.array([ring(lean(z1), 0, z1, a + 0.02, b + 0.02, 48, 2.15), ring(lean(z1), 0, z1, a - 0.05, b - 0.05, 48, 2.15)]), SOOT)
    s.grid(np.array([ring(lean(z1 - 2.2), 0, z1 - 2.2, a, b, 48, 2.15), ring(lean(z1 - 2.2), 0, z1 - 2.2, 0.01, 0.01, 48, 2.15)]), HOLE)
    for z in (z0 + 2.4, z0 + 4.6):
        s.bar([tuple(p) for p in ring(lean(z), 0, z, a + 0.02, b + 0.02, 48, 2.15)], 0.06, 0.08, look)
    for y in (-b * 0.45, b * 0.45):                                                     # steam pipes on the fore side
        s.rod((lean(z0) + a + 0.10, y, z0), (lean(z1 + 0.5) + a + 0.10, y, z1 + 0.5), 0.085, 0.085, look, 14)
    q = z0 + (z1 - z0) * 0.62
    s.bar([(lean(q) + a, 0, q), (lean(q) + a + 0.75, 0, q)], 1.1, 0.05, STEEL)          # the siren and its platform
    s.rod((lean(q) + a + 0.5, 0, q), (lean(q) + a + 0.5, 0, q + 0.55), 0.09, 0.07, STEEL, 14)
    s.rod((lean(q) + a + 0.5, 0, q + 0.55), (lean(q) + a + 0.5, 0, q + 0.80), 0.13, 0.10, STEEL, 14)
    for z in np.arange(z0 + 0.4, z1 - 0.3, 0.32):
        s.rod((lean(z) - a - 0.12, -0.17, z), (lean(z) - a - 0.12, 0.17, z), 0.012, 0.012, STEEL, 6)
    for w in (35, 145, 215, 325):                                                       # guys
        c, d = cos(radians(w)), sin(radians(w))
        rope(s, (lean(z1 - 1.0) + a * c, b * d, z1 - 1.0), (x + 3.4 * (1 if c > 0 else -1), 3.9 * (1 if d > 0 else -1), z0 + 0.1))


def whaler(s, x, y, z, long=7.6, wide_=1.9, look=PALE):
    """A ship's boat under its canvas."""
    r = []
    for u in np.linspace(-1, 1, 33):
        b = wide_ / 2 * max(0.0, 1 - abs(u) ** 2.4) ** 0.75 + 0.02
        top, keel = 0.72 + 0.30 * u * u, 0.0 + 0.32 * abs(u) ** 5
        r.append([(x + u * long / 2, y + b * sin(w), keel + z + (top - keel) * (1 - cos(w))) for w in np.linspace(-pi / 2, pi / 2, 15)])
    s.grid(np.array(r), look, flip=True)
    c = []
    for u in np.linspace(-0.985, 0.985, 33):
        b = wide_ / 2 * max(0.0, 1 - abs(u) ** 2.4) ** 0.75 + 0.05
        top = 0.72 + 0.30 * u * u
        c.append([(x + u * long / 2, y + b * q, z + top + 0.30 * (1 - abs(q) ** 1.6) * (1 - u * u * 0.8) - 0.03 * (abs(q) > 0.99)) for q in np.linspace(-1, 1, 11)])
    s.grid(np.array(c), CLOTH)


def davits(s, x, side, z, gap=5.2):
    for u in (-gap / 2, gap / 2):
        y0, y1 = side * 4.75, side * 4.05
        p = [(x + u, y0, z), (x + u, y0, z + 2.6)] + [(x + u, y0 - side * 1.0 * (1 - cos(t)), z + 2.6 + 0.9 * sin(t)) for t in np.linspace(0.2, 1.7, 8)]
        for a, b in zip(p, p[1:]):
            s.rod(a, b, 0.075, 0.065, STEEL, 10)
        rope(s, p[-1], (x + u, y1, z + 1.75), r=0.02)


# ---------------------------------------------------------------- the ship

def upperworks(s, kind):
    olga = kind == "olga"
    pale, deep = PALE, DEEP
    F, D = (lambda x: float(forecastle(x))), (lambda x: float(main_deck(x)))
    # The forecastle: jackstaff, cables, capstan, breakwater
    for y in (-0.62, 0.62):
        for k in range(46):
            x = 43.6 - k * 0.155
            u = Vec(x, y, F(x) + 0.13)
            s.bar([u + Vec(-0.10, 0, 0), u + Vec(0.10, 0, 0)], 0.15 if k % 2 else 0.05, 0.05 if k % 2 else 0.15, STEEL)
    s.rod((36.2, 0, F(36.2)), (36.2, 0, F(36.2) + 0.30), 0.62, 0.55, STEEL, 28)
    s.rod((36.2, 0, F(36.2) + 0.3), (36.2, 0, F(36.2) + 0.95), 0.34, 0.40, STEEL, 28)
    s.rod((36.2, 0, F(36.2) + 0.95), (36.2, 0, F(36.2) + 1.08), 0.46, 0.42, STEEL, 28)
    for side in (-1, 1):
        q = [(34.3, 0.02 * side), (32.4, side * 3.3)]
        for flip in (False, True):
            s.grid(np.array([[(x, y, F(x) - 0.02) for x, y in q], [(x + 0.18, y, F(x) + 0.80) for x, y in q]]) - (0.02 if flip else 0, 0, 0), deep, flip=flip != (side > 0), smooth=False)
        for x in (43.0, 38.4, 30.6, 9.2, -2.0, -19.0, -38.6, -45.6):
            z, y = (F(x) if x > BREAK else D(x)), side * (float(wide(x)) - 0.55)
            for d in (-0.26, 0.26):
                s.rod((x + d, y, z), (x + d, y, z + 0.40), 0.11, 0.11, STEEL, 16)
                s.rod((x + d, y, z + 0.40), (x + d, y, z + 0.46), 0.14, 0.13, STEEL, 16)
        # The anchor in its hawse, a shadow round it
        x, z = 44.0, F(44.0) - 1.35
        px, py = skin(x, z)
        n = np.array([0.33, 0.94])
        A = lambda u, h, k=0.0: (px + 0.94 * u + n[0] * k, side * (py - 0.33 * u + n[1] * k), z + h)
        s.rod(A(0, 0, -0.10), A(0, 0, 0.10), 0.42, 0.36, HULL, 24)
        s.rod(A(0, 0, 0.09), A(0, 0, 0.105), 0.26, 0.26, HOLE, 20)
        s.bar([A(0.0, 0.1, 0.12), A(-0.35, -1.10, 0.22)], 0.20, 0.20, STEEL)
        s.bar([A(-1.0, -0.95, 0.24), A(0.35, -1.42, 0.24)], 0.36, 0.30, STEEL)
        for u, h, v, w in ((-1.0, -0.95, -0.95, -0.15), (0.35, -1.42, 0.62, -0.62)):
            s.bar([A(u, h, 0.24), A(v, w, 0.30)], 0.30, 0.14, STEEL)
    s.rod((48.6, 0, F(48.6)), (48.75, 0, F(48.6) + 4.4), 0.045, 0.028, STEEL, 10)

    # Guns A and B. B stands on a house whose deck is drawn forward over A's breech and screened.
    big_gun(s, 28.4, F(28.4), True, deep)
    up = F(20) + 2.45
    prism(s, box(8.0, 24.6, 3.0, 0.9), lambda x: F(x) - 0.05, up, deep)
    plan = [(17.6, -3.7), (23.0, -3.7), (25.4, -2.6), (26.3, -0.9), (26.3, 0.9), (25.4, 2.6), (23.0, 3.7), (17.6, 3.7)]
    prism(s, plan, up, up + 0.08, deep)
    m = len(s.v)
    s.v += [(x, y, up - 0.01) for x, y in plan]
    s.f.append(tuple(range(m + len(plan) - 1, m - 1, -1)))
    s.m.append(deep)
    s.smooth.append(False)
    screen(s, plan, up, up + 1.05, deep, lean=0.62 if olga else 0.10)
    big_gun(s, 22.2, up + 0.08, True, deep, pale if olga else None, 12.0 if olga else 4.0)
    for side in (-1, 1):
        for x in (18.6, 21.4, 24.2):
            s.rod((x, side * 3.35, F(x)), (x, side * 3.35, up), 0.05, 0.05, STEEL, 10)
        door(s, 14.0, side * 3.02, F(14.0) + 0.2, 90 * side)
        door(s, 10.4, side * 3.02, F(10.4) + 0.2, 90 * side)
        ladder(s, 17.0, side * 3.12, F(17.0), up)

    # The bridge: signal deck, wheelhouse, the open compass platform with its frame for an awning, the director
    b1, b2, b3 = up, up + 2.35, up + 5.2
    (bridge_olga if olga else bridge_british)(s, b1, b2, b3)
    masts(s, b2, olga)

    # Funnels
    z = D(0)
    funnel(s, 0.6, z, 14.3 if olga else 14.5, 1.72, 1.12, deep)
    funnel(s, -11.6, z, 12.8 if olga else 14.0, 1.55, 1.05, deep)
    for x0, x1, w in ((-2.6, 2.2, 2.2), (-15.6, -9.4, 2.4)):                               # the casings they stand on
        prism(s, box(x0, x1, w, 0.4), lambda x: D(x) - 0.02, D(0) + 1.05, deep)
    for x in (-3.4, -8.6, -16.2):
        for y in (-1.5, 1.5):                                                              # mushroom ventilators
            s.rod((x, y, D(x)), (x, y, D(x) + 1.5), 0.26, 0.26, deep, 18)
            s.rod((x, y, D(x) + 1.5), (x, y, D(x) + 1.62), 0.42, 0.40, deep, 20)
            s.rod((x, y, D(x) + 1.62), (x, y, D(x) + 1.80), 0.40, 0.08, deep, 20)
    for side in (-1, 1):
        whaler(s, -1.6, side * 3.85, D(-1.6) + 1.35, 7.9, 1.95, deep if olga else pale)
        davits(s, -1.6, side, D(-1.6))
    # Between the funnels, the four light guns
    p = D(-6) + 2.55
    plan = box(-9.6, -3.6, 3.9, 1.2)
    prism(s, plan, p - 0.08, p, deep)
    m = len(s.v)
    s.v += [(x, y, p - 0.085) for x, y in plan]
    s.f.append(tuple(range(m + 7, m - 1, -1)))
    s.m.append(deep)
    s.smooth.append(False)
    screen(s, plan, p, p + 1.05, pale, closed=True, lean=0.06, inner=deep)
    prism(s, box(-8.4, -4.8, 1.1), lambda x: D(x), p, deep)
    for x, y, w in ((-4.9, -2.7, -62), (-4.9, 2.7, 62), (-8.3, -2.7, -118), (-8.3, 2.7, 118)):
        oerlikon(s, x, y, p, w, 42)
    for x in (-9.0, -4.2):
        for y in (-3.3, 3.3):
            s.rod((x, y, D(x)), (x, y, p), 0.07, 0.07, STEEL, 12)
    # Behind the after funnel: tubes, the searchlight's tower, the high-angle gun where the second bank of tubes had been
    tubes(s, -18.4, D(-18.4), 4 if olga else 5)
    prism(s, oval(-23.6, 0, 1.0, 1.0, 20), D(-23.6), D(-23.6) + 2.9, deep, smooth=True)
    q = D(-23.6) + 2.9
    prism(s, oval(-23.6, 0, 2.0, 2.3, 28), q, q + 0.07, pale)
    screen(s, oval(-23.6, 0, 2.0, 2.3, 28), q, q + 1.0, pale, closed=True, inner=deep)
    s.rod((-23.6, 0, q), (-23.6, 0, q + 1.1), 0.30, 0.24, STEEL, 20)
    s.rod((-24.05, 0, q + 1.55), (-23.15, 0, q + 1.55), 0.48, 0.50, deep, 32)
    s.rod((-23.15, 0, q + 1.55), (-23.146, 0, q + 1.55), 0.46, 0.46, GLASS, 32)
    x = -27.2
    prism(s, oval(x, 0, 1.9, 1.9, 28), D(x), D(x) + 1.15, deep, smooth=True)
    z = D(x) + 1.15
    rail(s, [(a, b, z) for a, b in oval(x, 0, 1.8, 1.8, 16)], True, 0.9, 1.0, 2)
    s.rod((x, 0, z), (x, 0, z + 1.05), 0.42, 0.30, STEEL, 20)
    e = radians(38)
    B = lambda u, y=0.0: (x - u * cos(e), y, z + 1.35 + u * sin(e))
    s.bar([B(-1.0), B(0.5)], 0.42, 0.40, STEEL)
    s.rod(B(0.4), B(1.6), 0.13, 0.12, STEEL, 20)
    s.rod(B(1.5), B(3.1), 0.085, 0.065, deep, 20)

    # The after house, X gun on it, Y gun on the quarterdeck
    a0, a1 = -40.6, -29.6
    top = D(-35) + 2.45
    prism(s, box(a0, a1, 2.75, 0.6), lambda x: D(x) - 0.03, top, deep)
    prism(s, box(a0 - 0.6, a1 + 0.5, 3.35, 0.6), top, top + 0.07, deep)
    rail(s, [(x, y, top + 0.07) for x, y in box(a0 - 0.5, a1 + 0.4, 3.25, 0.6)], True)
    for side in (-1, 1):
        door(s, -31.2, side * 2.77, D(-31) + 0.2, 90 * side)
        door(s, -38.4, side * 2.77, D(-38) + 0.2, 90 * side)
        ladder(s, -33.6, side * 2.87, D(-33), top)
        raft(s, -35.4, side * 3.15, D(-35) + 1.35, 3.0, 1.7, 72, side)
        raft(s, 7.2, side * 3.45, F(7) + 1.2, 3.0, 1.7, 72, side)
        for x in (-36.4, -34.6, -32.6):
            s.rod((x, side * 2.73, D(x) + 1.65), (x, side * 2.79, D(x) + 1.65), 0.16, 0.16, GLASS, 20)
    big_gun(s, -37.4, top + 0.07, False, deep)
    prism(s, box(-31.8, -30.0, 1.2, 0.3), top, top + 1.5, deep)                            # after control position
    if olga:
        big_gun(s, -44.0, D(-44), False, deep)
    # Depth charges at the stern: two rails, throwers and racks; the smoke floats
    for y in (-1.0, 1.0):
        for q in (-0.32, 0.32):
            s.bar([(-43.0 if not olga else -46.4, y + q, D(-46) + 0.35), (-48.6, y + q, D(-48) + 0.28)], 0.06, 0.10, STEEL)
        for k in range(8 if not olga else 3):
            x = -48.1 + k * 0.52
            s.rod((x, y - 0.36, D(x) + 0.68), (x, y + 0.36, D(x) + 0.68), 0.228, 0.228, STEEL, 20)
    for side in (-1, 1):
        s.rod((-41.6, side * 2.9, D(-41)), (-41.6, side * 3.4, D(-41) + 0.95), 0.15, 0.13, STEEL, 14)
        s.rod((-41.95, side * 3.45, D(-41) + 1.10), (-41.25, side * 3.45, D(-41) + 1.10), 0.228, 0.228, STEEL, 20)
        for k in range(3):
            s.rod((-40.4 + k * 0.6, side * 3.4, D(-40)), (-40.4 + k * 0.6, side * 3.4, D(-40) + 0.72), 0.228, 0.228, STEEL, 20)
    s.rod((-48.3, 0, D(-48)), (-49.4, 0, D(-48) + 4.3), 0.05, 0.03, STEEL, 10)            # the ensign staff

    # Lockers for ready ammunition, reels, hatches
    for x, y, a, b, h in ((26.6, 2.6, 0.9, 0.5, 0.9), (26.6, -2.6, 0.9, 0.5, 0.9), (31.0, 1.6, 0.8, 0.5, 0.8), (-41.6, 0, 0.6, 0.9, 0.8), (-21.2, 2.9, 1.2, 0.5, 0.9), (-21.2, -2.9, 1.2, 0.5, 0.9), (-13.0, 3.6, 1.6, 0.5, 0.95), (-13.0, -3.6, 1.6, 0.5, 0.95)):
        base = F(x) if x > BREAK else D(x)
        prism(s, [(x - a / 2, y - b / 2), (x + a / 2, y - b / 2), (x + a / 2, y + b / 2), (x - a / 2, y + b / 2)], base, base + h, deep, deep)
    for x in (40.6, 31.8, -21.4, -29.0, -46.0):
        base = F(x) if x > BREAK else D(x)
        s.rod((x, 0.9, base), (x, 0.9, base + 0.42), 0.46, 0.44, deep, 24)
        s.rod((x, 0.9, base + 0.42), (x, 0.9, base + 0.52), 0.50, 0.40, deep, 24)
    for x in (12.4, -9.9, -26.0):
        for y in (-3.55, 3.55):
            base = F(x) if x > BREAK else D(x)
            s.rod((x - 0.55, y, base + 0.55), (x + 0.55, y, base + 0.55), 0.22, 0.22, WIRE, 20)
            for u in (-0.55, 0.55):
                s.rod((x + u - 0.02, y, base + 0.55), (x + u + 0.02, y, base + 0.55), 0.42, 0.42, STEEL, 24)
    # Rails round every open edge
    for side in (-1, 1):
        rail(s, [(skin(x, F(x))[0], side * (float(wide(x)) - 0.10), F(x) + 0.02) for x in np.linspace(BREAK, 48.4, 60)])
        rail(s, [(skin(x, D(x))[0], side * (float(wide(x)) - 0.10), D(x) + 0.02) for x in np.linspace(-0.4, -48.0, 60)])


def bridge_british(s, b1, b2, b3):
    """The later British bridge, with its wedge-shaped wheelhouse."""
    prism(s, box(5.0, 17.2, 3.15, 0.0), b1 - 0.02, b2, DEEP)
    prism(s, box(4.6, 18.0, 4.35), b2, b2 + 0.07, PALE)
    for side in (-1, 1):
        screen(s, [(4.6, side * 4.35), (18.0, side * 4.35)][::-side], b2, b2 + 1.05, PALE)
    front = [(8.6, -3.05), (14.9, -3.05), (16.4, -2.0), (17.5, 0.0), (16.4, 2.0), (14.9, 3.05), (8.6, 3.05)]
    prism(s, front, b2, b3, DEEP)
    n = len(front)
    # The windows of the wheelhouse: brass-framed ports in a row
    for k in range(1, n - 2):
        (x0, y0), (x1, y1) = front[k], front[k + 1]
        L = hypot(x1 - x0, y1 - y0)
        nx, ny = (y1 - y0) / L, -(x1 - x0) / L
        for q in np.arange(0.40, L - 0.25, 0.62):
            x, y = x0 + (x1 - x0) * q / L, y0 + (y1 - y0) * q / L
            s.rod((x - nx * 0.05, y - ny * 0.05, b3 - 0.72), (x + nx * 0.035, y + ny * 0.035, b3 - 0.72), 0.215, 0.20, DEEP, 20)
            s.rod((x - nx * 0.05, y - ny * 0.05, b3 - 0.72), (x + nx * 0.040, y + ny * 0.040, b3 - 0.72), 0.165, 0.165, GLASS, 20)
    prism(s, [(x + 0.25 * (x > 9), y * 1.06) for x, y in front], b3, b3 + 0.07, DEEP)
    screen(s, [(x + 0.25 * (x > 9), y * 1.06) for x, y in front], b3, b3 + 1.25, DEEP, lean=0.05, inner=PALE)
    for side in (-1, 1):
        s.bar([(8.6, side * 3.2, b3), (8.6, side * 3.2, b3 + 2.3)], 0.06, 0.06, STEEL)
        s.bar([(16.6, side * 2.4, b3), (16.6, side * 2.4, b3 + 2.3)], 0.06, 0.06, STEEL)
        s.bar([(8.6, side * 3.2, b3 + 2.3), (16.6, side * 2.4, b3 + 2.3)], 0.05, 0.05, STEEL)
        # Signal lamps, flag lockers and the wings
        s.rod((13.6, side * 4.0, b2), (13.6, side * 4.0, b2 + 1.25), 0.05, 0.05, STEEL, 10)
        s.rod((13.6, side * 3.75, b2 + 1.42), (13.6, side * 4.25, b2 + 1.42), 0.27, 0.29, STEEL, 24)
        s.rod((13.6, side * 4.252, b2 + 1.42), (13.6, side * 4.256, b2 + 1.42), 0.25, 0.25, GLASS, 24)
        prism(s, [(6.0, side * 3.3 - 0.35), (8.0, side * 3.3 - 0.35), (8.0, side * 3.3 + 0.35), (6.0, side * 3.3 + 0.35)], b2 + 0.07, b2 + 1.35, PALE)
        for q in range(6):
            s.bar([(6.2 + q * 0.32, side * 3.67, b2 + 0.2), (6.2 + q * 0.32, side * 3.67, b2 + 1.25)], 0.26, 0.02, (CLOTH, HOLE)[q % 2], up=Vec(0, 1, 0))
        ladder(s, 9.4, side * 3.18, b2, b3)
        oerlikon(s, 5.9, side * 3.6, b2 + 0.05, 90 * side, 40)
    s.rod((14.6, 0, b3), (14.6, 0, b3 + 1.25), 0.16, 0.13, STEEL, 20)                      # the compass
    s.rod((14.6, 0, b3 + 1.25), (14.6, 0, b3 + 1.45), 0.17, 0.12, BRASS, 20)
    s.rod((10.6, 0, b3), (10.6, 0, b3 + 1.0), 0.9, 0.9, DEEP, 32)                          # the director and the rangefinder
    s.rod((10.6, 0, b3 + 1.0), (10.6, 0, b3 + 2.35), 1.15, 1.05, PALE, 32)
    s.rod((10.6, -1.9, b3 + 1.9), (10.6, 1.9, b3 + 1.9), 0.16, 0.16, DEEP, 16)
    for x in (9.95, 11.25):
        s.rod((x, 0, b3 + 2.34), (x, 0, b3 + 2.55), 0.22, 0.20, DEEP, 16)


def bridge_olga(s, b1, b2, b3):
    """Tall and narrow in front, dark but for a pale patch and a stripe; an open flag deck behind on posts, with a light gun on each side."""
    # Under the wheelhouse, a pale house with a row of scuttles
    prism(s, box(11.8, 17.3, 3.0), b1 - 0.02, b2, PALE)
    for side in (-1, 1):
        for x in (12.7, 13.9, 15.1, 16.3):
            s.rod((x, side * 2.97, b1 + 1.45), (x, side * 3.035, b1 + 1.45), 0.20, 0.19, PALE, 20)
            s.rod((x, side * 2.97, b1 + 1.45), (x, side * 3.042, b1 + 1.45), 0.15, 0.15, GLASS, 20)
    prism(s, box(5.4, 11.9, 1.9), b1 - 0.02, b2, DEEP)
    top = b3 + 1.25
    front = [(11.9, -2.95), (16.4, -2.95), (17.4, -2.0), (17.4, 2.0), (16.4, 2.95), (11.9, 2.95)]
    prism(s, front, b2, b3, DEEP)
    prism(s, front, b3, b3 + 0.06, DEEP)
    screen(s, front, b3 - 0.02, top, DEEP, lean=0.02, inner=PALE)
    # The pale patch on the port bow of it, and the stripe
    g = lambda q: s.grid(np.array(q), PALE, smooth=False)
    g([[(17.43, -0.2, b3 - 0.1), (17.43, 2.0, b3 - 0.1)], [(17.45, -0.2, top - 0.05), (17.45, 2.0, top - 0.05)]])
    g([[(17.42, 2.02, b3 - 0.1), (16.42, 2.98, b3 - 0.1)], [(17.44, 2.03, top - 0.05), (16.44, 3.0, top - 0.05)]])
    for side in (-1, 1):
        q = [[(12.75, side * 2.975, b2), (11.95, side * 2.975, b2)], [(12.75, side * 3.0, top - 0.02), (11.95, side * 3.0, top - 0.02)]]
        s.grid(np.array(q), PALE, flip=side < 0, smooth=False)
        for x in np.arange(12.9, 16.3, 0.66):
            s.rod((x, side * 2.90, b3 - 0.62), (x, side * 2.985, b3 - 0.62), 0.215, 0.20, DEEP, 20)
            s.rod((x, side * 2.90, b3 - 0.62), (x, side * 2.990, b3 - 0.62), 0.165, 0.165, GLASS, 20)
    for y in np.arange(-1.65, 1.7, 0.66):
        s.rod((17.35, y, b3 - 0.62), (17.435, y, b3 - 0.62), 0.215, 0.20, DEEP, 20)
        s.rod((17.35, y, b3 - 0.62), (17.440, y, b3 - 0.62), 0.165, 0.165, GLASS, 20)
    for x, y in ((12.4, -2.8), (12.4, 2.8), (16.5, -2.7), (16.5, 2.7)):                     # the frame of an awning
        s.rod((x, y, top), (x, y, top + 0.95), 0.03, 0.03, STEEL, 8)
    for y in (-2.8, 2.8):
        s.rod((12.4, y, top + 0.95), (16.5, y * 0.965, top + 0.95), 0.03, 0.03, STEEL, 8)
    for x in (12.4, 14.4, 16.5):
        s.rod((x, -2.75, top + 0.95), (x, 2.75, top + 0.95), 0.03, 0.03, STEEL, 8)
    s.rod((15.6, 0, b3), (15.6, 0, b3 + 1.25), 0.16, 0.13, STEEL, 20)                      # the compass
    s.rod((15.6, 0, b3 + 1.25), (15.6, 0, b3 + 1.45), 0.17, 0.12, BRASS, 20)
    s.rod((10.4, 0, b3 - 0.4), (10.4, 0, top + 0.35), 0.95, 0.95, DEEP, 32)                # the director
    s.rod((10.4, 0, top + 0.35), (10.4, 0, top + 1.55), 1.22, 1.12, PALE, 32)
    s.rod((10.4, -1.7, top + 1.0), (10.4, 1.7, top + 1.0), 0.15, 0.15, DEEP, 16)
    # The flag deck
    z = b2 + 0.25
    plan = [(4.6, -4.2), (11.9, -4.2), (11.9, 4.2), (4.6, 4.2)]
    prism(s, plan, z - 0.10, z, DEEP)
    n = len(s.v)
    s.v += [(x, y, z - 0.105) for x, y in plan]
    s.f.append((n + 3, n + 2, n + 1, n))
    s.m.append(DEEP)
    s.smooth.append(False)
    screen(s, [(11.9, 4.2), (4.6, 4.2), (4.6, -4.2), (11.9, -4.2)], z - 0.55, z + 1.25, DEEP, inner=PALE)
    prism(s, box(6.6, 11.9, 2.2), z, b3 + 0.25, DEEP)                                       # the wireless office
    rail(s, [(x, y, b3 + 0.25) for x, y in box(6.7, 11.8, 2.1)], True)
    for side in (-1, 1):
        for x in (4.8, 7.2, 9.5, 11.7):
            s.rod((x, side * 4.05, float(forecastle(x))), (x, side * 4.05, z - 0.1), 0.075, 0.075, DEEP, 12)
        oerlikon(s, 5.8, side * 3.2, z, 90 * side, 40)
        s.rod((11.0, side * 3.6, z), (11.0, side * 3.6, z + 1.45), 0.05, 0.05, STEEL, 10)   # signal lamps
        s.rod((11.0, side * 3.38, z + 1.62), (11.0, side * 3.86, z + 1.62), 0.27, 0.29, STEEL, 24)
        s.rod((11.0, side * 3.862, z + 1.62), (11.0, side * 3.866, z + 1.62), 0.25, 0.25, GLASS, 24)
        ladder(s, 11.2, side * 2.3, float(forecastle(11)), z)


def Vec(*a):
    from mathutils import Vector
    return Vector(a)


def masts(s, b2, olga):
    """Two pole masts, raked, the fore with its struts, look-out, two yards; the main a light tripod. Halyards, stays and the wireless between."""
    f0, f1 = (4.2, 0, b2 - 2.3), (2.4, 0, 28.8 if olga else 27.0)
    F = lambda z: f0[0] + (f1[0] - f0[0]) * (z - f0[2]) / (f1[2] - f0[2])
    s.rod(f0, (F(20.5), 0, 20.5), 0.19, 0.13, DEEP, 18)
    s.rod((F(19.6) + 0.18, 0, 19.6), (f1[0] + 0.18, 0, f1[2]), 0.085, 0.045, DEEP, 14)
    for side in (-1, 1):
        s.rod((1.9, side * 2.1, b2 - 2.3), (F(16.5), side * 0.1, 16.5), 0.11, 0.08, DEEP, 14)
    s.rod((F(17.2) + 0.55, 0, 17.0), (F(17.2) + 0.55, 0, 18.05), 0.44, 0.48, DEEP, 24)              # the look-out's barrel
    s.rod((F(17.2) + 0.55, 0, 18.051), (F(17.2) + 0.55, 0, 18.055), 0.45, 0.45, HOLE, 24)
    for z, w in ((20.3, 2.7), (f1[2] - 1.5, 2.1)):
        s.rod((F(z) + 0.22, -w, z - 0.12), (F(z) + 0.22, 0, z), 0.035, 0.055, DEEP, 10)
        s.rod((F(z) + 0.22, 0, z), (F(z) + 0.22, w, z - 0.12), 0.055, 0.035, DEEP, 10)
        for side in (-1, 1):
            rope(s, (F(z), side * w * 0.95, z), (F(z + 1.6), 0, z + 1.3))
    for side in (-1, 1):
        for k, y in enumerate((0.9, 1.4, 1.9, 2.4)):
            rope(s, (F(20.3) + 0.22, side * y, 20.2), (7.0 - 0.3 * k, side * (3.1 + 0.05 * k), b2 + 1.3), 0.10)
        for x, y in ((0.6, 4.7), (-1.6, 4.7), (3.4, 4.7)):
            rope(s, (F(19.8), 0, 19.8), (x, side * y, float(main_deck(-1)) + 0.2 if x < 3 else float(forecastle(4))), r=0.013)
    s.rod((F(22.6) + 0.1, 0, 22.4), (F(22.6) + 0.9, 0, 22.4), 0.02, 0.02, STEEL, 8)
    for k in range(24):                                                                             # the direction finder's frame
        a, b = 2 * pi * k / 24, 2 * pi * (k + 1) / 24
        s.rod((F(22.6) + 0.9, 0.42 * cos(a), 22.4 + 0.42 * sin(a)), (F(22.6) + 0.9, 0.42 * cos(b), 22.4 + 0.42 * sin(b)), 0.02, 0.02, STEEL, 6)
    z0 = float(main_deck(-33)) + 2.5
    m1 = 18.6 if olga else 14.6
    s.rod((-32.6, 0, z0), (-33.3, 0, m1), 0.13, 0.05, DEEP, 14)
    for side in (-1, 1):
        s.rod((-34.8, side * 1.5, z0), (-32.95, side * 0.08, z0 + 6.6), 0.08, 0.06, DEEP, 12)
        rope(s, (-33.1, 0, m1 - 1.2), (-30.8, side * 3.3, z0))
        rope(s, (-33.1, 0, m1 - 1.2), (-36.2, side * 3.3, z0))
    s.rod((-33.05, -1.7, m1 - 2.4), (-33.05, 1.7, m1 - 2.4), 0.045, 0.045, DEEP, 10)
    s.rod((-33.0, 0, z0 + 6.0), (-35.6, 0, z0 + 7.9), 0.05, 0.035, DEEP, 10)                         # the gaff
    top = (f1[0] + 0.2, 0, f1[2] - 1.6)
    for y in (-1.2, 1.2):
        rope(s, (top[0], y, top[2] + 0.1), (-33.05, y, m1 - 2.4), 0.9, 0.007, 30)
    rope(s, (F(20.5), 0, 20.5), (47.6, 0, float(forecastle(47.6)) + 0.1), 0.25, 0.012, 20)
    rope(s, (-33.2, 0, m1 - 0.4), (-47.5, 0, float(main_deck(-47)) + 0.1), 0.15, 0.010, 16)


def build(kind="olga"):
    s = Shell()
    hull(s)
    ports(s)
    upperworks(s, kind)
    name = {"olga": "Destroyer Vasilissa Olga", "intrepid": "Destroyer Intrepid"}[kind]
    o = bpy.data.objects.new(name, s.make(name, looks(kind)))
    b = o.modifiers.new("Worn edges", "BEVEL")
    b.width, b.segments, b.limit_method, b.angle_limit = 0.012, 1, "ANGLE", radians(50)
    return [o]


def olga():
    return build("olga")


def intrepid():
    return build("intrepid")


def torn(y, z, seed=0):
    """How far the break wanders fore and aft at a height and breadth of the hull: long tears, with short ones on them."""
    return 1.5 * sin(1.1 * z + 0.7 * y + seed) + 0.8 * sin(2.9 * z - 1.7 * y + 2.0 * seed) + 0.45 * sin(6.1 * z + 4.3 * y + 1.3) + 0.25 * sin(13.0 * z - 9.0 * y)


def broken(kind="olga", at=-22.0):
    """The ship in two, parted at the searchlight platform: (fore part, after part). The shape of the tear is invented."""
    import bmesh

    whole = build(kind)[0]
    whole.modifiers.clear()
    out = []
    for name, keep in (("fore part", 1), ("after part", -1)):
        g = bmesh.new()
        g.from_mesh(whole.data)
        near = lambda f: min(v.co.x for v in f.verts) < at + 4.5 and max(v.co.x for v in f.verts) > at - 4.5
        for axis, step, lo, hi in ((2, 0.38, -3.4, 7.0), (1, 0.7, -5.2, 5.2)):               # enough points along the break to tear at
            for q in np.arange(lo, hi, step):
                fs = [f for f in g.faces if near(f)]
                co, no = [0, 0, 0], [0, 0, 0]
                co[axis], no[axis] = float(q), 1
                bmesh.ops.bisect_plane(g, geom=list({e for f in fs for e in (*f.verts, *f.edges)}) + fs, plane_co=co, plane_no=no)
        for v in g.verts:
            v.co.x += torn(v.co.y, v.co.z, keep)
        bmesh.ops.bisect_plane(g, geom=[*g.verts, *g.edges, *g.faces], plane_co=(at, 0, 0), plane_no=(keep, 0, 0), clear_inner=True)
        for v in g.verts:
            d = (v.co.x - at) * keep                                                         # plates curl away from the blast
            v.co.x -= torn(v.co.y, v.co.z, keep)
            if d < 2.4:
                k = (1 - d / 2.4) ** 2
                c = 0.55 * k * (0.7 + sin(3.1 * v.co.z + 1.9 * v.co.y + keep))
                r = hypot(v.co.y, v.co.z - 1.0) + 1e-6
                v.co.y += c * v.co.y / r
                v.co.z += c * (v.co.z - 1.0) / r
        # Whatever stood on the lost part and is left in the air goes too.
        g.verts.ensure_lookup_table()
        seen = set()
        loose = []
        for v in g.verts:
            if v in seen:
                continue
            seen.add(v)
            part, todo = [v], [v]
            while todo:
                for e in todo.pop().link_edges:
                    for q in e.verts:
                        if q not in seen:
                            seen.add(q)
                            part.append(q)
                            todo.append(q)
            if max((q.co.x - at) * keep for q in part) < 3.6 and min(q.co.z for q in part) > MAIN + 0.35:
                loose += part
        bmesh.ops.delete(g, geom=loose, context="VERTS")
        me = bpy.data.meshes.new(f"{whole.name}, {name}")
        g.to_mesh(me)
        g.free()
        for m in whole.data.materials:
            me.materials.append(m)
        # What one looks in on: a bulkhead, two decks and the stumps of pipes, all burnt.
        s = Shell()
        x = at + keep * 3.1
        sect = [(float(skin(x, z)[1]), z) for z in np.linspace(-3.0, 2.7, 16)]
        line = [(b * 0.985, z) for b, z in sect] + [(-b * 0.985, z) for b, z in sect[::-1]]
        middle = np.array([(x, 0.0, 0.2)] * len(line))
        s.grid(np.stack([np.array([(x, b, z) for b, z in line]), middle]), SOOT)
        for z in (0.55, -1.6):
            b = float(skin(x, z)[1]) * 0.97
            e = [at + keep * (0.4 + 0.9 * abs(sin(3.7 * k + z))) for k in range(15)]
            y = np.linspace(-b, b, 15)
            s.grid(np.stack([np.stack([np.full(15, x), y, np.full(15, z)], 1), np.stack([np.array(e), y, z - 0.35 * np.abs(np.sin(2.3 * y))], 1)]), SOOT)
        for k in range(16):
            y, z = 3.9 * sin(2.4 * k), -2.0 + 4.2 * ((k * 0.618) % 1)
            s.rod((x, y, z), (at + keep * (0.2 + 1.6 * ((k * 0.37) % 1)), y * 1.05, z + 0.5 * sin(k)), 0.07, 0.06, SOOT, 8)
        inside = s.make(f"{name} inside", looks(kind))
        a, b = bpy.data.objects.new(me.name, me), bpy.data.objects.new(inside.name, inside)
        b.parent = a
        out.append((a, b))
    bpy.data.objects.remove(whole)
    return out
