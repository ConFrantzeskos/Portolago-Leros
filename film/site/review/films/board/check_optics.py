"""A desk check for two specific iGuzzini Q724 configurations. See optics.md.

Usage: python3 check_optics.py [directory with the four original files]
No argument runs only the known-answer checks. No network, model or image access.
"""
import argparse
from math import cos, fsum, isclose, isfinite, pi, radians, sin, tan
from pathlib import Path

# Basenames, catalogue identifier, laboratory test, delivered lm, nominal full degrees.
UNITS = [
    ('q724_b95b', 'Q724_B95B', 'Q7250000.RV0', 1360, 13),
    ('q724_x258_x246_b95b', 'Q724+X246+X258_B95B', 'Q725X258.RV0', 833, 14),
]


def require(ok, message):
    if not ok:
        raise ValueError(message)


def flux(angles, planes):
    """Integral in lm for a rotational beam or an evenly sampled mirrored quadrant."""
    def integral(values):
        # Linear interpolation of intensity. Integrate against sin(theta) exactly.
        return fsum(u*cos(a) - v*cos(b) + (v-u)*(sin(b)-sin(a))/(b-a)
                    for a, b, u, v in zip(rad, rad[1:], values, values[1:]))
    rad = list(map(radians, angles))
    vals = [integral(row) for row in planes]
    if len(vals) == 1:
        return 2*pi*vals[0]
    return 2*pi*(fsum(vals) - .5*(vals[0]+vals[-1]))/(len(vals)-1)


def full_angle(angles, values, fraction):
    """Full first-lobe width of a symmetric distribution at a fraction of peak."""
    peak = values[0]
    require(peak > 0 and peak == max(values), 'Off-axis peak')
    level = fraction*peak
    for a, b, u, v in zip(angles, angles[1:], values, values[1:]):
        if u > level >= v:
            return 2*(a + (b-a)*(u-level)/(u-v))
    raise ValueError('No crossing in the first lobe')


def self_test():
    checks = [
        (flux([0, 11, 90], [[3]*3]), 6*pi),
        (flux([0, 80, 180], [[3]*3]), 12*pi),
        (flux([0, 90], [[1, 1], [2, 2], [3, 3]]), 4*pi),
        (flux([0, 90], [[10, 0]]), 20*pi-40),
        (full_angle([0, 90], [10, 0], .5), 90),
        (full_angle([0, 90], [10, 0], .1), 162),
    ]
    require(all(isclose(x, expected, abs_tol=1e-9) for x, expected in checks), 'Known beam failed')
    for bad in ([1, 2], [1, .9]):
        try:
            full_angle([0, 90], bad, .5)
        except ValueError:
            continue
        raise ValueError('Accepted an unsupported profile')
    print('Eight known cases passed.')


def read_pair(folder, unit):
    name, sku, test, lm, _ = unit
    prefix = folder / name
    text = prefix.with_suffix('.ies').read_text(encoding='latin1')
    header, body = text.split('TILT=NONE')
    info = {line[1:].split(']', 1)[0]: line.split(']', 1)[1].strip()
            for line in header.splitlines() if line.startswith('[')}
    require(header.startswith('IESNA:LM-63-2002') and info['LUMCAT'] == sku
            and info['TEST'] == test and info['ISSUEDATE'] == '23/04/2018'
            and '2700K' in info['LUMINAIRE'], 'Unexpected IES identity')
    require(float(info['_ABSOLUTELUMENS'].split()[0]) == lm, 'Unexpected delivered lumens')
    values = list(map(float, body.split()))
    h = [0] if name == UNITS[0][0] else list(range(0, 91, 5))
    g = list(range(91))
    require(values[:7] == [1, -1, 1, 91, len(h), 1, 2] and values[10:13] == [1, 1, 14.3]
            and values[13:104] == g and values[104:104+len(h)] == h,
            'Unexpected IES scale, power, symmetry or angles')
    cd = values[104+len(h):]
    src = prefix.with_suffix('.ldt').read_text(encoding='latin1').splitlines()
    require(src[7] == test and src[9].lower() == name and src[29] == 'ww/2700'
            and float(src[31]) == 14.3, 'Unexpected LDT identity')
    require(src[2] == ('1' if len(h) == 1 else '4') and src[3:7] == ['72','5.0','91','1.0']
            and src[23:27] == ['1.00','0.00','1','1']
            and list(map(float, src[42:114])) == list(range(0, 360, 5))
            and list(map(float, src[114:205])) == g, 'Unexpected LDT format')
    # The LDT ordinates are cd per 1000 bare source lm. Do not multiply LOR twice.
    source = float(src[28])
    require(source == 1700 and isclose(source*float(src[22])/100, lm), 'LDT flux mismatch')
    other = [float(n)*source/1000 for n in src[205:]]
    require(len(cd) == len(other) == 91*len(h)
            and all(isfinite(i) and i >= 0 for i in cd+other), 'Incomplete or invalid intensity')
    worst = max(abs(a-b) for a, b in zip(cd, other))
    return g, [cd[i:i+91] for i in range(0, len(cd), 91)], worst


def measure(folder, unit, throw):
    _, sku, _, output, nominal = unit
    angles, rows, error = read_pair(folder, unit)
    total = flux(angles, rows)
    print(f'{sku}   {total:.2f} lm integrated / {output} lm declared   max pair error {error:.3f} cd')
    print(f'  {rows[0][0]:.1f} cd on axis, {rows[0][0]/throw**2:.2f} lx normal at {throw:g} m')
    print(f'  at 30 degrees off axis C0 / C90    {rows[0][30]:.3f} / {rows[-1][30]:.3f} cd')
    problems = []
    if abs(total/output-1) > .01 or error > .6:
        problems.append('Flux or file-pair discrepancy')
    for fraction in (.5, .1):
        spans = [full_angle(angles, row, fraction) for row in rows]
        low, high = min(spans), max(spans)
        widths = [2*throw*tan(radians(a/2)) for a in (low, high)]
        print(f'  {fraction:.0%} full angle {low:.3f}–{high:.3f}°  width {widths[0]:.3f}–{widths[1]:.3f} m')
        if fraction == .5 and max(abs(x-nominal) for x in spans) > .5:
            problems.append(f'Some half-peak angles differ from {nominal}° by more than 0.5°')
    for fault in problems:
        print('  HOLD', fault)
    return problems


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', nargs='?', type=Path)
    parser.add_argument('--throw', type=float, default=13.6)
    args = parser.parse_args()
    self_test()
    if args.folder:
        require(isfinite(args.throw) and args.throw > 0, 'Use a positive throw')
        results = [measure(args.folder, unit, args.throw) for unit in UNITS]
        raise SystemExit(int(any(results)))
