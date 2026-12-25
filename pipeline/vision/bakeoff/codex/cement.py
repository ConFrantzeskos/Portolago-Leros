"""Cast in bays, finished across the road with a broom. Dimensions in metres."""

import bpy
import numpy as np

import materials as M


def finish(kind):
    t = M.Tree(kind)
    p = t.place()
    batch = t.add("ShaderNodeObjectInfo").outputs["Color"]
    attr = t.add("ShaderNodeAttribute", attribute_name="Finish")
    channels = t.add("ShaderNodeSeparateXYZ")
    t.link(attr, channels.inputs[0], "Color")
    wear, dust, edge = channels.outputs[:]
    # Large clouds of laitance under a dragged finish. A slightly wandering
    # direction prevents the lines of the broom becoming a printed stripe.
    broad = t.noise(p, 1.68, 6, .65).outputs[0]
    paste = t.noise(p, 15, 4, .66).outputs[0]
    rake = t.add("ShaderNodeMapping", Scale=(96, 4.5, 4))
    t.link(p, rake.inputs[0])
    brush = t.noise(rake, 1, 2)
    brush.inputs["Distortion"].default_value = .16
    sand = t.noise(p, 336, 2).outputs[0]
    chips = t.noise(p, 100, 2).outputs[0]
    grit = t.mix(sand, chips, .58)
    flint = t.ramp(grit, .386, .302)
    chalk = t.ramp(grit, .637, .73)
    c = t.mix(batch, (.75, .74, .72, 1), t.ramp(broad, .68, .32), "MULTIPLY")
    c = t.mix(c, (.79, .78, .76, 1), t.ramp(paste, .62, .34), "MULTIPLY")
    if kind == "Limewash":
        # Whitewash thins on the rounded nose and where wheels rub the face.
        thin = t.mix(t.mix(paste, sand, .45), wear, .26, "SUBTRACT")
        c = t.mix(c, M.srgb("ada592"), t.ramp(thin, .393, .27))
        c = t.mix(c, M.srgb("f7f4e9"), t.ramp(thin, .247, .418))
    else:
        c = t.mix(c, (1.11, 1.10, 1.08, 1), edge, "MULTIPLY")
        c = t.mix(c, (.74, .74, .72, 1), wear, "MULTIPLY")
        c = t.mix(c, (.71, .71, .71, 1), brush.outputs[0], "MULTIPLY")
        c = t.mix(c, M.srgb("ddd5c7"), chalk)
        c = t.mix(c, M.srgb("6f6456"), flint)
    c = t.mix(c, (.48, .44, .4, 1), dust, "MULTIPLY")
    c = t.mix(c, (.66, .64, .62, 1), t.ramp(sand, .49, .23), "MULTIPLY")
    base = t.shader(None)
    t.link(c, base.inputs["Base Color"])
    r = t.mix(t.mix(paste, (.88, .88, .88, 1), .65), wear, .23, "SUBTRACT")
    t.link(r, base.inputs["Roughness"])
    tooth = t.bump(paste, .55, .0021)
    if kind != "Limewash":
        swept = t.mix(brush.outputs[0], (.5, .5, .5, 1), edge)
        tooth = t.bump(swept, .52, .0011, tooth)
    relief = t.bump(t.mix(grit, flint, .48, "SUBTRACT"), .6, .00135, tooth)
    t.link(relief, base.inputs["Normal"], "Normal")
    return t.mat


def axis(length, pitch):
    # Densest at the tool return, rounded nosing and recessed joint.
    border = np.array([0, .0014, .003, .005, .008, .012, .018, .026, .038, .055])
    return np.r_[border, np.linspace(.076, length-.076, round(length/pitch)), length-border[::-1]]


def pour(rng, mat, name, joint_a, joint_b, y0, y1, top, pigment):
    kerb, road = name == "Limewash", name == "Road"
    start, lean_a, gap_a = joint_a
    end, lean_b, gap_b = joint_b
    w, d = end-start-gap_a-gap_b, y1-y0
    u, v = np.meshgrid(axis(w, .018 if kerb else .029), axis(d, .013 if kerb else .03))
    y = v + y0
    x = start + gap_a + u + (lean_a*(1-u/w) + lean_b*u/w) * (v/d-.5)
    # The joint is a hollow between adjacent pours. Each edge has its own
    # tool radius and has lost a little at a few points along its length.
    side = np.minimum(u, w-u)
    edge = np.minimum(side, np.minimum(v, d-v))
    tool = np.exp(-(edge/rng.uniform(.030, .052))**4)
    phase = rng.uniform(0, 6.28)
    roll = np.sin(3.3*x + 2*y + phase) * np.sin(4*y-.9*x)
    wave = np.sin(x*13-y*.78 + phase) * np.cos(11*y + phase)
    z = top - .00075 + .00048*roll + .00023*wave
    z -= .0035*np.exp(-((edge/.0035)**2)) * (1+.23*np.sin(31*x+21*y))
    z += rng.normal(0, .00011, z.shape)
    if kerb:
        # A round from the face to the top. At the rear a narrow joint
        # separates the kerb from the finish of the walk.
        r = .019 + .0015*np.sin(7*x)
        z -= r - np.sqrt(r*r - np.maximum(0, r-v)**2)
        for _ in range(rng.poisson(1.9)):
            spot = ((u-rng.uniform(0, w))/rng.uniform(.014, .048))**2 + ((v-.009)/.018)**2
            z -= rng.uniform(.002, .009)*np.exp(-spot)
        # Continue the same mesh down its exposed vertical face.
        x = np.vstack([np.tile(x[0], (8, 1)), x])
        y = np.vstack([np.zeros((8, len(y[0]))), y])
        z = np.vstack([np.broadcast_to(np.linspace(-.009, .103, 8)[:, None], x[:8].shape), z])
        tool = np.vstack([np.tile(tool[0], (8, 1)), tool])
        wear = np.full_like(z, .057)
        for _ in range(rng.integers(1, 5)):
            rub = ((x-rng.uniform(start, end))/rng.uniform(.035, .20))**2
            rub += ((z-rng.uniform(.105, .137))/rng.uniform(.012, .039))**2
            wear += rng.uniform(.27, .80)*np.exp(-rub-(y/.028)**2)
        wear = np.minimum(1, wear)
        dust = .84*np.exp(-np.maximum(z, 0)/.035) + .11*np.sin(x*4+phase)**2
    elif road:
        # Traces of two wheel paths, uneven and much wider than a single tyre.
        lane = y + 1.12 + .082*np.sin(.61*x) + .037*roll
        wear = (np.exp(-(lane/.24)**2) + np.exp(-((lane+1.43)/.31)**2))*(.41+.24*wave+.17*roll)
        dust = (.68+.18*wave+.11*roll)*np.exp(y/.14)
    else:
        wear = (.18+.085*roll)*np.exp(-((y-1.24)/.45)**2)
        dust = (.59+.22*roll)*np.exp((y-y1)/.173) + .32*np.exp(-v/.047)
    dust = np.clip(dust + .21*np.exp(-((tool-1)/.032)**2), 0, 1)
    z = np.minimum(z, top)
    rgb = np.stack([wear, dust, tool], axis=-1).reshape(-1, 3)
    xyz = np.stack([x, y, z], axis=-1).reshape(-1, 3)
    ids = np.arange(x.size).reshape(x.shape)
    quads = np.stack([ids[:-1, :-1], ids[:-1, 1:], ids[1:, 1:], ids[1:, :-1]], axis=-1).reshape(-1, 4)
    rim = np.r_[ids[0, :-1], ids[:-1, -1], ids[-1, :0:-1], ids[:0:-1, 0]]
    foot = xyz[rim].copy()
    foot[:, 2] = -.045
    base = len(xyz) + np.arange(len(foot))
    sides = np.stack([np.roll(rim, -1), rim, base, np.roll(base, -1)], -1)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(np.vstack([xyz, foot]).tolist(), [], np.vstack([quads, sides]).tolist(), shade_flat=False)
    # The last side faces are vertical. Keep the top normals off those faces.
    mesh.polygons.foreach_set("use_smooth", np.arange(len(mesh.polygons)) < len(quads))
    rgb = np.vstack([rgb, rgb[rim]])
    attr = mesh.color_attributes.new(name="Finish", type="FLOAT_COLOR", domain="POINT")
    attr.data.foreach_set("color", np.column_stack([rgb, np.ones(len(rgb))]).astype("f").ravel())
    mesh.materials.append(mat)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    obj.color = M.shade(M.srgb(rng.choice(pigment)), rng.uniform(.965, 1.035))
    return obj


def build():
    rng = np.random.default_rng(193804)
    result = []
    for kind, y0, y1, z, bays, colours in (
        ("Road", -5., 0., 0., 5, ("b6ac9b", "bcb4a6", "b9b1a3")),
        ("Limewash", 0., .30, .14, 16, ("b1a998", "9b9487", "b3a288")),
        ("Footpath", .30, 2.60, .14, 9, ("d4c8b1", "dcd2c0", "d0c7b8")),
    ):
        mat = finish(kind)
        spans = rng.uniform(.69, 1.35, bays)
        cuts = -9 + 18*np.cumsum(spans[:-1])/sum(spans)
        skew = (y1-y0)*.016
        joints = [(-9, 0, 0)] + [(x, rng.uniform(-skew, skew), rng.uniform(.00075, .004)) for x in cuts]
        joints.append((9, 0, 0))
        for a, b in zip(joints, joints[1:]):
            result.append(pour(rng, mat, kind, a, b, y0, y1, z, colours))
    return result
