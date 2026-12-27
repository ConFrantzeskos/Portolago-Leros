"""Check the centre-ray log of the Mercato study. This cannot certify a fitting."""
from collections import Counter
import csv
from math import dist, isfinite
from pathlib import Path
import sys

# Each family may hit the intended material or something set out on it.
families = {
    'clock': ('applied hour', 'shaft core', 'openwork hand'),
    'facade': ('shaft core', 'plaster', 'rendered wall'),
    'arcade': ('circular_roof_middle',), 'columns': ('market_column_',),
    'counter': ('Bar •', 'olives', 'Wind light', 'Bottle', 'glass'),
    'candles': ('Wind light',), 'posts': ('Bar •', 'Reading lamp'),
    'gates': ('terrazzo', 'inlay'), 'kitchen': ('Standing pass',),
    'palms': ('Two palms • mature',), 'stalls': ('stall back',),
    'tables': ('Kerbside table', 'Coffee left', 'olives', 'glass', 'supper'),
    'tiles': ('Bar •',),
}


def check(rows):
    totals = Counter()
    for n, row in enumerate(rows, 2):
        circuit = row['circuit']
        totals[circuit] += 1
        xyz = tuple(float(row[k]) for k in ['x','y','z','aimX','aimY','aimZ'])
        throw = float(row['throwM'])
        power = float(row['cyclesPower'])
        if not all(map(isfinite, (*xyz,throw,power))) or min(throw,power) <= 0:
            yield n, 'invalid geometry or power'
        if abs(dist(xyz[:3],xyz[3:])-throw) > .001:
            yield n, 'throw disagrees with endpoints'
        if not row['support'].strip() or not row['receiver'].strip():
            yield n, 'missing support or receiver'
        if not any(word in row['firstHit'] for word in families.get(circuit, ())):
            yield n, f"{circuit} aiming at {row['receiver']} hit {row['firstHit'] or 'nothing'}"
        if not row['hitM'] or not 0 < float(row['hitM']) <= throw + .251:
            yield n, 'missing or out-of-range intersection'
    for missing in sorted(set(families)-set(totals)):
        yield 0, 'missing circuit '+missing


def self_test():
    """A 3–4–5 throw on each circuit plus deliberately bad inputs."""
    rows = [dict(circuit=key, support='test', x=0, y=0, z=0, aimX=3, aimY=4, aimZ=0,
                 throwM=5, hitM=5, cyclesPower=1, receiver='target', firstHit=hits[0])
            for key, hits in families.items()]
    if list(check(rows)) or not list(check(rows[1:])):
        raise ValueError('Circuit coverage test failed')
    for key, value in (('throwM', 8), ('support', ''), ('receiver', ''),
                       ('cyclesPower', 'nan'), ('hitM', 6), ('firstHit', 'wrong window')):
        bad = [dict(rows[0], **{key: value}), *rows[1:]]
        if not list(check(bad)):
            raise ValueError('Failed to reject bad ' + key)


if __name__ == '__main__':
    self_test()
    with Path(sys.argv[1]).open(encoding='utf8',newline='') as source:
        rows = list(csv.DictReader(source))
    faults = list(check(rows))
    print(len(rows),'sources in',len(set(r['circuit'] for r in rows)),'circuits')
    for n, reason in faults:
        print('HOLD',n,reason)
    print('Centre-ray test only. Check housing, penumbra, glare, colour and spill separately.')
    sys.exit(bool(faults))
