"""Alternative effect for shot 43. Supply sound.py from the short film."""
import numpy as np


def sawing(sound, seconds, rng, last):
    """One moving blade. The last cutting stroke ends at the picture cut."""
    s = sound
    bed = s.Bed(seconds)
    end = last
    cutting = True
    while end > .32:
        dur = rng.uniform(.31, .40) if cutting else rng.uniform(.24, .31)
        start = max(0., end - dur)
        t = s.clock(end - start)
        speed = np.sin(np.pi * t / (end - start)).clip(0, 1) ** .65
        rate = rng.uniform(112., 136.) if cutting else rng.uniform(145., 165.)
        phase = np.cumsum(speed * rate) * (2 * np.pi / s.FS)
        rough = rng.standard_normal(len(t), dtype='f')
        # A tooth catches in the cut. Only the wood keeps ringing on the return.
        pulse = (.5 + .5 * np.sin(phase)) ** 3
        friction = s.tone(rough, [(110,-35),(400,-9),(1150,0),(3100,-1),(7900,-25)])
        plank = s.tone(rough, [(90,-40),(240,-6),(325,4),(415,-8),(620,-5),(940,-34)])
        y = friction * (.16 + 1.4 * pulse) + .55 * plank
        y *= speed ** (1.05 if cutting else 1.6)
        bed.put(start, y.astype('f'), .25, .11 if cutting else .054)
        end = start - rng.uniform(.008, .026)
        cutting = not cutting
    return bed.dry
