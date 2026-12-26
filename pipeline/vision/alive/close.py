"""Close pictures of small things: basil on the quay, a loaf on a wall, coffee on a café table, the end of a cement path in a field. Real lens blur, the real place behind, the wind.

BL close.py what first last [w=1920] [samples=48] [step=1] [out=folder]"""

import sys
import math
import os
from place import OUT  # first: it says where the others are
import bpy
import numpy as np
import random
from mathutils import Matrix, Vector
from pathlib import Path
import light
import cement
import life
import machines
import shoot
import materials as M

FPS = 24

# what, seconds, day, hour, sky, the way the lens looks on the map, where it stands and looks (metres from the thing), lens, stop, drift over the shot
WHAT = dict(
    basil=dict(
        sec=9, day="1943-09-26", hour=8.4, sky="blue", face=205, at=(-0.10, -0.55, 0.074), to=(0.030, 0.02, 0.036), lens=62, stop=2.8, by=(0.07, 0.035, 0.012), top="stone", pano="basil"
    ),
    loaf=dict(sec=9, day="1943-11-20", hour=15.2, sky="clear", face=196, at=(0.16, -0.92, 0.27), to=(0.0, 0.02, 0.050), lens=70, stop=2.8, by=(-0.09, 0.03, 0.0), top="wall", pano="loaf"),
    cement=dict(
        sec=8, hour=7.7, sky="clear", face=197, at=(-0.42, -1.00, 0.36), to=(0.06, 0.52, 0.085), lens=30, stop=3.2, by=(0.07, 0.14, -0.04), top=None, pano="cement"
    ),
    cafe=dict(
        sec=6, hour=17.2, sky="clear low", face=235, at=(-0.30, -1.05, 0.27), to=(0.02, 0.0, 0.085), lens=75, stop=2.4, by=(0.08, 0.02, 0.015), top="marble", pano="cafe"
    ),
)


MOVES = dict(cafe="Paper", cement="Grass")  # where not everything stirs in the wind


def coping(kind):
    """What the thing lies on: the quay's stone edge, a limewashed wall, or a round marble table."""
    k = life.Kit()
    if kind == "marble":
        top = M.stone("Table marble", "e6e2da", "b9b4aa", 0.22, 7.0)
        rim = life.metal("Table rim", "b9b3a6", 0.25)
        r = 0.31
        k.turned([(0, 0), (r - 0.006, 0), (r, -0.006), (r, -0.024), (r - 0.01, -0.028)], top, n=96)
        k.turned([(r + 0.001, -0.004), (r + 0.005, -0.006), (r + 0.005, -0.026), (r + 0.001, -0.028)], rim, n=96)
        k.turned([(0.02, -0.03), (0.02, -0.72)], life.iron("Table leg", "1d1c1a") if callable(getattr(life, "iron", None)) else rim, n=20)
        return [k.object("Table", 40)]

    def near(full, one="b9ad95", two="98896f"):
        """Worn limestone as it looks from a hand's breadth: grains, pits, a little salt."""
        t = M.Tree(full)
        at = t.place()
        big, mid, fine = t.noise(at, 4, 5, 0.6), t.noise(at, 38, 6, 0.65), t.noise(at, 620, 3, 0.6)
        pit = t.add("ShaderNodeTexVoronoi")
        pit.inputs["Scale"].default_value = 210
        t.link(at, pit.inputs["Vector"])
        hole = t.ramp(pit.outputs[0], 0.30, 0.06)
        c = t.mix(M.srgb(one), M.srgb(two), t.ramp(big.outputs[0], 0.30, 0.75))
        c = t.mix(c, M.srgb("d8d0bd"), t.ramp(mid.outputs[0], 0.55, 0.85))
        c = t.mix(c, M.srgb("6f6350"), t.ramp(fine.outputs[0], 0.58, 0.95))
        s = t.shader(None, 0.88)
        t.links.new(c, s.inputs["Base Color"])
        t.link(t.bump(fine.outputs[0], 0.30, 0.0006, t.bump(mid.outputs[0], 0.35, 0.0030)), s.inputs["Normal"])
        return t.mat

    look = life.pick("Stone close", near) if kind == "stone" else M.plaster("Limewash", "e9e2d2", 0.92, 1.6, 0.6)
    lo, hi, w = -3.0, 3.0, (0.42 if kind == "stone" else 0.24)
    e = 0.018 if kind == "stone" else 0.012
    rnd = np.random.default_rng(5)
    u = np.concatenate([np.linspace(-w, -w + e, 7), np.linspace(-w + e, w - e, 60)[1:-1], np.linspace(w - e, w, 7)])
    x = np.linspace(lo, hi, 420)
    X, U = np.meshgrid(x, u, indexing="ij")
    d = np.minimum(U + w, w - U)
    Z = np.where(d < e, -(e - np.sqrt(np.clip(e * e - (e - np.clip(d, 0, e)) ** 2, 0, None))), 0)
    f = lambda a, s: sum(np.sin(X * p * s + q) * np.sin(U * r * s + t) * m for p, q, r, t, m in rnd.uniform([3, 0, 3, 0, 0.4], [19, 6, 19, 6, 1], (14, 5))) * a / 4
    Z = Z + f(0.0012 if kind == "stone" else 0.0022, 1) + f(0.0005, 4.1)
    P = np.stack([X, U, Z], 2)
    down = P[:, :1] * [1, 1, 0] + [0, 0, -1.4]
    far = P[:, -1:] * [1, 1, 0] + [0, 0, -1.4]
    k.grid(np.concatenate([down, P, far], 1), look)
    o = k.object("Coping", 60)
    return [o]


def cafe():
    """An afternoon on the front: an espresso, a glass of red bitter, the eight-sided pot of 1933, the paper folded under the saucer."""
    k = Kit = life.Kit()
    china, alu, dark, coffee = (
        machines.flat("China", "efece4", 0.12),
        life.metal("Cast aluminium", "b9b8b4", 0.30),
        machines.flat("Bakelite", "17130f", 0.28),
        machines.flat("Coffee", "2a1509", 0.10),
    )
    # saucer, cup, handle, spoon
    c = (-0.055, -0.045, 0)
    k.turned(
        [(0, 0.004), (0.030, 0.004), (0.034, 0.006), (0.058, 0.012), (0.0625, 0.0155), (0.0620, 0.0170), (0.057, 0.0145), (0.034, 0.0085), (0.0, 0.0075)], china, c, n=64
    )
    k.turned(
        [
            (0.017, 0.008),
            (0.0185, 0.010),
            (0.020, 0.022),
            (0.0300, 0.040),
            (0.0325, 0.056),
            (0.0318, 0.0570),
            (0.0305, 0.0560),
            (0.0282, 0.040),
            (0.0180, 0.0155),
            (0, 0.013),
        ],
        china,
        c,
        n=64,
    )
    k.turned([(0, 0.0455), (0.0288, 0.0455)], coffee, c, n=48)
    k.tube(life.spline([(c[0] + 0.0285, c[1], 0.050), (c[0] + 0.049, c[1], 0.049), (c[0] + 0.050, c[1], 0.032), (c[0] + 0.0245, c[1], 0.026)], 18), 0.0032, china, 10)
    steel = life.metal("Spoon", "c9c7c2", 0.16)
    k.tube(np.array([(c[0] - 0.044, c[1] - 0.050, 0.0195), (c[0] - 0.015, c[1] - 0.055, 0.0185), (c[0] + 0.020, c[1] - 0.052, 0.0165)]), 0.0016, steel, 8)
    k.turned([(0, -0.0022), (0.006, -0.0012), (0.0085, 0.0010), (0.0078, 0.0012), (0.0055, -0.0004), (0, -0.0014)], steel, (c[0] + 0.030, c[1] - 0.051, 0.0168), n=20)
    # the pot, eight-sided, waisted, with its black handle and knob
    q = (0.105, 0.060, 0)

    def eight(pro, look):
        a = np.arange(8) * math.pi / 4 + 0.2
        k.grid(np.array([[(q[0] + r / math.cos(math.pi / 8) * math.cos(t), q[1] + r / math.cos(math.pi / 8) * math.sin(t), z) for t in a] for r, z in pro]), look, True)

    eight([(0.0, 0.001), (0.041, 0.001), (0.0425, 0.003), (0.0355, 0.060), (0.0350, 0.062)], alu)
    k.turned([(0.0350, 0.061), (0.0372, 0.062), (0.0372, 0.074), (0.0340, 0.075)], alu, q, n=48)
    eight([(0.0305, 0.074), (0.0400, 0.128), (0.0405, 0.132), (0.0385, 0.1325)], alu)
    eight([(0.0410, 0.1325), (0.0400, 0.1365), (0.012, 0.149), (0, 0.1495)], alu)
    k.turned([(0.0045, 0.149), (0.005, 0.153), (0.0085, 0.157), (0.0095, 0.163), (0.007, 0.168), (0, 0.169)], dark, q, n=24)
    w = np.array([math.cos(0.2 + math.pi / 8 - 0.5), math.sin(0.2 + math.pi / 8 - 0.5), 0])
    p = np.array(q)
    k.tube(
        life.spline([p + w * 0.040 + [0, 0, 0.126], p + w * 0.066 + [0, 0, 0.130], p + w * 0.076 + [0, 0, 0.112], p + w * 0.066 + [0, 0, 0.078]], 20),
        0.0055,
        dark,
        10,
        flat=0.7,
    )
    k.tube(life.spline([p - w * 0.037 + [0, 0, 0.112], p - w * 0.050 + [0, 0, 0.128], p - w * 0.053 + [0, 0, 0.134]], 10), 0.0085, alu, 10, flat=0.7)
    pot = k.object("Café", 32)
    out = [pot]
    # glass and what is in it
    g = life.Kit()
    clear = M.glass("Tumbler")
    t = (0.020, -0.115, 0)
    g.turned([(0, 0.0005), (0.024, 0.0005), (0.0255, 0.002), (0.0315, 0.098), (0.0308, 0.0985), (0.0298, 0.098), (0.0238, 0.009), (0, 0.008)], clear, t, n=64)
    out.append(g.object("Glass", 50))
    b = life.Kit()

    def red(full):
        t_ = M.Tree(full)
        s = t_.shader(M.srgb("c8160c"), 0.02)
        s.inputs["Transmission Weight"].default_value = 1
        s.inputs["IOR"].default_value = 1.34
        return t_.mat

    b.turned([(0, 0.0083), (0.0236, 0.0093), (0.0276, 0.0600), (0.0270, 0.0604), (0, 0.0604)], life.pick("Bitter", red), t, n=64)
    out.append(b.object("Drink", 50))
    # the newspaper: folded twice, plain grey columns, one corner lifting
    n = life.Kit()
    sheet = machines.flat("Newsprint", "cfc7b4", 0.85)
    ink = machines.flat("Newsprint ink", "6a655c", 0.85)
    U, V = np.meshgrid(np.linspace(-0.5, 0.5, 60), np.linspace(-0.5, 0.5, 60), indexing="ij")
    a = 0.42
    for l in range(4):
        x, y = U * 0.20, V * 0.145
        z = 0.0006 + l * 0.0011 + 0.006 * np.clip(U * 2 - 0.55, 0, 1) ** 2 * (l + 1) / 2
        n.grid(
            np.stack([-0.130 + x * math.cos(a) - y * math.sin(a), 0.085 + x * math.sin(a) + y * math.cos(a), z], 2),
            (lambda i, j: ink if (i % 12 > 1 and j % 2 == 0 and j > 8) or (3 < j < 8 and i % 7) else sheet) if l == 3 else sheet,
        )
    out.append(n.object("Paper", 60))
    return out


def main():
    av = [x for x in sys.argv[1:] if "=" not in x]
    opt = dict(x.split("=", 1) for x in sys.argv[1:] if "=" in x)
    what, first, last = av[0], int(av[1]), int(av[2])
    q = WHAT[what]
    w = int(opt.get("w", 1920))
    out = Path(opt.get("out", OUT / "still_life" / what))
    out.mkdir(parents=True, exist_ok=True)
    face = float(opt.get("face", q["face"]))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    light.setup(sc)
    light.light(sc, q.get("day", "1938-04-21"), q["hour"], q["sky"], turn=-face)
    pano = OUT / f"probes/{q['pano']}.ball.npz"
    if pano.exists():
        d = np.load(pano)
        a = d["rgb"].astype(np.float32)
        h, w_ = a.shape[:2]
        im = bpy.data.images.new("Bay", w_, h, float_buffer=True, alpha=False)
        im.colorspace_settings.name = "Linear Rec.709"
        px = np.ones((h, w_, 4), np.float32)
        px[..., :3] = np.minimum(a[::-1], 60)
        im.pixels.foreach_set(px.ravel())
        im.update()
        wd = bpy.data.worlds.new("Bay")
        wd.use_nodes = True
        n, l = wd.node_tree.nodes, wd.node_tree.links
        t = n.new("ShaderNodeTexEnvironment")
        t.image = im
        l.new(t.outputs[0], n["Background"].inputs[0])
        tc, mp_ = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeMapping")
        mp_.inputs["Rotation"].default_value[2] = -math.radians(face)
        l.new(tc.outputs["Generated"], mp_.inputs[0])
        l.new(mp_.outputs[0], t.inputs[0])
        sc.world = wd
    thing = dict(basil=machines.basil, loaf=machines.loaf, cafe=cafe, cement=cement.cement)[what]()
    for o in (coping(q["top"]) if q["top"] else []) + thing:
        sc.collection.objects.link(o)
    # the sea beyond, for the light that moves on it
    me = bpy.data.meshes.new("Sea")
    y0 = 0.5 if q["top"] == "stone" else 5 if q["top"] else 59  # the field has none
    me.from_pydata([(-300, y0, -2.0), (300, y0, -2.0), (300, 60, -2.0), (-300, 60, -2.0)], [], [(0, 1, 2, 3)])
    m = bpy.data.materials.new("Sea")
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    b = N["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.010, 0.045, 0.070, 1)
    b.inputs["Roughness"].default_value = 0.06
    g = N.new("ShaderNodeNewGeometry")
    no = N.new("ShaderNodeTexNoise")
    no.noise_dimensions = "4D"
    no.inputs["Scale"].default_value = 1.5
    no.inputs["Detail"].default_value = 4
    bu = N.new("ShaderNodeBump")
    bu.inputs["Strength"].default_value = 0.55
    bu.inputs["Distance"].default_value = 0.10
    L.new(g.outputs["Position"], no.inputs["Vector"])
    L.new(no.outputs[0], bu.inputs["Height"])
    L.new(bu.outputs[0], b.inputs["Normal"])
    me.materials.append(m)
    sea = bpy.data.objects.new("Sea", me)
    sc.collection.objects.link(sea)
    c = bpy.data.cameras.new("Eye")
    eye = bpy.data.objects.new("Eye", c)
    sc.collection.objects.link(eye)
    sc.camera = eye
    c.sensor_width = 36
    c.lens = q["lens"]
    c.clip_start, c.clip_end = 0.02, 5000
    c.dof.use_dof = True
    c.dof.aperture_fstop = q["stop"]
    c.dof.aperture_blades = 9
    r, cy = sc.render, sc.cycles
    r.engine = "CYCLES"
    shoot.device(sc)
    r.fps = FPS
    r.resolution_x, r.resolution_y = w, w * 9 // 16
    r.resolution_percentage = 100
    cy.samples = int(opt.get("samples", 48))
    cy.use_adaptive_sampling = True
    cy.adaptive_threshold = 0.03
    cy.use_denoising = True
    cy.denoiser = "OPENIMAGEDENOISE"
    cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces, cy.transmission_bounces = 8, 3, 4, 8
    r.use_persistent_data = True
    r.threads_mode = "FIXED"
    r.threads = int(opt.get("threads", os.cpu_count()))
    r.film_transparent = False
    r.use_motion_blur = False
    ims = r.image_settings
    ims.file_format, ims.color_mode, ims.color_depth, ims.exr_codec = "OPEN_EXR", "RGB", "16", "ZIP"
    import OpenEXR

    def exr(path):
        with OpenEXR.File(str(path), separate_channels=True) as f:
            ch = f.channels()
            return np.stack([np.array(ch[x].pixels) for x in "RGB"], 2)

    move = {o.name: (o, np.array([v.co for v in o.data.vertices])) for o in thing if what not in MOVES or o.name.startswith(MOVES[what])}
    at0, to0, by = (np.array(q[k], float) for k in ("at", "to", "by"))
    T = q["sec"]
    for f in range(first, last, int(opt.get("step", 1))):
        done = out / f"{f:04d}.npz"
        if done.exists():
            continue
        t = f / FPS
        e = t / T - 0.5
        gust = 0.55 + 0.45 * math.sin(t * 0.8 + 1) * math.sin(t * 0.37 + 0.4)
        for o, P in move.values():
            Q = P.copy()
            X, Y, Z = P.T
            if what == "basil":
                k = np.clip((X - 0.012) / 0.14, 0, 1.2) ** 1.7
                ph = X * 31 + Y * 47 + Z * 29
                Q[:, 1] += k * gust * (0.0050 * np.sin(t * 7.3 + ph) + 0.0035 * np.sin(t * 8.6 + ph * 1.7) + 0.0028 * np.sin(t * 2.6))
                Q[:, 2] += k * gust * (0.0060 * np.sin(t * 6.1 + ph * 0.8 + 1) + 0.0038 * np.sin(t * 9.4 + ph * 1.3) + 0.0030)
            elif what == "cement":
                k = np.clip(Z / 0.10, 0, 1.6) ** 1.8
                Q[:, 0] += k * gust * (0.0065 + 0.0045 * np.sin(t * 5.2 + X * 4 + Y * 7) + 0.0018 * np.sin(t * 11.3 + X * 61 + Y * 37))
                Q[:, 1] += k * gust * 0.0030 * np.sin(t * 6.3 + X * 5 + Y * 9 + 1)
            else:
                R_ = np.hypot(X, Y)
                k = (
                    np.clip((R_ - 0.24) / 0.28, 0, 1) ** 1.6
                    if what == "loaf"
                    else np.clip(X + 0.06, 0, 0.1) * 0 + np.clip((X * 0.91 + Y * 0.41 + 0.04) / 0.07, 0, 1) ** 2 * 0.5
                )
                Q[:, 2] += k * gust * (0.012 * (1 + np.sin(t * 3.1 + X * 9 + Y * 6)) + 0.004 * np.sin(t * 8.3 + X * 23)) * (P[:, 2] < 0.09)
            o.data.vertices.foreach_set("co", Q.astype(np.float32).ravel())
            o.data.update()
        no.inputs["W"].default_value = t * 0.9
        p = at0 + by * e
        look = to0 + by * e * 0.35
        eye.location = Vector(p)
        eye.rotation_euler = (Vector(look) - Vector(p)).to_track_quat("-Z", "Y").to_euler()
        c.dof.focus_distance = float(np.linalg.norm(p - np.array([*(to0 + dict(loaf=[0, -0.12, 0.02], cement=[-0.02, -0.46, -0.06]).get(what, [0.0, -0.02, 0.0]))])))
        sc.frame_set(f + 1)
        r.filepath = str(out / f"{f:04d}")
        bpy.ops.render.render(write_still=True)
        g_ = out / f"{f:04d}.exr"
        a = exr(g_)
        np.savez(done, rgb=np.asarray(a, np.float16)[..., :3])
        g_.unlink()
        print("STILL", what, f, flush=True)


main()
