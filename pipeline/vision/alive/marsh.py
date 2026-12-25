"""The bay before the town: reeds and standing water at first light. A small scene of its own, moved by the wind frame by frame.

BL marsh.py first last [w=1920] [samples=32] [step=1] [out=folder]"""

import sys
import math
import json
from place import OUT  # first: it says where the others are
import bpy
import numpy as np
from mathutils import Matrix, Vector
from pathlib import Path
import light
import shoot

rng = np.random.default_rng(7)
SEC, FPS = 11, 24


def mat(name, col, rough=0.6, through=0.0, noise=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    b = N["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = 0.3
    if noise:
        o = N.new("ShaderNodeObjectInfo")
        r = N.new("ShaderNodeMix")
        r.data_type = "RGBA"
        r.inputs[6].default_value = (*[c * (1 - noise) for c in col], 1)
        r.inputs[7].default_value = (*[min(1, c * (1 + noise)) for c in col], 1)
        L.new(o.outputs["Random"], r.inputs[0])
        L.new(r.outputs[2], b.inputs["Base Color"])
    if through:
        t = N.new("ShaderNodeBsdfTranslucent")
        t.inputs[0].default_value = (*[min(1, c * 1.35) for c in col], 1)
        x = N.new("ShaderNodeMixShader")
        x.inputs[0].default_value = through
        out = N["Material Output"]
        L.new(b.outputs[0], x.inputs[1])
        L.new(t.outputs[0], x.inputs[2])
        L.new(x.outputs[0], out.inputs[0])
    return m


def reed(k):
    """A clump of common reed: canes, long leaves that turn down at the tip, and feathery heads. Returns points, quads, material, and how freely each point swings."""
    r = np.random.default_rng(k)
    P, F, M_, H = [], [], [], []
    n = 0

    def strip(c, w, side, m, h):
        nonlocal n
        q = np.stack([c - side * w[:, None] / 2, c + side * w[:, None] / 2], 1).reshape(-1, 3)
        P.append(q)
        H.append(np.repeat(h, 2))
        a = np.arange(len(c) - 1) * 2 + n
        F.extend(np.stack([a, a + 1, a + 3, a + 2], 1).tolist())
        M_.extend([m] * (len(c) - 1))
        n += len(q)

    for _ in range(int(r.integers(9, 16))):
        x, y = r.normal(0, 0.16, 2)
        tall = r.uniform(1.5, 2.9)
        lean = r.normal(0, 0.10, 2)
        u = np.linspace(0, 1, 12)
        c = np.stack([x + lean[0] * tall * u**1.6, y + lean[1] * tall * u**1.6, tall * u], 1)
        wd = np.linspace(0.0085, 0.0035, 12)
        for an in (0, np.pi / 2):
            strip(c, wd, np.array([np.cos(an), np.sin(an), 0]), 0, c[:, 2])
        for j in range(int(r.integers(5, 9))):
            z = r.uniform(0.25, 0.92)
            b = np.array([np.interp(z, u, c[:, q]) for q in range(3)])
            an = r.uniform(0, 6.28)
            L = r.uniform(0.28, 0.55)
            v = np.linspace(0, 1, 9)
            out = L * (v - 0.18 * v**3)
            up = L * (0.75 * v - (0.75 + r.uniform(0, 0.7)) * v**2.2)
            d = np.array([np.cos(an), np.sin(an), 0])
            s = np.array([-d[1], d[0], 0])
            strip(
                b + d * out[:, None] + np.array([0, 0, 1]) * up[:, None], 0.021 * np.sin(np.pi * np.clip(v * 0.9 + 0.1, 0, 1)) ** 0.7 + 0.0008, s, 1, b[2] + up + 0.25 * v
            )
        if r.random() < 0.72:  # the head: many thin sprays, all falling to one side
            t = c[-1]
            an = r.uniform(0, 6.28)
            lee = np.array([np.cos(an), np.sin(an), 0]) * 0.5
            for j in range(26):
                h0 = r.uniform(0, 0.26)
                a2 = r.uniform(0, 6.28)
                d = np.array([np.cos(a2), np.sin(a2), 0]) * 0.5 + lee
                v = np.linspace(0, 1, 5)
                L = r.uniform(0.06, 0.13) * (1.15 - h0 * 2)
                cc = t + np.array([0, 0, h0]) + d * (L * v)[:, None] * 0.7 + np.array([0, 0, 1]) * (L * (0.9 * v - 0.7 * v**2))[:, None]
                s = np.cross(d, [0, 0, 1])
                s /= np.linalg.norm(s) + 1e-9
                strip(cc, np.linspace(0.0045, 0.0015, 5), s, 2, cc[:, 2])
    return np.concatenate(P), np.array(F), np.array(M_), np.concatenate(H)


def main():
    av = [x for x in sys.argv[1:] if "=" not in x]
    opt = dict(x.split("=", 1) for x in sys.argv[1:] if "=" in x)
    first, last = int(av[0]), int(av[1])
    w = int(opt.get("w", 1920))
    out = Path(opt.get("out", OUT / "marsh"))
    out.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    light.setup(sc)
    face = float(opt.get("face", 105))
    pano = OUT / "probes/marsh.ball.npz"
    light.light(sc, "1938-04-21", float(opt.get("hour", 6.3)), opt.get("sky", "clear low"), turn=-face)
    if pano.exists():  # the real hills round the bay, taken from the town model
        d = np.load(pano)
        a = d["rgb"].astype(np.float32)
        h, w_ = a.shape[:2]
        im = bpy.data.images.new("Bay", w_, h, float_buffer=True, alpha=False)
        im.colorspace_settings.name = "Linear Rec.709"
        px = np.ones((h, w_, 4), np.float32)
        px[..., :3] = a[::-1]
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
        far = OUT / "probes/marshfar.ball.npz"
        if far.exists():  # the far shore again, sharper, over the part of the sky the lens takes in
            u0, u1, v0, v1 = 0.42, 0.66, 0.456, 0.622
            e = np.load(far)["rgb"].astype(np.float32)
            h, w_ = e.shape[:2]
            i2 = bpy.data.images.new("Shore", w_, h, float_buffer=True, alpha=False)
            i2.colorspace_settings.name = "Linear Rec.709"
            px = np.ones((h, w_, 4), np.float32)
            px[..., :3] = e[::-1]
            i2.pixels.foreach_set(px.ravel())
            i2.update()

            def m1(op, a, b=None):
                q = n.new("ShaderNodeMath")
                q.operation = op
                for k_, x_ in enumerate((a, b)):
                    if x_ is None:
                        continue
                    if hasattr(x_, "node"):
                        l.new(x_, q.inputs[k_])
                    else:
                        q.inputs[k_].default_value = x_
                return q.outputs[0]

            nz = n.new("ShaderNodeVectorMath")
            nz.operation = "NORMALIZE"
            l.new(mp_.outputs[0], nz.inputs[0])
            sp = n.new("ShaderNodeSeparateXYZ")
            l.new(nz.outputs[0], sp.inputs[0])
            x_, y_, z_ = sp.outputs
            uu = m1("SUBTRACT", 0.5, m1("DIVIDE", m1("ARCTAN2", y_, x_), 2 * math.pi))
            vv = m1("SUBTRACT", 1.0, m1("DIVIDE", m1("ARCCOSINE", z_), math.pi))
            cb = n.new("ShaderNodeCombineXYZ")
            l.new(m1("DIVIDE", m1("SUBTRACT", uu, u0), u1 - u0), cb.inputs[0])
            l.new(m1("DIVIDE", m1("SUBTRACT", vv, v0), v1 - v0), cb.inputs[1])
            t2 = n.new("ShaderNodeTexImage")
            t2.image = i2
            t2.extension = "CLIP"
            l.new(cb.outputs[0], t2.inputs[0])
            mx = n.new("ShaderNodeMix")
            mx.data_type = "RGBA"
            l.new(t2.outputs["Alpha"], mx.inputs["Factor"])
            l.new(t.outputs[0], mx.inputs[6])
            l.new(t2.outputs["Color"], mx.inputs[7])
            l.new(mx.outputs[2], n["Background"].inputs[0])
    cane, leaf, head = (
        mat("Cane", (0.33, 0.27, 0.13), 0.5, 0.15, 0.25),
        mat("Reed leaf", (0.16, 0.20, 0.055), 0.5, 0.45, 0.35),
        mat("Reed head", (0.36, 0.27, 0.19), 0.8, 0.5, 0.25),
    )
    kinds = []
    for k in range(18):
        P, F, M_, H = reed(k)
        me = bpy.data.meshes.new(f"Reed{k}")
        me.from_pydata(P.tolist(), [], F.tolist())
        [me.materials.append(m) for m in (cane, leaf, head)]
        me.polygons.foreach_set("material_index", M_.astype(np.int32))
        me.attributes.new("velocity", "FLOAT_VECTOR", "POINT")
        me.update()
        kinds.append((me, P, H, rng.uniform(0, 6.28, 3)))
    # the water's edge wanders; reeds stand thick along both sides and thin in the middle
    CUTS = [(-3, 4.2), (4.2, 8.5), (8.5, 17), (17, 400)]
    cam0 = np.array([float(x) for x in opt.get("at", "0.15,-1.2,1.05").split(",")])
    to0 = np.array([float(x) for x in opt.get("to", "0.55,14,1.55").split(",")])
    lead = lambda y: 1.1 * np.sin(y * 0.19 + 0.3) + 0.35 * np.sin(y * 0.63)
    n = 0
    stand = []
    while n < 5200:
        y = 90 * rng.random() ** 1.7 - 1.0
        x = rng.uniform(-1, 1) * (5 + y * 0.95)
        gap = 1.05 + 0.075 * y
        far = abs(x - lead(y)) - gap
        if far < 0 or (y < 2.4 and abs(x) < 1.25) or rng.random() > min(1, 0.22 + far * 0.5):
            continue
        o = bpy.data.objects.new("r", kinds[rng.integers(18)][0])
        s = rng.uniform(0.70, 1.12) * min(1, 0.55 + far * 0.3)
        o.location = (x, y, -0.05)
        o.scale = (s, s, s)
        o.rotation_euler = (0, 0, rng.uniform(-3, 3))
        sc.collection.objects.link(o)
        n += 1
        stand.append((y, o))
    # still water with the smallest of ripples, over dark mud
    me = bpy.data.meshes.new("Water")
    me.from_pydata([(-400, -30, 0), (400, -30, 0), (400, 900, 0), (-400, 900, 0)], [], [(0, 1, 2, 3)])
    m = mat("Water", (0.018, 0.020, 0.014), 0.03)
    N, L = m.node_tree.nodes, m.node_tree.links
    b = N["Principled BSDF"]
    b.inputs["Specular IOR Level"].default_value = 0.5
    g = N.new("ShaderNodeNewGeometry")
    mp = N.new("ShaderNodeMapping")
    mp.name = "Run"
    no = N.new("ShaderNodeTexNoise")
    no.noise_dimensions = "4D"
    no.name = "Rip"
    no.inputs["Scale"].default_value = 3.2
    no.inputs["Detail"].default_value = 3
    no.inputs["Roughness"].default_value = 0.45
    bu = N.new("ShaderNodeBump")
    bu.inputs["Strength"].default_value = 0.10
    bu.inputs["Distance"].default_value = 0.05
    mp.inputs["Scale"].default_value = (1, 0.45, 1)
    L.new(g.outputs["Position"], mp.inputs[0])
    L.new(mp.outputs[0], no.inputs[0])
    L.new(no.outputs[0], bu.inputs["Height"])
    L.new(bu.outputs[0], b.inputs["Normal"])
    me.materials.append(m)
    wat = bpy.data.objects.new("Water", me)
    sc.collection.objects.link(wat)
    # a breath of mist low over the water
    c = bpy.data.cameras.new("Eye")
    eye = bpy.data.objects.new("Eye", c)
    sc.collection.objects.link(eye)
    sc.camera = eye
    c.sensor_width = 36
    c.lens = float(opt.get("lens", 28))
    c.clip_end = 5000
    c.dof.use_dof = True
    c.dof.focus_distance = 9
    c.dof.aperture_fstop = 2.8
    r, cy = sc.render, sc.cycles
    r.engine = "CYCLES"
    shoot.device(sc)
    r.fps = FPS
    r.resolution_x, r.resolution_y = w, w * 9 // 16
    cy.samples = int(opt.get("samples", 32))
    cy.use_adaptive_sampling = True
    cy.adaptive_threshold = 0.04
    cy.use_denoising = opt.get("clean", "1") == "1"
    cy.denoiser = "OPENIMAGEDENOISE"
    cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces, cy.transmission_bounces, cy.transparent_max_bounces = 6, 3, 3, 4, 8
    cy.sample_clamp_indirect = 6
    r.use_motion_blur = True
    r.motion_blur_shutter = 0.45
    r.threads_mode, r.threads = "FIXED", int(opt.get("threads", 4))
    r.use_persistent_data = False
    ims = r.image_settings
    ims.file_format, ims.color_depth, ims.exr_codec = "OPEN_EXR", "16", "ZIP"
    r.use_motion_blur = False
    wide = float(opt.get("wide", 1.0))
    c.lens /= wide
    r.resolution_x, r.resolution_y = round(w * wide / 2) * 2, round(w * wide * 9 / 32) * 2
    sc.view_layers[0].use_pass_z = True
    r.film_transparent = True
    for me, P, H, q in kinds:  # leaning a little with the wind already
        o = P.copy()
        o[:, 0] += 0.10 * (H / 2.6) ** 1.8
        me.vertices.foreach_set("co", o.astype(np.float32).ravel())
        me.update()
    p = cam0
    eye.location = Vector(p)
    eye.rotation_euler = (Vector(to0) - Vector(p)).to_track_quat("-Z", "Y").to_euler()
    ims.file_format = "OPEN_EXR_MULTILAYER"
    ims.color_mode = "RGBA"
    from layer import planes

    for k in range(first, last):
        done = out / f"slice{k}.npz"
        if done.exists():
            continue
        lo, hi = CUTS[k] if opt.get("whole") != "1" else (-9, 999)
        for y, o in stand:
            o.visible_camera = lo <= y < hi
        wat.visible_camera = hi > 300
        r.film_transparent = hi < 300
        r.filepath = str(out / "s")
        bpy.ops.render.render(write_still=True)
        f = next(iter(out.glob("s*.exr")))
        d = planes(f)
        f.unlink()
        np.savez(done, rgb=d["rgb"], alpha=d["alpha"], z=d["z"], cam=p, to=to0, lens=c.lens, wide=wide)
        print("SLICE", k, d["rgb"].shape, flush=True)


main()
