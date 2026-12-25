"""Naval avenue, a local study in metres. Run directly to check the layout only.

For the optional 3D study import build with pipeline/vision on sys.path.
Returns unlinked objects. Link once in a separate, empty study, never over
existing paving. No scene, camera, render, file or GPU operations here.
The layout is an inference. Only the age bands come from the project brief.
"""

from math import cos, exp, hypot, pi, sin

# x along the road, y across it. Leave one opening in the seaward row.
# x, y, crown tip above soil, template seed, rotation in degrees.
ROW = (
    (-15.0, -6.47, 13.50, 1, 6),
    (-8.6, -6.36, 14.60, 17, 117),
    (4.9, -6.51, 12.75, 1, 217),
    (11.4, -6.43, 14.30, 9, 56),
    (-13.6, 6.35, 14.45, 9, 240),
    (-6.7, 6.55, 13.10, 1, 72),
    (-0.4, 6.46, 15.10, 17, 290),
    (6.4, 6.38, 13.80, 9, 341),
    (13.0, 6.48, 14.20, 1, 182),
)
# Camera station, aim and lens on a 36 mm gate. Rebase when placed.
EYE = ((-17.8, -4.80, 1.69), (6.0, -4.15, 3.2), 32)
BAY = ((2.0, -62.0, 1.80), (0.0, 0.0, 7.4), 46)
WALK, LIMIT = 5.60, 7.24


def earth(x, y):
    """A shallow watering basin with a raised collar and rolled outer lip."""
    distance = min(hypot(x-u, y-v) for u, v, *_ in ROW)
    collar = .023 * exp(-(distance/.34)**2)
    lip = .018 * exp(-((distance-.65)/.095)**2)
    bowl = .021 * exp(-((distance-.37)/.25)**2)
    tilth = .002 * sin(27*x+13*y) * cos(21*y-.9*x) + .004 * sin(4.5*x+8*y)
    return .108 + collar + lip - bowl + tilth


def ground(side):
    # Each surface terminates against the vertical back face of the walk.
    nx, ny = 720, 41
    points, faces = [], []
    for i in range(nx+1):
        for j in range(ny+1):
            x = -18 + i * 36/nx
            y = side * (WALK + j*(LIMIT-WALK)/ny)
            points.append((x, y, earth(x, y)))
            if i and j:
                a = (i-1)*(ny+1)+j-1
                faces.append((a, a+ny+1, a+ny+2, a+1)[::side])
    return points, faces


def build():
    import bpy
    import materials as M
    from bakeoff.codex import cement, gum

    result = []
    # Two 18 m runs on each side. The road narrows from a five-metre
    # apron to a three-metre half-width. Kerb and path retain full size.
    for piece in cement.build():
        for i, (centre, sign) in enumerate(((-9, 1), (9, -1), (9, 1), (-9, -1))):
            obj = piece.copy() if i < 3 else piece
            obj.location = (centre, sign*3, 0)
            obj.rotation_euler.z = 0 if sign > 0 else pi
            if obj.name.startswith("Road"):
                obj.scale.y = .6
            result.append(obj)

    loam = M.Tree("Avenue • damp earth")
    grain = loam.noise(loam.place(), 82, 5, .66).outputs[0]
    colour = loam.mix(M.srgb("644533"), M.srgb("ac9069"), grain)
    bsdf = loam.shader(None, .94)
    loam.link(colour, bsdf.inputs["Base Color"])
    loam.link(loam.bump(grain, .58, .0025), bsdf.inputs["Normal"], "Normal")
    for side in (-1, 1):
        points, faces = ground(side)
        mesh = bpy.data.meshes.new("Avenue • soil")
        mesh.from_pydata(points, [], faces, shade_flat=False)
        mesh.materials.append(loam.mat)
        mesh.update()
        result.append(bpy.data.objects.new("Avenue • verge", mesh))
    prototypes = {}
    for x, y, height, seed, angle in ROW:
        if seed not in prototypes:
            tree, = gum.build(seed=seed, older=True)
            prototypes[seed] = tree
        else:
            tree = prototypes[seed].copy()
        # The lower edge of the flared root is open. Bury the entire rim.
        buried = .076
        tree.location = (x, y, earth(x, y)-buried)
        tree.rotation_euler.z = angle*pi/180
        tree.scale = ((height+buried)/tree["tall"],)*3
        result.append(tree)
    return result


if __name__ == "__main__":
    for i, (x, y, h, *_) in enumerate(ROW):
        assert WALK+.44 < abs(y) < LIMIT-.44 and 12 <= h <= 16
        assert all(hypot(x-u, y-v) > 6 for u, v, *_ in ROW[:i])
        assert earth(x, y)-.076 < min(earth(x+.4*cos(k), y+.4*sin(k)) for k in range(360))
    for s in (-1, 1):
        pts, quads = ground(s)
        assert all(z < .14 for x, y, z in pts if abs(y) == WALK)
        for a, b, _, d in quads:
            x, y, _ = pts[a]
            assert (pts[b][0]-x)*(pts[d][1]-y) > (pts[d][0]-x)*(pts[b][1]-y)
    print(len(ROW), "tree positions checked, both verges face upwards")
