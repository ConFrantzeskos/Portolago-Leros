"""River red gums for the naval avenue. Metres. No scene or camera operations.

mesh(seed, high, distance) returns Blender mesh, height and girth at 1.3 m.
make(count, seed, high, distance=...) returns town.py's unlinked prototypes.
Choose the distance from the closest approach in a whole shot. Never switch
a moving tree between levels during a take. No separate shadow geometry.
Run with ordinary Python for the topology and height checks.
"""
from math import cos, sin, tau, hypot, isfinite
from random import Random


def add(a, b):
    return (a[0]+b[0], a[1]+b[1], a[2]+b[2])


def mul(a, k):
    return (a[0]*k, a[1]*k, a[2]*k)


def unit(a):
    return mul(a, 1/hypot(*a))


def cross(a, b):
    x, y, z = a
    u, v, w = b
    return y*w-z*v, z*u-x*w, x*v-y*u


def radial(angle, span, z=0):
    return span*cos(angle), span*sin(angle), z


class Tree:
    """Shape and leaf sampling have independent random streams."""
    def __init__(self, seed, high, distance):
        if not (isfinite(high) and 4 <= high <= 20 and isfinite(distance) and distance >= 0):
            raise ValueError("height 4–20 m, distance finite and non-negative")
        self.v, self.f, self.ids = [], [], []
        level = int(distance >= 18) + int(distance >= 85)
        self.level = level
        rng = Random(seed)
        self.leaves = Random(seed+2704)
        r = rng.uniform
        scale = high/14
        self.diameter = r(.267, .303)*scale**1.22 if high < 12 else r(.267, .303)*scale**.78
        self.girth = self.diameter*tau/2
        phase = r(0, tau)
        lean = radial(phase, r(.16, .58)*scale)
        def trunk(z):
            t = max(0, z/high)
            return add(mul(lean, t**1.7), radial(phase+2.05*z, .009*z, z))

        # The rings at soil, breast height and each branch root are shared.
        n = (22, 10, 6)[level]
        heights = [high*(.294+.65*(i+r(-.16,.16))/21) for i in range(22)]
        zs = sorted(set([-.12, 0, .14, .32, .55, 1.3, high] + heights +
                        [high*i/72 for i in range(1,72) if i % (1,3,9)[level] == 0]))
        for k, z in enumerate(zs):
            rad = .5*self.diameter*max(.012,(high-z)/(high-1.3))**.83
            flare = max(0, 1-max(z,0)/.55)**3
            centre = trunk(z)
            def rim(a):
                w = rad*(1 + flare*(.75+.24*cos(5*a)) + .034*sin(3*a+z*3))
                return add(centre,radial(a,w))
            self.ring([rim(j*tau/n) for j in range(n)],0,k)
        if level == 0:
            # Long shedding ribbons attached along one edge of the lower trunk.
            peels = Random(seed+761)
            for _ in range(28):
                a, z = peels.uniform(0,tau), peels.uniform(.6,2.8)
                run, width = peels.uniform(.09,.43), peels.uniform(.07,.23)
                for k in range(7):
                    f = k/6
                    t = z+run*f
                    rad = .5*self.diameter*((high-t)/(high-1.3))**.83
                    row = []
                    for j in range(3):
                        w = a+width*j/2+.08*sin(7*f)
                        d = rad*(1+.034*sin(3*w+t*3))-.003+.007*j*f**2
                        row.append(add(trunk(t),radial(w,d)))
                    self.ring(row,1,k,False)

        for i, z in enumerate(heights):
            f = i/21
            a = phase+i*2.39996+r(-.49,.49)
            reach = (2.86-2.14*f*f)*r(.65,1.22)*scale
            rise = min(high-z-.25*scale, (2.8-1.25*f)*r(.76,1.36)*scale)
            arm = self.branch(trunk(z), a, reach, rise, r(.08,.45)*scale,
                              (.044-.033*f)*scale, 12, (9,6,4)[level], 1)
            for j, m in enumerate((4,5,7,8,10,12)):
                b = a+(-1)**j*r(.43,1.43)
                fork = self.branch(arm[m], b, r(.38,1.2)*scale, r(-.31,.34)*scale,
                                   .14*scale, .013*scale, 5, (5,4,3)[level], 1)
                for link in (2,3,4,5):
                    angle = b+(-1)**link*r(.36,1.25)
                    twig = self.branch(fork[link],angle,r(.18,.40)*scale,r(-.14,.09)*scale,
                                       .04*scale,.005*scale,2,3,2)
                    self.spray(twig[-1],angle,scale)
        # A single vertical correction. Flare remains below ground at all levels.
        top = max(p[2] for p in self.v)
        self.v = [(x,y,z*high/top) for x,y,z in self.v]
        self.high = high

    def ring(self, row, material, step, closed=True):
        i = len(self.v)
        n = len(row)
        self.v.extend(row)
        if step:
            for j in range(n if closed else n-1):
                a, b = i+j, i+(j+1)%n
                self.f.append((a-n,b-n,b,a))
                self.ids.append(material)

    def branch(self, base, angle, reach, rise, bow, rad, steps, sides, mat):
        path = []
        sideways = radial(angle+tau/4,1)
        for i in range(steps+1):
            f = i/steps
            p = add(base,radial(angle,reach*f,rise*f+4*bow*f*(1-f)))
            path.append(p)
            tangent = unit(radial(angle, reach, rise+4*bow*(1-2*f)))
            normal = cross(tangent,sideways)
            size = rad*(1-.82*f)
            row = [add(p,add(mul(sideways,size*cos(j*tau/sides)),
                             mul(normal,size*sin(j*tau/sides)))) for j in range(sides)]
            self.ring(row,mat,i)
        return path

    def spray(self, p, angle, scale):
        # Retain every twig. At middle and far distances group neighbouring
        # blades into progressively broader, folded sprays with open sky between.
        r = self.leaves.uniform
        phase = r(-.34,.34)
        level = self.level
        for j in range((5,3,1)[level]):
            b = angle+phase+(j-(2,1,0)[level])*(.58,1.02,0)[level]
            tip = self.branch(p,b,r(.15,.32)*scale,r(-.37,-.04)*scale,
                              .054*scale,.0027*scale,(6,3,2)[level],3,2)
            for k in range((9,6,4)[level]):
                root = tip[1+k*(len(tip)-1)//(9,6,4)[level]]
                a = b+k*2.39996+r(-.21,.21)
                length = r(.15,.23)*(1,1.15,1.65)[level]
                half = (.014,.0344,.1026)[level]*r(.78,1.18)
                tilt = r(.19,1.1)
                off = radial(a+tau/4,half)
                forward = radial(a,length*sin(tilt),-length*cos(tilt))
                bend = r(-.42,.42)
                mat = 3+int(r(0,4.999))
                for m, (t,w) in enumerate((((0,.026),(.28,1),(.67,.71),(1,.018)),
                                           ((0,.03),(.45,1),(1,.05)),
                                           ((0,.05),(.48,1),(1,.12)))[level]):
                    centre = add(root,add(mul(forward,t),mul(off,bend*t*t)))
                    centre = add(centre,(0,0,-.25*length*t*t))
                    edge = add(centre,radial(a,-.26*w*half))
                    self.ring([add(edge,mul(off,-w)),centre,add(edge,mul(off,w))],mat,m,False)

    def mesh(self, name, mats):
        import bpy
        data = bpy.data.meshes.new(name)
        data.from_pydata(self.v, [], self.f, shade_flat=False)
        for material in mats:
            data.materials.append(material)
        data.polygons.foreach_set("material_index", self.ids)
        data.update()
        return data


def bark():
    import materials as M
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
    import materials as M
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


def materials():
    import materials as M
    old = M.Tree("Gum limb • iron and cream")
    old.shader(M.srgb("987651"), .83)
    twig = M.Tree("Gum twig • red petioles")
    twig.shader(M.srgb("855636"), .72)
    colours = ("485b39", "586d46", "586c53", "71804a", "97a853")
    return [bark(), old.mat, twig.mat] + [leaf(c) for c in colours]


def mesh(seed=7, high=14.0, distance=30.0):
    tree = Tree(seed, high, distance)
    return tree.mesh(f"Red gum {seed}", materials()), tree.high, tree.girth


def make(count=3, seed=7, high=9.0, *, distance=30.0):
    """Match gum.make. Supply high=14 explicitly for the early naval planting."""
    import bpy
    mats = materials()
    out = []
    for k in range(count):
        name = f"Red gum {k}"
        tree = Tree(seed+k, high, distance)
        obj = bpy.data.objects.new(name, tree.mesh(name, mats))
        obj["tall"], obj["girth"], obj["diameter"] = tree.high, tree.girth, tree.diameter
        out.append(obj)
    return out


if __name__ == "__main__":
    for distance in (5,30,150):
        g = Tree(7,14,distance)
        assert len(g.f) == len(g.ids) < 300000
        assert min(z for x,y,z in g.v) < 0 and abs(max(z for x,y,z in g.v)-14) < 1e-6
        assert .25 <= g.diameter <= .35 and set(g.ids) == set(range(8))
        area = projected = 0
        sun = unit((.45,.3,.84))
        for (a,b,c,d), kind in zip(g.f, g.ids):
            assert 0 <= min(a,b,c,d) and max(a,b,c,d) < len(g.v)
            u = add(g.v[c],mul(g.v[a],-1))
            v = add(g.v[d],mul(g.v[b],-1))
            normal = cross(u,v)
            assert hypot(*normal) > 1e-13
            if kind >= 3:
                area += hypot(*normal)/2
                projected += abs(sum(a*b for a,b in zip(normal,sun)))/2
        print(distance, "m", len(g.f), "quads", round(area,2), "m² of blades", round(projected,2), "m² projected before overlap", round(g.girth,3), "m girth")
        del g
