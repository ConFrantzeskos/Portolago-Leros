"""Make ten local reading boards. The two kinds of image never share a caption."""
import csv
from pathlib import Path
from html import escape
from xml.etree import ElementTree
import json

here = Path(__file__).resolve().parent
review = here.parents[2]
site = review.parent
with (site/'archive/list.csv').open(encoding='utf-8') as f:
    sources = {p['file']:p for p in csv.DictReader(f)}
sites = {p['key'] for p in json.loads((site/'places.json').read_text())['places']}

# Product, page building, archive, local time, place, title, proposed action, fabric, new piece
studies = [
('flats','palazzine','flats.jpg','06:12','The flats','The upstairs signal',
'The first blue stripe slips down the wall. From a kitchen across the street a second blind answers. These two have been saying good morning for years.',
'Repair the open stairs and keep the landings clear. Follow the edge of the slab with a narrow roller.',
'Blue and unbleached canvas on hinged arms. One line of rust red stitched just inside the hem catches the low sun.'),
('villa','villas','villa.jpg','07:03','An officer’s villa','Breakfast in the round',
'A spoon rattles on the draining board. Follow a drop of juice round the bowl. Look up and the dining room carries on the curve.',
'Free the sticking window leaves. Keep the round corner of the house for breakfast with the windows open.',
'A local potter could throw the dish and comb the ribs of the press into wet clay. The juice runs through small holes. The pips stay behind.'),
('hospital','hospital',None,'08:18','The general hospital','Stay a little',
'The bus has gone. After a long night on the ward, two people sit on the cooler end of the bench. There is room for one to lean against the other.',
'Work with the hospital as it stands. Keep the entrance route free. Repair surviving terrazzo at the edges before laying a new strip.',
'A shallow crescent of ash slats in the shade. A firm arm at either end helps someone stand. A wheelchair can draw up alongside.'),
('school','school','school-front.jpg','09:12','The primary school','One out of time',
'It is summer. The schoolyard is open for dancing. Twelve heels hit together. A thirteenth comes down late, pauses, then tries again.',
'Keep the arches open, mend the worn step and let the shade reach the edge of the dance floor.',
'Cut a handhold into each light stool so a child can carry it outside. Stack them by the wall in small towers of pomegranate red, blue and yellow.'),
('square','townhall','square.jpg','10:15','The town hall arcade','A glass of water',
'The woman who sets out the tables knows where the sun will be in half an hour. She puts the glass of water exactly where the shadow will arrive.',
'Clean the edge of the curved balcony. Keep the missing wing open to the sea and leave room to walk two abreast under the arcade.',
'A honed stone top on a single dark green foot. A fine bronze collar is the only bright thing below the table.'),
('church','church','church-1939.jpg','18:36','Agios Nikolaos','A little wind',
'A fan opens near the church door. Before we find its owner, a breath of real wind turns the leaves of the nearest tree silver.',
'Conserve the bell openings and the repairs that belong to the Greek church. Keep the threshold in the shade.',
'Linen pleated over fine timber sticks, two blue bands and a single rivet. Let the fan pass from hand to hand.'),
('cinema','cinema','cinema-door.jpg','20:42','Cinema Teatro Roma','Half light',
'A latecomer takes the stairs two at a time. The foyer light drops by half. Somewhere on the other side of the wall the whole house laughs.',
'Keep the restored sweep of the entrance and the fall of light down the stair. Repair the timber rail where hands turn the corner.',
'Three shallow shades in vermilion enamel. The opal globe hangs low enough for its light to find the walnut.'),
('market','market','market-1936.jpg','21:10','The Mercato','Room for one more',
'Someone lifts a chair above the crowd. One table moves a hand’s breadth, then the next. From the tower we see a small wave pass round the ring. A late friend sits down.',
'Secure the brick arch first. Repair the ring and open the sightlines between columns. The morning market must be able to set up again at dawn.',
'Small opal lamps on fluted green feet. Keep the light below eye level. Every glaze takes it differently. Leave two bays dark.'),
('street','querini','querini.jpg','21:30','Via Querini','The best seat',
'A shopkeeper takes the folding chair outside. A moped leans through the bend. The chair is already facing the right way to see who has come home.',
'Repair the curved canopy and the shopfronts a bay at a time. Keep the upstairs windows opening over the street.',
'Nickel-plated tubing and striped sailcloth. A saddler can replace the seat. The hinge clicks once as the shopkeeper tests it.'),
('hotel','hotel','albergo-roma.jpg','21:45','The former Albergo Roma','The last plate',
'One supper leaves the kitchen after the last order. Follow it out of the light, all the way to the person working the last ferry. The ramp lands. A spoon touches enamel.',
'Keep the restored façade and the curve of the balcony. Try a public kitchen at street level with a small serving window in an existing opening.',
'Two brass catches release the lid. Hot food below, lemon and bread above. The empty carrier comes back up the same street at breakfast.')
]

# The light at each address belongs only to the imagined summer.
lighting = {
 'flats': 'Let the blind cut the low sun across the landing. At night a shaded stair light catches the inside wall. Leave the bedroom windows dark.',
 'villa': 'Bounce the morning sky off the pale window reveal. After sunset, pull a low opal light over the bowl. Check the glass for a second, reflected bulb.',
 'hospital': 'Keep the bench under the canopy. Light the wall behind it gently so two faces can be seen. Keep the luminous source out of view from the beds.',
 'school': 'Late in the day, send light down from inside the arcade. Keep the beat in the moving shadows of the dancers. Leave the trees beyond in darkness.',
 'square': 'At dusk, give the tables little pools of light. A soft wash behind the columns picks up the curve of the arcade. From the ferry we see people in the gaps.',
 'church': 'Keep the last sliver of sun on the bell opening. After it goes, a shielded light under the porch finds the step. Leave the repaired wall in shadow.',
 'cinema': 'The foyer warms as it dims. Light on the risers and the turn of the rail stays steady. Check for glare from the top seat and the doorway.',
 'market': 'Lay a broad ivory light across the clock. The return wall is warmer and a stop darker. Below it the candles catch a cheek, a wet glass and the edge of a plate.',
 'street': 'One shop lights a blue dress from the side. The next has just shut. Hide a small downlight in the canopy where the chair opens. Keep it off the glass.',
 'hotel': 'Let the serving hatch cast a rectangle across the paving. The brass catches flash as the carrier turns. Shield the quay lights on the water side.',
}
assert set(lighting) == {row[0] for row in studies}
parts=[]
for i,(key,building,photo,hour,where,title,action,repair,object_note) in enumerate(studies,1):
    assert building in sites
    alt=ElementTree.parse(here/(key+'.svg')).getroot()[0].text
    if photo:
        ref=sources[photo]
        path='../../../../archive/'+photo
        source=ref['source']
        caption=ref['caption']
        label='In the archive'
    else:
        path='../../../drawings/infermeria.png'
        source='Section through the model, sheet II. This is a study of the earlier building.'
        caption='Winter light across the hospital stair.'
        label='Model drawing'
    assert (here/path).exists(),path
    parts.append(f"""<article id="{key}" aria-labelledby="{key}-title" data-name="{escape(where)}">
<div class="print"><a href="{key}.svg" target="_blank" rel="noopener"><img src="{key}.svg" width="660" height="520" alt="{escape(alt)}"></a>
<div class="caption"><span>Design proposal &nbsp; / &nbsp; {i:02} of 10</span><a href="{key}.svg" target="_blank" rel="noopener">Open drawing ↗</a></div></div>
<div class="words">
<div class="moment"><time>{hour}</time> <span>{escape(where)}</span></div>
<h2 id="{key}-title">{escape(title)}</h2>
<p class="action">{escape(action)}</p>
<div class="detail"><h3>The place</h3><p>{escape(repair)}</p></div>
<div class="detail"><h3>New work</h3><p>{escape(object_note)}</p></div>
<div class="detail"><h3>Light</h3><p>{escape(lighting[key])}</p></div>
<a class="reference" href="{path}" target="_blank" rel="noopener">
<img src="{path}" alt="{escape(caption)}">
<div><h3>{label} ↗</h3><p>{escape(source)}</p></div></a>
</div>
</article>""")
assert len({s[1] for s in studies})==len(parts)==10
(here/'index.html').write_text("""<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>One summer day · Lakki 2040</title>
<link rel="stylesheet" href="day.css"><script defer src="day.js"></script>
</head><body>
<header><a href="../../../screening.html">← Screening room</a><span>Portolago &nbsp; / &nbsp; Act V</span></header>
<main>
<div class="heading"><div><span class="label">A possible summer</span><h1>Lakki, August 2040</h1></div>
<nav hidden aria-label="Change the hour">
<button id="prev" aria-label="Earlier">←</button>
<select id="times" aria-label="Choose a time and place"></select>
<button id="next" aria-label="Later">→</button>
</nav></div>
<section aria-label="A day in ten places" aria-live="polite">
"""+'\n'.join(parts)+"""
</section>
<div id="hours" hidden></div>
</main>
<footer><span>Ten proposals for the film &nbsp; · &nbsp; The drawings are new designs.</span>
<a href="../main/index.html#71">Play the last act →</a></footer>
</body></html>
""",encoding="utf-8")
