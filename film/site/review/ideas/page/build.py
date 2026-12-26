"""Rebuild the local, offline edition, using the branch's text and plates."""
from pathlib import Path
import json
import re

here = Path(__file__).resolve().parent
site = here.parents[2]
pictures = here.parents[1] / 'pictures/page'
images = {f'stills/{p.name[:-8]}': [800] for p in pictures.glob('*-800.jpg')}
images.update({f'compare/{p.name[:-8]}': [800] for p in (here/'compare').glob('*-800.jpg')})
assert 'stills/market-south-east' not in images
page = (site / 'index.html').read_text()
page = page.replace('href="style.css?v=9"', 'href="../../../style.css"')
page = page.replace('<script src="media/files.js" defer></script>',
                    '<link rel="stylesheet" href="book.css">\n<script src="files.js" defer></script>')
page = page.replace('src="site.js?v=9"', 'src="reader.js"').replace('</head>', '<script src="book.js" defer></script>\n</head>')
page = re.sub(r'(?<=[" ,])((?:island|archive|models)/[\w-]+\.jpg)', r'../../../\1', page)
# Do not request a missing size from the file system during HTML parsing.
def plate(match):
    tag, key = match.group(), match.group(1)
    tag = re.sub(r' srcset="[^"]+"', '', tag)
    path = '../../pictures/page/' + key + '-800.jpg'
    attr = 'src="'+path+'"' if 'stills/'+key in images else 'data-wait="'+key+'"'
    return re.sub('src="[^"]+"', attr, tag, count=1)
page = re.sub(r'<img [^>]*?src="media/stills/([^"]+?)(?:-800|-1600)?\.jpg"[^>]*>', plate, page)
reader = (site / 'site.js').read_text().replace('archive/${o.file}', '../../../archive/${o.file}').replace('captions/portolago-film','../../../captions/portolago-film')
reader = re.sub(r'^const src = .*$', "const src = name => name.replace(/^stills[/]/, '../../pictures/page/') + '-800.jpg'", reader, flags=re.M)
reader = re.sub('^const nameOf = .*$', """const nameOf = url => url?.match(/(?:pictures[/]page|compare)[/]([^/]+)-800[.]jpg$/) ? url.replace('../../pictures/page/', 'stills/').slice(0,-8) : null""", reader,flags=re.M)
reader = reader.replace("const name = nameOf(img.getAttribute('src'))", "const name = img.dataset.wait ? 'stills/' + img.dataset.wait : nameOf(img.getAttribute('src'))")
assert 'src="reader.js"' in page and 'href="../../../style.css"' in page
(here/'index.html').write_text(page)
(here/'files.js').write_text('window.portolagoFiles = ' + json.dumps(dict(pictures=images, films={}), sort_keys=True) + '\n')
(here/'reader.js').write_text(reader)
