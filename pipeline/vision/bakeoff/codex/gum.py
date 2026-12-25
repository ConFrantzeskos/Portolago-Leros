"""Young river red gum. Wood, shedding bark and folded leaves in metres."""

from math import cos, pi, sin, tau
from random import Random

import bpy
from mathutils import Vector

import materials as M

UP = Vector((0, 0, 1))
GOLDEN = 2.399963


def side(a):
    return Vector((cos(a), sin(a), 0))


def bark():
    t = M.Tree("Gum bark • camaldulensis")
    at = t.add("ShaderNodeMapping", Scale=(1, 1, .33))
    t.link(t.place(), at.inputs[0])
    skin = t.noise(at, 11, 5, .645)
    skin.inputs["Distortion"].default_value = .46
    fibres = t.noise(at, 145, 4, .64).outputs[0]
    c = t.mix(M.srgb("c9bd9c"), M.srgb("e8dfc3"), fibres)
    for a, b, tint in ((.46, .415, "b3a38a"), (.385, .369, "906749"),
                       (.538, .566, "b8b6a5"), (.62, .63, "958a72"), (.67, .685, "725541")):
        c = t.mix(c, M.srgb(tint), t.ramp(skin.outputs[0], a, b))
    c = t.mix(c, (.54, .51, .46, 1), t.ramp(fibres, .54, .26), "MULTIPLY")
    base = t.shader(None, .68)
    t.link(c, base.inputs["Base Color"])
    relief = t.bump(fibres, .71, .00135, t.bump(skin.outputs[0], .62, .003))
    t.link(relief, base.inputs["Normal"], "Normal")
    return t.mat


def leaf(tint):
    t = M.Tree("Gum leaf • " + tint)
    colour = M.srgb(tint)
    surface = t.shader(colour, .50)
    surface.inputs["Specular IOR Level"].default_value = .29
    back = t.add("ShaderNodeBsdfTranslucent", Color=M.shade(colour, 1.55))
    mix = t.add("ShaderNodeMixShader")
    mix.inputs[0].default_value = .31
    t.link(surface, mix.inputs[1])
    t.link(back, mix.inputs[2])
    t.link(mix, t.out.inputs[0])
    return t.mat


class Mesh:
    def __init__(self):
        self.points, self.faces, self.ids = [], [], []

    def strip(self, rows, mat, closed=False):
        prev = None
        for row in rows:
            start = len(self.points)
            self.points.extend(row)
            n = len(row)
            if prev is not None:
                for i in range(n if closed else n-1):
                    j = (i+1) % n
                    self.faces.append((prev+i, prev+j, start+j, start+i))
                    self.ids.append(mat)
            prev = start

    def object(self, name, materials):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.points, [], self.faces, shade_flat=False)
        for material in materials:
            mesh.materials.append(material)
        mesh.polygons.foreach_set("material_index", self.ids)
        mesh.update()
        return bpy.data.objects.new(name, mesh)


def build(seed=1, *, older=False):
    """The stage calls build(). Use older=True for the earlier planting at the naval base."""

    rng = Random(seed)
    rand = rng.uniform
    tree = Mesh()
    height = rand(12.15, 14.55) if older else rand(5.45, 5.94)
    phase = rand(0, tau)
    span_factor = 1.84 if older else 1
    girth = 2.04 if older else .83
    lean = side(phase) * rand(.12, .42) * span_factor

    def trunk(z):
        return UP*z + lean*(z/height)**1.6 + side(z*2.4 + phase)*(.012*z) + side(z*4.5)*(.009*z/height)

    def radius(z, a):
        flare = .058 * max(0, 1-z/.46)**3 * (1 + .32*cos(5*a+z*3))
        return girth*(.077*(1-z/height)**.78 * (1+.046*cos(3*a+z*3)) + flare) + .004

    def skin(z, a):
        return trunk(z) + side(a)*radius(z, a)

    rings = [[skin(z, tau*j/24) for j in range(24)] for z in (height*i/96 for i in range(97))]
    tree.strip(rings, 0, True)
    # The free ends lift off the bole and catch a thin shadow.
    for _ in range(32):
        z, a, span = rand(.18, 3.7), rand(0, tau), rand(.07, .36)
        width, curl, drift = rand(.019, .135), rand(.004, .025), rand(-.74, .74)
        rows = []
        for i in range(9):
            f = i/8
            angle = a + drift*f + .033*sin(f*10+a)
            delta = width * (.38 + .62*sin(pi*f)) * (1-f**3) * rand(.52, 1.35) + .003
            lift = curl*f**3 + .0013*sin(7*f) - .002*(1-f)**4
            rows.append([skin(z+f*span, angle+j*delta) + side(angle)*(lift + abs(j)*.001)
                         for j in (-1, 0, 1)])
        tree.strip(rows, 1)

    def branch(root, reach, rise, bow, thick, steps, sides, mat):
        # Parallel transport avoids a twist where a rising bough turns down.
        points = [root + reach*t + UP*(rise*t + 4*bow*t*(1-t))
                  for t in (i/steps for i in range(steps+1))]
        u = side(phase)
        rows = []
        for i, p in enumerate(points):
            tangent = (points[min(steps, i+1)] - points[max(i-1, 0)]).normalized()
            v = tangent.cross(u).normalized()
            u = v.cross(tangent)
            r = thick * (1-.87*i/steps)
            rows.append([p + (u*cos(j*tau/sides)+v*sin(j*tau/sides))*r for j in range(sides)])
        tree.strip(rows, mat, True)
        return points

    def blade(p, a, fresh):
        # A curved blade hangs from a narrow petiole. Both sides of the
        # midrib turn about it independently of the neighbouring leaf.
        l = rand(.156, .224) if older else rand(.107, .202)
        half = min(.017, l*rand(.069 if older else .055, .107))
        off = side(a+pi/2)
        turn, roll = rand(-.053, .053), rand(-1.16, 1.16)
        tilt = rand(.24, 1.22)
        forward = side(a)*sin(tilt) - UP*cos(tilt)
        normal = side(a)*cos(tilt) + UP*sin(tilt)
        wide = off*cos(roll) + normal*sin(roll)
        fold = normal*cos(roll) - off*sin(roll)
        rows = []
        # Spend more faces on sprays than on individual leaves in the older canopy.
        outline = ((0, .021), (.29, 1), (.63, .76), (1, .012)) if older else (
            (0, .021), (.092, .27), (.22, .84), (.39, 1), (.62, .79), (.83, .41), (1, .012))
        for t, width in outline:
            mid = p + forward*(t*l) + off*(turn*t*(1.5*t-.60)) - UP*(.29*l*t*t)
            edge = mid - fold*(.19*width*half)
            rows.append([edge - wide*(half*width), mid, edge + wide*(half*width)])
        tint = rng.choice((3, 4)) if fresh else rng.choice((0, 1, 1, 2, 3))
        tree.strip(rows, 3 + tint)

    def spray(p, a, vigour):
        # Several tips grow from the same spur. Leave the sky between spurs.
        angles = (-1.18, -.55, .02, .58, 1.12) if older else (-.83, .08, .82)
        for turn in angles:
            angle = a + turn + rand(-.32, .32)
            tip = branch(p, side(angle)*rand(.14, .36), rand(-.46, .08)+vigour,
                         rand(.022, .10), .0025, 6, 3, 2)
            twist = rand(0, tau)
            for i in range(1, 7):
                blade(tip[i], twist+i*GOLDEN, i == 6 and rng.random() < .55)
                if i > 2 and rng.random() < .76:
                    blade(tip[i], twist+i*GOLDEN+pi, i == 6)

    count = 22 if older else 18
    first = 4.12 if older else 1.55
    for i in range(count):
        f = i/(count-1)
        z = first + (height-first)*f + (rand(-.093, .093) if i < count-1 else 0)
        a = phase + GOLDEN*i + rand(-.43, .43)
        # Open the lower storey. The leader and its rivals seek the light.
        reach = (1.36-.99*f**2) * rand(.59, 1.23) * span_factor
        rise = min(height-z+.29, rand(.52, 1.63)*span_factor + (1.5*(1-f) if older else 0))
        arm = branch(trunk(z), side(a)*reach, rise, rand(.06, .37),
                     (.026-.021*f)*girth, 12, 9, 0 if f < .79 else 1)
        for j in range(6):
            sign = (-1)**j
            angle = a + sign*rand(.31, 1.45)
            fork = branch(arm[(4, 5, 7, 8, 10, 12)[j]], side(angle)*rand(.24, .69)*span_factor,
                          rand(-.16, .39), rand(.04, .17), .008*span_factor, 8, 5, 1)
            for k in (3, 4, 6, 7, 8):
                az = angle + (-1)**k*rand(.39, 1.34)
                twig = branch(fork[k], side(az)*rand(.13, .39),
                              rand(-.18, .16), .047, .004, 4, 4, 2)
                spray(twig[-1], az, .10*f-.05)

    colours = ("485b39", "586d46", "586c53", "71804a", "97a853")
    old = M.Tree("Gum limb • shedding bark")
    old.shader(M.srgb("987651"), .83)
    twig = M.Tree("Gum twig • red petioles")
    twig.shader(M.srgb("855636"), .72)
    mats = [bark(), old.mat, twig.mat] + [leaf(c) for c in colours]
    plant = tree.object(f"Red gum {seed}", mats)
    plant["tall"] = max(p.z for p in tree.points)
    return [plant]
