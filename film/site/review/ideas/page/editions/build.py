"""Build the offline reading proof from the E50 manuscripts on antigravity/evidence."""
import csv
import json
import re
from html import escape
from pathlib import Path
from subprocess import check_output

HERE = Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / 'film/site/archive/list.csv').is_file())
SITE = ROOT / 'film/site'
REV = '1256ad97f7a445ef34f624abb3525e00d92d09b6'
with (SITE / 'archive/list.csv').open(encoding='utf-8', newline='') as f:
    SOURCES = {p['file'][:-4]: p for p in csv.DictReader(f)}
MARKET = next(p for p in json.loads((SITE / 'places.json').read_text(encoding='utf-8'))['places'] if p['key'] == 'market')
PHOTO = next(p['name'] for p in MARKET['pairs'] if p['was'] == 'photograph')
SIZE = {'officers-1912': (674, 500), 'lepida-plan': (1698, 1070),
        'dornier-1934': (738, 490), 'flying-boats': (640, 449), 'market-1936': (1217, 913)}
TITLES = {'it': 'Portolago', 'el': 'Λακκί'}


def parse(lang):
    path = f'film/site/review/copy/page.{lang}.md'
    md = check_output(['git', 'show', f'{REV}:{path}'], cwd=ROOT, encoding='utf-8')
    # The writer's notes include real-looking tags and quoted passages.
    clean = re.sub(r'<!--.*?-->', '', md, flags=re.S).strip()
    keys = ['FIXED TEXTS', 'THE DATES', 'chapter lake', 'building market', 'building hospital']
    if re.findall(r'^# (.+)$', clean, re.M) != keys:
        raise ValueError(f'Unexpected sections in {path}')
    _, fixed, history, chapter, market, hospital = re.split(r'^# .+\n', clean, flags=re.M)
    found = re.split(r'^\[\[fixed (\d+)\]\]\n', fixed, flags=re.M)
    assert not found[0].strip() and list(map(int, found[1::2])) == list(range(1, 23))
    phrases = [''] + [p.strip() for p in found[2::2]]
    eras = []
    for line in history.strip().splitlines():
        if line.startswith('## '):
            eras.append((line[3:], []))
        elif line.strip():
            year, text = line.split(': ', 1)
            assert year.isdigit()
            eras[-1][1].append((year, text))
    title, captions, groups = None, {}, []
    for line in chapter.strip().splitlines():
        if line == '[[text]]':
            groups.append([])
        elif line.startswith('## '):
            title = line[3:]
        elif line.startswith('[['):
            tag, *words = line[2:-2].split(' | ')
            kind, *names = tag.split()
            assert kind in ('two', 'plate', 'side', 'sheet') and len(words) == len(names)
            captions.update(zip(names, words))
        elif line.strip():
            groups[-1].append(line)
    # Never attach a reconstruction's caption to an unrelated photograph.
    assert title and len(groups) == 2
    assert set(captions) - set(SIZE) == {'story-bay', 'story-gum', 'story-reeds'}
    assert set(captions) & set(SIZE) == set(SIZE) - {PHOTO}
    entries = {}
    for key, block in [('market', market), ('hospital', hospital)]:
        heading, *lines = [line for line in block.splitlines() if line.strip()]
        assert heading.startswith('*') and heading.endswith('*')
        name, local, facts = heading[1:-1].split(' · ', 2)
        entries[key] = (name, local, facts, lines)
    return phrases, eras, title, groups, captions, entries


def inline(text):
    if text.count('*') % 2:
        raise ValueError(text)
    return re.sub(r'\*([^*]+)\*', r'<em>\1</em>', escape(text, quote=False))


def prose(lines):
    return '\n'.join(f'<p>{inline(line)}</p>' for line in lines)


def render(lang, data):
    fixed, eras, title, groups, captions, entries = data
    f = [inline(text) for text in fixed]

    def mark(key):
        return f'id="{lang}-{key}" data-pair="{key}"'

    def link(key, words):
        return f'<a href="#{lang}-{key}">{words}</a>'

    def plate(key):
        item = SOURCES[key]
        assert (SITE / 'archive' / item['file']).is_file()
        src = '../../../../archive/' + item['file']
        caption = captions.get(key, entries['market'][0] + ' · ' + PHOTO.split('-')[-1])
        width, height = SIZE[key]
        return f'''<figure class="original" id="{lang}-photo-{key}">
<a href="{src}"><img src="{src}" loading="lazy" alt="{escape(caption)}" width="{width}" height="{height}"></a>
<figcaption>{inline(caption)} <a class="citation" href="#{lang}-ref-{key}">[{list(SIZE).index(key)+1}]</a></figcaption>
</figure>'''

    def short(key, i):
        return f'<section {mark(key)} class="wide brief"><h2>{f[i]}</h2><p class="prose">{f[i+1]}</p></section>'

    quote, credit = f[2].rsplit(' — ', 1)
    original, _, quote = quote.rpartition('\n')
    parallel = f'<p class="parallel" lang="it">{original}</p>' if original else ''
    parts = [f'''<article lang="{lang}" id="{lang}">
<header {mark("opening")} class="wide mast">
<h1>{TITLES[lang]}</h1><p>{f[1]}</p>
</header>
<nav class="wide pointers">
{link('lake', inline(title))}
{link('market', inline(entries['market'][1]))}
{link('hospital', inline(entries['hospital'][1]))}
{link('history', inline(fixed[15].replace('*','')))}
</nav>
<section {mark("intro")} class="intro wide">
<blockquote>{parallel}<p>{quote}</p><footer>— {credit}</footer></blockquote>
<div class="prose"><p>{f[3]}</p><p>{f[4]}</p></div>
</section>
<section {mark("lake")} class="spread wide">
{plate('officers-1912')}
<div class="telling"><h2><span class="folio" aria-hidden="true">01</span>{inline(title)}</h2>
<div class="prose">{prose(groups[0])}</div></div>
</section>
<section {mark("lepida")} class="spread wide">
{plate('lepida-plan')}
<div class="prose">{prose(groups[1])}</div>
</section>
<div {mark("air")} class="wide air">{plate('dornier-1934')}{plate('flying-boats')}</div>''',
             short('map', 5), short('buildings', 7)]
    for key, (name, local, facts, lines) in entries.items():
        detail = [f'<section {mark(key)} class="wide place">',
                  f'<header><h2 lang="it">{inline(name)}</h2><p>{inline(local)} · {inline(facts)}</p></header>',
                  '<div class="columns">', plate(PHOTO) if key == 'market' else '', '<div class="prose">']
        for line in lines:
            if line.startswith('STORY: '):
                detail.append(f'<h3 {mark(key+"-story")}>{inline(line[7:])}</h3>')
            elif line.startswith('TODAY: '):
                detail.append(f'<p {mark(key+"-today")} class="current">{inline(line[7:])}</p>')
            elif line.startswith('FILM: '):
                detail.append(f'<p {mark(key+"-film")} class="walk">{inline(line[6:])}</p>')
            else:
                detail.append(f'<p>{inline(line)}</p>')
        parts.extend(detail + ['</div></div></section>'])
    parts.extend([short('lost', 9), short('films', 11), short('island', 13),
                  f'<section {mark("history")} class="history wide">',
                  f'<div class="heading"><h2>{f[15]}</h2><p>{f[16]}</p></div>',
                  '<nav class="jump">'])
    for _, dates in eras:
        parts.append(link('era-' + dates[0][0], dates[0][0] + '–' + dates[-1][0]))
    parts.append('</nav>')
    for heading, dates in eras:
        parts.append(f'<div class="era" {mark("era-"+dates[0][0])}><h3>{inline(heading)}</h3><dl>')
        for year, text in dates:
            parts.append(f'<div {mark(year)}><dt>{year}</dt><dd>{inline(text)}</dd></div>')
        parts.append('</dl></div>')
    parts.extend(['</section>', f'<section {mark("made")} class="wide brief"><h2>{f[17]}</h2>',
                  f'<div class="prose">{prose(fixed[18:22])}</div></section>',
                  f'<section {mark("archive")} class="wide brief"><h2>{f[22]}</h2><ol class="credits">'])
    for n, key in enumerate(SIZE, 1):
        item = SOURCES[key]
        parts.append(f'<li id="{lang}-ref-{key}"><a href="#{lang}-photo-{key}">[{n}]</a>'
                     f'<a href="{escape(item["link"])}" rel="noreferrer">{escape(item["source"])}</a></li>')
    parts.append('</ol></section></article>')
    return '\n'.join(parts)


if __name__ == '__main__':
    originals = {lang: parse(lang) for lang in TITLES}
    years = [[year for _, rows in data[1] for year, _ in rows] for data in originals.values()]
    assert years[0] == years[1] and len(years[0]) == 22
    it, el = (render(lang, data) for lang, data in originals.items())
    assert re.findall('data-pair="(.*?)"', it) == re.findall('data-pair="(.*?)"', el)
    html = f'''<!doctype html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Portolago · Λακκί</title>
<link rel="stylesheet" href="../../../../style.css">
<link rel="stylesheet" href="../book.css">
<link rel="stylesheet" href="editions.css">
<script src="editions.js" defer></script>
</head>
<body>
<header class="wide edition-bar">
<a class="brand" href="#it-opening">Portolago <span lang="el">Λακκί</span></a>
<nav class="languages">
<a href="../index.html" lang="en" hreflang="en">English</a>
<a href="#it-opening" lang="it" hreflang="it">Italiano</a>
<a href="#el-opening" lang="el" hreflang="el">Ελληνικά</a>
</nav>
</header>
<main>
{it}
{el}
</main>
</body>
</html>
'''
    ids = re.findall(r' id="([^"]+)"', html)
    assert len(ids) == len(set(ids)) and set(re.findall(r'href="#([^"]+)"', html)) <= set(ids)
    assert not any(x in html for x in ('<!--', '[[', 'FIXED TEXTS', 'TODAY:', 'STORY:', 'FILM:'))
    (HERE / 'index.html').write_text(html, encoding='utf-8')
