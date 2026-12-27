"""Refresh the offline inspection viewer after editing codex.csv. Does not change review decisions."""
import csv
import json
from pathlib import Path

root = Path(__file__).resolve().parent
titles = {
    'hotel-salone': 'The hotel lounge', 'school-copybook': 'The inkwell', 'villas-coffee': 'Breakfast at the villa',
    'townhall-letters': 'A letter for the post', 'querini-hero': 'Coffee on Via Querini',
    'hospital-hero': 'The hospital floor', 'church-hero': 'At the altar', 'school-sea': 'The school by the sea',
    'barracks-hero': 'The ward', 'balilla-hero': 'The vaulting horse', 'gonia-mansion-front': 'Casa Rossa',
    'villas-a-front': 'The villa gate', 'customs-arms': 'The customs tiles', 'townhall-piazza': 'The square',
    'townhall-bicycle': 'The bicycle', 'townhall-hall': 'The town hall stair', 'cinema-hall': 'The back row', 'cinema-balcony': 'From the balcony',
    'story-corridor': 'Caserma Regina', 'school-dusk': 'The school at dusk', 'hotel-dusk': 'The hotel at dusk',
    'film': 'After the rain', 'story-dusk': 'Outside the cinema', 'story-front': 'The waterfront',
    'story-bay': 'The bay', 'story-promenade': 'The promenade',
}
# A different encoding carries the model date in the page manifest.
copies = {('townhall-bicycle', '2026-12-26T20:06:10+00:00'): '../pictures/page/townhall-bicycle-1600.jpg'}


def rows(name):
    with (root / name).open(encoding='utf8', newline='') as f:
        return list(csv.DictReader(f))


def build():
    made = {(r['picture'], r['drawn']): r['maker'] for r in rows('made.csv')}
    order = list(titles)
    cases = []
    for row in rows('codex.csv'):
        key = row['picture']
        version = (key, row['drawn'])
        path = copies.get(version, key + '.jpg')
        if not (root / path).is_file():
            raise FileNotFoundError(path)
        title = titles.get(key, key.replace('-', ' ').capitalize())
        if version in copies:
            title += ' · page'
        slug = key + ('-page' if version in copies else '')
        if any(r['slug'] == slug for r in cases):
            raise ValueError(f'Map each version of {key} to its own photograph and address')
        cases.append(dict(**row, maker=made.get(version, 'renderer'), title=title, src=path, slug=slug))
    cases.sort(key=lambda r: order.index(r['picture']) if r['picture'] in order else len(order))
    data = json.dumps(cases, indent=2, ensure_ascii=False)
    (root / 'readings.js').write_text('// From codex.csv via readings.py\nconst readings = ' + data + '\n', encoding='utf8')


if __name__ == '__main__':
    build()
