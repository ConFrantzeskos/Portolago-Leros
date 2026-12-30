"""Render the moving things of a shot alone, lit by the town's own light, with sun and sky kept apart.

BL layer.py shot first last [scale=1.0] [samples=24] [step=1]
Reads scenes/<shot>.json: {"cast":[{"clip":name,"offset":frames}],"probe":name}. Writes OUT/layers/<shot>/<frame>.npz: crop box, sky light, sun light, alpha, depth."""

import sys
import json
import math
import os
from place import HERE, OUT, scene  # first: it says where the others are
import bpy
import numpy as np
from mathutils import Matrix, Vector
from pathlib import Path
import reel
import shoot

FPS = 24
HOME = np.zeros(3)  # the middle of the scene: everything is drawn close to nought, where numbers are finest


def shot(name):
    s = json.loads((OUT / "shots.json").read_text())[name]
    k = OUT / "keys" / name / "keys.json"
    if k.exists():
        s |= json.loads(k.read_text())
    return s


def look(L):
    """A plain matt surface: cloth, rope, painted wood."""
    key = "|".join(str(L.get(a)) for a in ("color", "rough", "sheen"))
    m = bpy.data.materials.get(key)
    if m is None:
        m = bpy.data.materials.new(key)
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*L["color"], 1)
        b.inputs["Roughness"].default_value, b.inputs["Specular IOR Level"].default_value = L.get("rough", 0.8), 0.3
        if L.get("sheen"):
            b.inputs["Sheen Weight"].default_value, b.inputs["Sheen Roughness"].default_value = L["sheen"], 0.5
    return m


def mesh(name, p, part, mat):
    """A mesh from one part of a clip at one moment."""
    m = bpy.data.meshes.new(name)
    s, v = part["sizes"], part["verts"]
    m.vertices.add(len(p))
    m.vertices.foreach_set("co", p.astype(np.float32).ravel())
    m.loops.add(len(v))
    m.loops.foreach_set("vertex_index", v.astype(np.int32))
    m.polygons.add(len(s))
    m.polygons.foreach_set("loop_start", (np.cumsum(s) - s).astype(np.int32))
    m.polygons.foreach_set("loop_total", s.astype(np.int32))
    m.polygons.foreach_set("use_smooth", np.full(len(s), True))
    m.materials.append(mat)
    m.update(calc_edges=True)
    m.validate()
    o = bpy.data.objects.new(name, m)
    bpy.context.scene.collection.objects.link(o)
    return o


class Clip:
    """One clip on stage. Its points are set anew for each frame, with their speed for motion blur."""

    def __init__(self, note):
        d = np.load(OUT / "alive" / (note["clip"] + ".npz"))
        self.p, self.o, self.off = [], [], note.get("offset", 0)
        self.n = int(d["n"])
        self.shift = np.array(note.get("shift", [0, 0, 0]), np.float32)
        self.hold = note.get("hold", True)
        for k, q in enumerate(json.loads(str(d["parts"]))):
            pts = (d[f"p{k}"].astype(np.float64) + self.shift - HOME).astype(np.float32)
            part = dict(sizes=d[f"s{k}"], verts=d[f"v{k}"], uv=d[f"u{k}"] if f"u{k}" in d else None, uvi=d[f"i{k}"] if f"i{k}" in d else None)
            o = mesh(note["clip"] + q["name"] + str(id(self))[-4:], pts[0], part, look(q["look"]))
            o.data.attributes.new("velocity", "FLOAT_VECTOR", "POINT")
            self.p.append(pts)
            self.o.append(o)
        self.box = np.stack([np.stack([p.min(1) for p in self.p]).min(0), np.stack([p.max(1) for p in self.p]).max(0)], 1)

    def at(self, f):
        return max(0, min(self.n - 1, f - self.off))

    def set(self, f):
        i = self.at(f)
        a, b = max(i - 1, 0), min(i + 1, self.n - 1)
        for p, o in zip(self.p, self.o):
            v = (p[b] - p[a]) * (FPS / max(b - a, 1))
            o.data.vertices.foreach_set("co", p[i].ravel())
            o.data.attributes["velocity"].data.foreach_set("vector", v.ravel())
            o.data.update()
        return self.box[i]


class Prop:
    """A solid thing on a path: a car, a cycle, a boat, an aeroplane. track is [seconds, x, y, z, bearing, pitch, roll] in map metres; its nose points along +x before turning."""

    def __init__(self, note):
        import life
        import machines

        name, *rest = note["prop"].split()
        kw = note.get("args", {})
        made = (
            getattr(machines, name)(**kw)
            if hasattr(machines, name)
            else (life.cars([note["prop"]])[note["prop"]] if name in ("balilla", "millecento", "truck") else getattr(life, name)(**kw))
        )
        self.o = []
        for o in made:
            if o.name not in bpy.context.scene.collection.objects:
                bpy.context.scene.collection.objects.link(o)
            o.rotation_mode = "QUATERNION"
            self.o.append(o)
        self.rest = [np.array(o.matrix_world) for o in self.o]
        tr = np.array([list(map(float, k)) + [0] * (7 - len(k)) for k in note["track"]])
        self.tr = tr
        self.off = note.get("offset", 0)
        ps, ts, b = [], [], 0
        for o, m in zip(self.o, self.rest):
            me = o.data
            me.calc_loop_triangles()
            q = np.empty(len(me.vertices) * 3, np.float32)
            me.vertices.foreach_get("co", q)
            t = np.empty(len(me.loop_triangles) * 3, np.int32)
            me.loop_triangles.foreach_get("vertices", t)
            ps.append(q.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3])
            ts.append(t.reshape(-1, 3) + b)
            b += len(me.vertices)
        self.pts, self.tri = np.concatenate(ps), np.concatenate(ts)
        self.ext = np.stack([self.pts.min(0), self.pts.max(0)], 1)
        (OUT / "alive").mkdir(parents=True, exist_ok=True)
        f = OUT / "alive" / (note["name"] + ".npz")
        np.savez(f, p=self.pts.astype(np.float32), tri=self.tri)

    def way(self, f):
        return pose_at(self.tr, (f - self.off) / FPS)

    def set(self, f):
        for o, r in zip(self.o, self.rest):
            for df in (-1, 0, 1):
                m = Matrix(self.way(f + df) @ r)
                m.translation -= Vector(HOME)
                loc, q, sc = m.decompose()
                o.location, o.rotation_quaternion, o.scale = loc, q, sc
                for path in ("location", "rotation_quaternion"):
                    o.keyframe_insert(path, frame=f + df)
        m = self.way(f)
        c = np.array([[x, y, z, 1] for x in self.ext[0] for y in self.ext[1] for z in self.ext[2]]) @ m.T
        return np.stack([c[:, :3].min(0), c[:, :3].max(0)]) - HOME


def pose_at(tr, t):
    """Where a solid thing stands at a time: smooth between its marks."""
    k = min(len(tr) - 1, max(1, int(np.searchsorted(tr[:, 0], t))))
    a, b = tr[k - 1], tr[k]
    u = np.clip((t - a[0]) / max(b[0] - a[0], 1e-6), 0, 1)
    pa, pb = tr[max(k - 2, 0)], tr[min(k + 1, len(tr) - 1)]
    d0 = (b - pa) / max(b[0] - pa[0], 1e-6) * (b[0] - a[0])
    d1 = (pb - a) / max(pb[0] - a[0], 1e-6) * (b[0] - a[0])
    h = (2 * u**3 - 3 * u**2 + 1) * a + (u**3 - 2 * u**2 + u) * d0 + (-2 * u**3 + 3 * u**2) * b + (u**3 - u**2) * d1
    x, y, z = h[1:4]
    q = np.radians(h[4:7])
    c, s = np.cos(q), np.sin(q)
    Rz = np.array([[c[0], -s[0], 0], [s[0], c[0], 0], [0, 0, 1]])
    Ry = np.array([[c[1], 0, -s[1]], [0, 1, 0], [s[1], 0, c[1]]])
    Rx = np.array([[1, 0, 0], [0, c[2], -s[2]], [0, s[2], c[2]]])
    m = np.eye(4)
    m[:3, :3] = Rz @ Ry @ Rx
    m[:3, 3] = x, y, z
    return m


def world(probe, scale=1.0):
    """The town's light at that spot as a picture round the whole horizon, without the sun."""
    d = np.load(OUT / "probes" / (probe + ".ball.npz"))
    a = d["rgb"].astype(np.float32).copy()
    sky = d["z"] > 30000 if "z" in d else np.zeros(a.shape[:2], bool)
    # the town's camera sees the sky brighter and stronger than it lights things; undo that here
    g = a @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    strong, bright = d["seen"] if "seen" in d else (0.72, 1.70)
    lit = g[..., None] + (a - g[..., None]) * (0.68 / strong)
    a[sky] = (np.maximum(lit, 0) / bright)[sky]
    h, w = a.shape[:2]
    im = bpy.data.images.new("Ball", w, h, float_buffer=True, alpha=False)
    im.colorspace_settings.name = "Linear Rec.709"
    px = np.ones((h, w, 4), np.float32)
    px[..., :3] = a[::-1] * scale
    im.pixels.foreach_set(px.ravel())
    im.update()
    wd = bpy.data.worlds.new("Ball")
    wd.use_nodes = True
    n, l = wd.node_tree.nodes, wd.node_tree.links
    t = n.new("ShaderNodeTexEnvironment")
    t.image = im
    t.interpolation = "Linear"
    l.new(t.outputs[0], n["Background"].inputs[0])
    wd.lightgroup = "sky"
    wd.cycles.sampling_method = "MANUAL"
    wd.cycles.sample_map_resolution = 256
    return wd, d["sun_way"], d["sun_light"], a


def main():
    av = sys.argv[1:]
    opt = dict(x.split("=", 1) for x in av if "=" in x)
    av = [x for x in av if "=" not in x]
    name, first, last = av[0], int(av[1]), int(av[2])
    step = int(opt.get("step", 1))
    scale = float(opt.get("scale", 1))
    W, H = round(1920 * scale), round(1080 * scale)
    note = scene(name)
    sh = shot(name)
    out = OUT / "layers" / name
    out.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    vl = sc.view_layers[0]
    for g in ("sky", "sun"):
        vl.lightgroups.add(name=g)
    sc.world, way, power, _ = world(note.get("probe", name), note.get("fill", 1.0))
    s = bpy.data.lights.new("Sun", "SUN")
    so = bpy.data.objects.new("Sun", s)
    so.lightgroup = "sun"
    sc.collection.objects.link(so)
    s.angle = math.radians(0.53)
    so.rotation_euler = Vector(way).to_track_quat("Z", "Y").to_euler()
    m = max(power)
    s.energy = m
    s.color = [x / m if m else 1 for x in power]
    HOME[:] = np.load(OUT / "probes" / (note.get("probe", name) + ".ball.npz"))["at"]
    cast = [Prop(c) if "prop" in c else Clip(c) for c in note["cast"]]
    c = bpy.data.cameras.new("Eye")
    eye = bpy.data.objects.new("Eye", c)
    sc.collection.objects.link(eye)
    sc.camera = eye
    c.sensor_width, c.clip_start, c.clip_end = 36, 0.03, 5000
    r, cy = sc.render, sc.cycles
    r.engine = "CYCLES"
    shoot.device(sc)
    r.fps = 24
    r.film_transparent = True
    r.use_simplify = True
    cy.texture_limit_render = opt.get("tex", "1024")
    r.resolution_x, r.resolution_y = W, H
    r.use_border = r.use_crop_to_border = True
    r.threads_mode, r.threads = "FIXED", int(opt.get("threads", os.cpu_count()))
    r.use_persistent_data = False
    cy.samples = int(opt.get("samples", 24))
    cy.use_adaptive_sampling = True
    cy.adaptive_threshold = 0.03
    cy.use_denoising = False
    cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces, cy.transparent_max_bounces = 4, 2, 1, 12
    cy.sample_clamp_indirect = 8
    r.filter_size = 1.5
    cy.caustics_reflective = cy.caustics_refractive = False
    r.use_motion_blur = opt.get("blur", "1") == "1"
    r.motion_blur_shutter = 0.45
    vl.use_pass_z = True
    vl.pass_alpha_threshold = 0.3
    ims = r.image_settings
    ims.file_format, ims.color_depth, ims.exr_codec, ims.color_mode = "OPEN_EXR_MULTILAYER", "16", "ZIP", "RGBA"
    if opt.get("clean", "1") == "1":  # each light cleaned on its own, guided by the colours and shapes underneath
        vl.cycles.denoising_store_passes = True
        sc.use_nodes = True
        tr = sc.node_tree
        tr.nodes.clear()
        rl = tr.nodes.new("CompositorNodeRLayers")
        fo = tr.nodes.new("CompositorNodeOutputFile")
        fo.base_path = str(out / "c")
        fo.format.file_format, fo.format.color_depth, fo.format.exr_codec, fo.format.color_mode = "OPEN_EXR_MULTILAYER", "16", "ZIP", "RGBA"
        fo.layer_slots.clear()
        for g in ("sky", "sun"):
            dn = tr.nodes.new("CompositorNodeDenoise")
            dn.prefilter = "FAST"
            dn.use_hdr = True
            tr.links.new(rl.outputs["Combined_" + g], dn.inputs["Image"])
            tr.links.new(rl.outputs["Denoising Normal"], dn.inputs["Normal"])
            tr.links.new(rl.outputs["Denoising Albedo"], dn.inputs["Albedo"])
            fo.layer_slots.new("Combined_" + g)
            tr.links.new(dn.outputs[0], fo.inputs["Combined_" + g])
        fo.layer_slots.new("Combined")
        tr.links.new(rl.outputs["Image"], fo.inputs["Combined"])
        fo.layer_slots.new("Depth")
        tr.links.new(rl.outputs["Depth"], fo.inputs["Depth"])
        co = tr.nodes.new("CompositorNodeComposite")
        tr.links.new(rl.outputs["Image"], co.inputs[0])
    total = max(1, round(sh["seconds"] * FPS) - 1)
    for f in ([int(x) for x in opt["at"].split(",")] if "at" in opt else range(first, last, step)):
        done = out / f"{f:04d}.npz"
        if done.exists():
            continue
        sc.frame_set(f)
        k = reel.camera(sh, sh["seconds"] * f / total)
        lo, hi = np.array([1e9, 1e9]), np.array([-1e9, -1e9])
        seen = False
        for a in cast:
            b = a.set(f)
            P = np.array([[x, y, z] for x in b[:, 0] for y in b[:, 1] for z in b[:, 2]])
            q = np.array([reel.pixel(k, W, H, *(p + HOME)) for p in P])
            show = (q[:, 2] > 0.05).any() and not note.get("dark")
            inside = False
            if show:
                near = q[:, 2] > 0.05
                x0, x1, y0, y1 = q[near, 0].min(), q[near, 0].max(), q[near, 1].min(), q[near, 1].max()
                if not near.all():
                    x0, x1, y0, y1 = 0, W, 0, H
                inside = x1 > -8 and x0 < W + 8 and y1 > -8 and y0 < H + 8
                if inside:
                    lo = np.minimum(lo, [x0, y0])
                    hi = np.maximum(hi, [x1, y1])
                    seen = True
            for o in a.o:
                o.hide_render = not inside and not note.get("all")
        if not seen:
            np.savez(done, box=np.zeros(4, int))
            continue
        x0, y0 = np.maximum(lo - 10, 0).astype(int)
        x1, y1 = np.minimum(hi + 10, [W, H]).astype(int)
        r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0 / W, x1 / W, 1 - y1 / H, 1 - y0 / H
        eye.matrix_world = Matrix(((k[0], k[3], k[6], k[9] - HOME[0]), (k[1], k[4], k[7], k[10] - HOME[1]), (k[2], k[5], k[8], k[11] - HOME[2]), (0, 0, 0, 1)))
        c.lens, c.shift_y = k[12] * 36, k[13]
        cy.seed = f
        r.filepath = str(out / "f")
        bpy.ops.render.render(write_still=True)
        ps = sorted(out.glob("*.exr"))
        a = exr(ps[0])
        [p.unlink() for p in ps]
        np.savez(done, box=np.array([x0, y0, x0 + a["sky"].shape[1], y0 + a["sky"].shape[0]]), size=np.array([W, H]), **a)
        print("LAYER", name, f, a["sky"].shape, flush=True)


def exr(path):
    """The four layers of a multilayer picture, top row first."""
    import OpenEXR

    with OpenEXR.File(str(path), separate_channels=True) as f:
        ch = f.channels()
        g = lambda end: next(np.array(v.pixels) for k, v in ch.items() if k.endswith(end))
        return dict(
            sky=np.stack([g("Combined_sky." + x) for x in "RGB"], 2).astype(np.float16),
            sun=np.stack([g("Combined_sun." + x) for x in "RGB"], 2).astype(np.float16),
            alpha=g("Combined.A").astype(np.float16),
            z=g("Depth.Z" if any(k.endswith("Depth.Z") for k in ch) else "Depth.V").astype(np.float32),
        )


def planes(path):
    """Colour, alpha and distance of a plain picture."""
    import OpenEXR

    with OpenEXR.File(str(path), separate_channels=True) as f:
        ch = f.channels()
        g = lambda end: next(np.array(v.pixels) for k, v in ch.items() if k.endswith(end))
        return dict(
            rgb=np.stack([g("Combined." + x) for x in "RGB"], 2).astype(np.float16),
            alpha=g("Combined.A").astype(np.float16),
            z=g("Depth.Z" if any(k.endswith("Depth.Z") for k in ch) else "Depth.V").astype(np.float32),
        )


if __name__ == "__main__":
    main()
