"""Poured cement for the streets, after the builder's piece in the bake-off (bakeoff/builder/cement.py).

There, every mark was written into a mesh with a point each centimetre and a half. A whole town cannot carry that, so here the mesh only says how far
each point lies from what matters, and the surface draws the marks from those distances. A distance stays true between two points however far apart they
are, as long as the mesh is cut along the thing it measures.

Attributes, each a distance in metres with 1 added, so that a mesh without them reads as far from everything:
    seam    to the nearest joint
    kerb    to the edge of the roadway, on road and footpath
    wall    to the nearest building, on the footpath
    rise    on the kerb, the way up its face and over the top, from the ground
and, as plain numbers, bay (0 to 1, each pour its own), run (metres along the street) and lane (metres from the middle of the wheels' way).

Observed: pale streets with limewashed kerbs, cast in bays, on the air photographs. Inferred: the rest.
"""

import materials as M

NOSE = 0.022                             # radius of the kerb's rounded edge
ARRIS = 0.13 - NOSE + NOSE * 0.7854      # and how far up the kerb, along rise, the middle of that edge lies


class Ground(M.Tree):
    """A material tree with a little arithmetic."""

    def do(self, op, a, b=None, c=None):
        n = self.add("ShaderNodeMath", operation=op)
        for i, v in enumerate((a, b, c)):
            if v is None:
                continue
            if hasattr(v, "is_output"):
                self.links.new(v, n.inputs[i])
            elif hasattr(v, "outputs"):
                self.links.new(v.outputs[0], n.inputs[i])
            else:
                n.inputs[i].default_value = v
        return n.outputs[0]

    def read(self, name):
        return self.add("ShaderNodeAttribute", attribute_name=name).outputs["Fac"]

    def far(self, name):
        """A distance. A mesh that does not carry it is a metre away from everything."""
        return self.do("ABSOLUTE", self.do("SUBTRACT", self.read(name), 1.0))

    def all(self, *parts):
        out = parts[0]
        for p in parts[1:]:
            out = self.do("MULTIPLY", out, p)
        return out

    def sum(self, *parts):
        out = parts[0]
        for p in parts[1:]:
            out = self.do("ADD", out, p)
        return out

    def most(self, *parts):
        out = parts[0]
        for p in parts[1:]:
            out = self.do("MAXIMUM", out, p)
        return out

    def fall(self, distance, reach):
        """1 at the thing itself, dying away over reach."""
        return self.do("EXPONENT", self.do("DIVIDE", distance, -reach))

    def line(self, value, at, wide):
        """A thin band where value passes a level."""
        return self.ramp(self.do("ABSOLUTE", self.do("SUBTRACT", value, at)), wide, 0.0)

    def lattice(self, x, y, z=0.0):
        n = self.add("ShaderNodeCombineXYZ")
        for i, v in enumerate((x, y, z)):
            if hasattr(v, "is_output"):
                self.links.new(v, n.inputs[i])
            else:
                n.inputs[i].default_value = v
        return n


def cement(name, kind, fine, coarse, hexa, keep, rough, grain):
    t = Ground(name)
    at = t.place()
    a, b = t.scan(fine), t.scan(coarse, turn=0.6)
    speck, mote = t.noise(at, 46.0, 3, 0.6).outputs[0], t.noise(at, 210.0, 2, 0.5).outputs[0]
    broad, cloud, small = t.noise(at, 0.13, 4, 0.55).outputs[0], t.noise(at, 0.60, 6, 0.64).outputs[0], t.noise(at, 6.5, 5, 0.68).outputs[0]
    pool, drift = t.noise(at, 0.80, 4, 0.52).outputs[0], t.noise(at, 2.7, 5, 0.62).outputs[0]
    grit = t.do("SUBTRACT", speck, 0.5)
    seam, bay = t.far("seam"), t.read("bay")
    ragged = t.sum(seam, t.do("MULTIPLY", t.do("SUBTRACT", t.noise(at, 24.0, 4, 0.7).outputs[0], 0.5), 0.030))

    # Light and dark: each pour from another barrow, clouds of damp, and the tide lines of puddles that dried
    tone = t.sum(1.0, t.do("MULTIPLY", t.do("SUBTRACT", bay, 0.5), 0.24 if kind == "road" else 0.13), t.do("MULTIPLY", t.do("SUBTRACT", cloud, 0.5), 0.55),
                 t.do("MULTIPLY", t.do("SUBTRACT", small, 0.5), 0.24), t.do("MULTIPLY", t.do("SUBTRACT", broad, 0.5), 0.40))
    level = t.do("ADD", pool, t.do("MULTIPLY", t.do("SUBTRACT", bay, 0.5), 0.08))
    for edge, share in ((0.600, 0.10), (0.632, 0.06), (0.670, 0.07)):
        tone = t.all(tone, t.do("SUBTRACT", 1.0, t.do("MULTIPLY", t.line(level, edge, 0.0065), share)))
    tone = t.all(tone, t.do("SUBTRACT", 1.0, t.do("MULTIPLY", t.ramp(level, 0.600, 0.625), 0.04)))
    bare = t.sum(0.24, t.do("MULTIPLY", t.do("SUBTRACT", drift, 0.5), 1.0), t.do("MULTIPLY", t.fall(seam, 0.02), 0.30))
    lime = slick = None
    waves = groove = None

    if kind == "road":
        kerb, run, lane = t.far("kerb"), t.read("run"), t.read("lane")
        wander = t.do("ADD", lane, t.do("MULTIPLY", t.do("SUBTRACT", t.noise(at, 0.22, 2, 0.5).outputs[0], 0.5), 0.9))
        off = t.do("ABSOLUTE", wander)
        track = t.all(t.ramp(t.do("ABSOLUTE", t.do("SUBTRACT", off, 0.66)), 0.30, 0.05), t.ramp(cloud, 0.34, 0.60))
        oil = t.all(t.ramp(off, 0.42, 0.05), t.ramp(t.noise(at, 11.0, 3, 0.55).outputs[0], 0.63, 0.70), t.ramp(drift, 0.40, 0.58))
        tone = t.all(tone, t.do("SUBTRACT", 1.0, t.do("MULTIPLY", track, 0.17)), t.do("SUBTRACT", 1.0, t.do("MULTIPLY", oil, 0.42)),
                     t.do("SUBTRACT", 1.0, t.do("MULTIPLY", t.fall(seam, 0.024), 0.13)), t.do("SUBTRACT", 1.0, t.do("MULTIPLY", t.fall(kerb, 0.45), 0.07)))
        # The board was sawn from side to side as it was drawn along the bay and left low waves. Then a broom was drawn across.
        s = t.do("ADD", run, t.do("MULTIPLY", t.do("SUBTRACT", t.noise(at, 1.1, 3, 0.5).outputs[0], 0.5), 0.16))
        waves = t.do("ADD", t.do("SINE", t.do("MULTIPLY", s, 71.0)), t.do("MULTIPLY", t.do("SINE", t.do("MULTIPLY", s, 44.0)), 0.7))
        waves = t.all(waves, t.ramp(t.noise(at, 0.9, 3, 0.5).outputs[0], 0.42, 0.66), t.do("SUBTRACT", 1.0, t.do("MULTIPLY", track, 0.8)))
        tone = t.all(tone, t.do("ADD", 1.0, t.do("MULTIPLY", waves, 0.012)))
        broom = t.noise(t.lattice(t.do("MULTIPLY", s, 150.0), t.do("MULTIPLY", lane, 5.0), t.do("MULTIPLY", bay, 40.0)), 1.0, 3, 0.6).outputs[0]
        # Sand blows across the street and stops at the kerb
        reach = t.do("ADD", 0.075, t.do("MULTIPLY", t.ramp(drift, 0.32, 0.72), 0.20))
        sand = t.all(t.do("EXPONENT", t.do("MULTIPLY", t.do("DIVIDE", kerb, reach), -1.0)), t.do("ADD", 0.62, t.do("MULTIPLY", small, 0.75)))
        sand = t.sum(sand, t.do("MULTIPLY", t.ramp(cloud, 0.60, 0.82), 0.34), t.all(t.fall(seam, 0.009), t.ramp(small, 0.42, 0.60), 0.60), t.do("MULTIPLY", track, -0.30))
        lime = t.all(t.fall(kerb, 0.045), t.ramp(t.noise(at, 13.0, 4, 0.7).outputs[0], 0.57, 0.68), 0.75)
        bare = t.sum(bare, t.do("MULTIPLY", track, 0.18))
        slick = t.do("MULTIPLY", track, 0.7)
    elif kind == "walk":
        kerb, wall = t.far("kerb"), t.far("wall")
        # Lines struck with a jointing iron, and the smooth band its plate left on either side
        groove, band = t.ramp(seam, 0.0060, 0.0042), t.ramp(seam, 0.046, 0.036)
        swirl = t.noise(at, 5.0, 3, 0.5)
        swirl.inputs["Distortion"].default_value = 1.6
        swirl = t.do("SUBTRACT", swirl.outputs[0], 0.5)
        way = t.fall(t.do("ABSOLUTE", t.do("SUBTRACT", kerb, 1.25)), 0.55)
        tone = t.all(tone, t.do("SUBTRACT", 1.0, t.do("MULTIPLY", band, 0.05)), t.do("ADD", 1.0, t.all(swirl, 0.16, t.do("SUBTRACT", 1.0, band))),
                     t.do("SUBTRACT", 1.0, t.do("MULTIPLY", t.all(way, cloud), 0.12)))
        foot = t.all(t.fall(wall, 0.075), t.do("ADD", 0.45, t.do("MULTIPLY", drift, 0.95)))
        sand = t.sum(foot, t.do("MULTIPLY", groove, 0.72), t.do("MULTIPLY", t.ramp(cloud, 0.62, 0.84), 0.26), t.do("MULTIPLY", t.fall(t.do("ABSOLUTE", t.do("SUBTRACT", kerb, 0.40)), 0.010), 0.55))
        bare = t.sum(bare, -0.08, t.do("MULTIPLY", band, -0.12))
        slick = t.do("ADD", t.do("MULTIPLY", way, 0.30), t.do("MULTIPLY", band, 0.25))
        broom = None
    else:
        rise = t.far("rise")
        kerbed = t.ramp(t.read("rise"), 0.4, 0.5)                       # 0 on a coping or a step, which is plain cement
        edge = t.do("SUBTRACT", rise, ARRIS)
        corner = t.fall(t.do("ABSOLUTE", edge), 0.016)
        flaw = t.noise(at, 9.0, 5, 0.68).outputs[0]
        knocked = t.all(kerbed, t.ramp(flaw, 0.60, 0.68), t.ramp(t.do("ABSOLUTE", edge), 0.034, 0.012))
        flake = t.noise(at, 4.6, 6, 0.70).outputs[0]
        worn = t.sum(t.do("MULTIPLY", corner, 0.62), t.do("MULTIPLY", t.fall(t.do("ABSOLUTE", t.do("SUBTRACT", edge, 0.16)), 0.09), 0.30), t.do("MULTIPLY", t.fall(rise, 0.022), 0.62))
        lime = t.sum(1.02, t.do("MULTIPLY", t.do("SUBTRACT", flake, 0.5), 2.1), t.do("MULTIPLY", t.do("SUBTRACT", bay, 0.5), 0.22), t.do("MULTIPLY", worn, -1.0),
                     t.do("MULTIPLY", knocked, -1.2), t.do("MULTIPLY", t.fall(seam, 0.006), -1.0))
        lime = t.all(lime, kerbed)
        sand = t.all(kerbed, t.sum(t.all(t.fall(rise, 0.020), t.do("ADD", 0.45, t.do("MULTIPLY", drift, 0.7))), t.do("MULTIPLY", t.ramp(seam, 0.007, 0.002), 0.75)))
        bare = t.sum(bare, t.do("MULTIPLY", knocked, 0.5), t.all(corner, kerbed, 0.25))
        slick, broom, chips = t.all(corner, kerbed, 0.3), None, knocked

    # Colour. Where the skin of fine cement is gone, the sand and small stones of the mix show.
    worn = t.ramp(t.do("ADD", bare, t.do("MULTIPLY", grit, 0.9)), 0.35, 0.65)
    c = t.mix(t.tinted(fine, M.srgb(hexa), keep, a[0]), t.tinted(coarse, M.shade(M.srgb(hexa), 0.93), 1.15, b[0]), worn)
    c = t.mix(c, t.mix((0.93, 0.925, 0.91, 1), (1.06, 1.06, 1.055, 1), mote), 1.0, "MULTIPLY")
    # Some pours are warmer than others: another sand, or another sack. Learnt from the reviewer's street.
    c = t.mix(c, t.mix((1.035, 1.0, 0.945, 1), (0.975, 0.995, 1.025, 1), t.do("FRACT", t.do("MULTIPLY", bay, 7.3))), 1.0, "MULTIPLY")
    c = t.mix(c, t.mix((0.45, 0.455, 0.46, 1), (1.55, 1.53, 1.48, 1), t.do("DIVIDE", t.do("SUBTRACT", tone, 0.45), 1.1)), 1.0, "MULTIPLY")
    if lime:
        c = t.mix(c, M.srgb("d9d3c5"), t.ramp(t.do("ADD", lime, t.do("MULTIPLY", grit, 1.1)), 0.42, 0.62))
    dust = t.ramp(t.do("ADD", sand, t.do("MULTIPLY", grit, 1.25)), 0.36, 0.86)
    c = t.mix(c, t.mix(M.srgb("a0968a"), M.srgb("b9af9f"), mote), t.do("MULTIPLY", dust, 0.80))
    s = t.shader(None, rough)
    t.links.new(c, s.inputs["Base Color"])
    dull = t.mix((rough + 0.05,) * 3 + (1,), (rough - 0.24,) * 3 + (1,), slick)
    t.links.new(t.mix(dull, (0.95, 0.95, 0.95, 1), dust), s.inputs["Roughness"])

    # Relief, from the broad to the fine
    chip = t.ramp(ragged, 0.004, -0.006)
    n = t.bump(cloud, 0.20, 0.010)
    if waves:
        n = t.bump(t.do("MULTIPLY_ADD", waves, 0.25, 0.5), 0.8, 0.0011, n)
    if kind == "road":
        n = t.bump(t.do("SUBTRACT", 1.0, t.most(chip, t.ramp(seam, 0.012, 0.002))), 0.9, 0.0090, n)
        n = t.bump(t.do("MULTIPLY", t.do("MINIMUM", sand, 1.0), t.do("ADD", 0.6, t.do("MULTIPLY", small, 0.8))), 0.8, 0.0070, n)
    elif kind == "walk":
        n = t.bump(t.do("SUBTRACT", 1.0, groove), 0.9, 0.0050, n)
        n = t.bump(t.do("ADD", t.do("MULTIPLY", swirl, t.do("SUBTRACT", 1.0, band)), 0.5), 0.6, 0.0012, n)
    else:
        n = t.bump(t.do("SUBTRACT", 1.0, chips), 0.95, 0.0100, n)
        n = t.bump(t.ramp(t.do("ADD", lime, t.do("MULTIPLY", grit, 1.1)), 0.42, 0.62), 0.6, 0.0009, n)
    if broom:
        n = t.bump(broom, 0.30, 0.0016, n)
    t.link(t.bump(t.mix(a[2], b[2], worn), 0.75, grain, n), s.inputs["Normal"])
    return t.mat


def bitumen(name="Bitumen joint"):
    """Poured from a can along the joint, and four years under dust since."""
    t = Ground(name)
    at = t.place()
    speck, patch = t.noise(at, 60.0, 3, 0.6).outputs[0], t.noise(at, 3.0, 4, 0.6).outputs[0]
    c = t.mix((0.050, 0.047, 0.043, 1), (0.150, 0.139, 0.121, 1), speck)
    c = t.mix(c, M.srgb("a0968a"), t.do("MULTIPLY", t.ramp(t.do("ADD", patch, t.do("MULTIPLY", t.do("SUBTRACT", speck, 0.5), 0.5)), 0.44, 0.66), 0.85))
    s = t.shader(None, 0.72)
    t.links.new(c, s.inputs["Base Color"])
    t.link(t.bump(speck, 0.5, 0.0015), s.inputs["Normal"])
    return t.mat


def palette():
    """Roadway, footpath and kerb, the joints between the bays, and the iron of the gullies."""
    return dict(road=cement("Street cement", "road", "gravel_concrete_04", "gravel_concrete", "989286", 0.62, 0.86, 0.0035),
                walk=cement("Footpath cement", "walk", "granular_concrete", "gravel_concrete_04", "aaa293", 0.60, 0.80, 0.0020),
                kerb=cement("Kerb cement", "kerb", "gravel_concrete", "gravel_concrete_04", "b4ac9c", 0.60, 0.84, 0.0030),
                tar=bitumen(), iron=M.paint("Gully iron", "2d2c2a", 0.6, 0.5))
