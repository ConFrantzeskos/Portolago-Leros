"""Build both the repository boards and an offline screening copy. No network calls."""
import json
from pathlib import Path

here = Path(__file__).resolve().parent


def image(name):
    path = {'plan':'../../../archive/plan-1934-900.jpg',
            'basil':'basil.jpg','loaf':'loaf.jpg',
            'villa':'../../pictures/a-north/unreal/an-living-cycles.jpg',
            'regina':'../../ideas/regina-unlit.jpg'}.get(name)
    if not path:
        path = '../../pictures/' + (name + '.jpg' if '/' in name else 'early/' + name + '-800.jpg')
    assert (here/path).is_file(), path
    return path


boards = []
for part in (here/'round-one.txt').read_text().strip().split('\n\n'):
    header,*body = part.splitlines()
    title,kind,duration,hero = header[2:].split(' | ')
    idea = [line for line in body if not line.startswith(('@ ','! '))]
    frames = []
    for line in body:
        if line.startswith('@ '):
            key,label,shot,move,sound = line[2:].split(' | ')
            frames.append(dict(img=image(key),label=label,shot=shot,move=move,sound=sound))
    assert len(idea)==5 and len(frames)==6 and body[-1].startswith('! ')
    boards.append(dict(title=title,kind=kind,time=duration,hero=image(hero),idea=idea,frames=frames,trial=body[-1][2:]))
assert len(boards)>=4
md = ['# Portolago · Round one', '', 'Four independent proposals for the main film. Each has six anchor frames. Durations are proposals. These are pictures for the editor, with a proposed camera move and sound for each. The frames are from the working model unless credited otherwise. Some stand in for a different time or for a move that still needs to be made. No voice or music.', '', '[Exchange with Antigravity](exchange.md)']
for i,b in enumerate(boards,1):
    md += ['',f"## {i} · {b['title']}",'',f"*{b['kind']} · {b['time']}*", '']
    md += ['- '+s for s in b['idea']]
    for j,f in enumerate(b['frames'],1):
        md += ['',f"### {i}.{j} · {f['label']} · {f['shot']}",'',f"![{f['label']}]({f['img']})",'',f['move'],'',f"*{f['sound']}*"]
    md += ['', '**First test**', '', b['trial']]
md += ['', '## Sources and limits','',
       'The 1934 plan belongs to the Historical Archive of the Dodecanese, Rhodes. It is reproduced in Martinoli and Perotti, 1999, p. 264. [Archive list](../../../archive/list.csv). The wide ship views and the bow are [rough effects studies](../../raid.md). The basil is picture 96 of the renderer’s still life, printed at 640 pixels. [The page manuscript](../../copy/page.md) carries the sources for the history, including the boy’s account of the flag, the apple and his swim. [The film script](../../../../short/script.md) gives the evidence numbers. The four arrangements of the market are staging. The sounds are proposals. The school and cinema pictures show the model, not photographic records of the present day.']
extras = []
if (here/'extras.txt').exists():
    shorts = ['# The raid and the nineteen walks · Round one','','[Main film](README.md)','','## The raid · Two frames to keep','','The hill is a stand-in and the bow lacks smoke and a wake. Both pictures are working studies. I would keep the quay wide open and omit the reversed action in shot 05. The sound can give us the steam from the British ship. The final empty water belongs to the same hold as the bow.']
    for i,line in enumerate((here/'extras.txt').read_text().splitlines()):
        key,label,shot,move,sound = line.split(' | ')
        img=image(key)
        extras.append(dict(img=img,label=label,shot=shot,move=move,sound=sound))
        if i==2:
            shorts += ['', '## The walks · One invitation apiece','','These are the frames I would put on the film cards. Each line describes what the shot could do. The owner’s existing market film stays as it is. The school, barracks and camera moves need the current model before filming.']
        shorts += ['',f"### {i+1 if i<2 else i-1} · {label}",'',f"![{shot}]({img})",'',f'**{shot}**','',move,'',f'*{sound}*']
    assert len(extras)==21
    (here/'shorts.md').write_text('\n'.join(shorts)+'\n')

if (here/'extras.txt').exists():
    md += ['', '[The raid and the nineteen walks](shorts.md)']
if (here/'screen.html').exists():
    md.insert(2,'[Open the screening copy locally](index.html)\n')
    data = dict(main=boards,extras=extras)
    (here/'index.html').write_text((here/'screen.html').read_text().replace('/* BOARDS */',json.dumps(data,ensure_ascii=False)))
(here/'README.md').write_text('\n'.join(md)+'\n')
