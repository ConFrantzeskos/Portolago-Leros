// From antigravity.csv, codex.csv, cold.csv via readings.py
const readings = [
  {
    "picture": "hotel-salone",
    "drawn": "2026-12-26T20:06:10+00:00",
    "verdict": "back",
    "beside": "Claridge’s Mayfair Suite, fireplace and overmantel, https://www.homesandgardens.com/news/claridge-s-new-mayfair-suites-designed-by-bryan-o-sullivan and Thonet S33 seat attachment, https://patinaberlin.de/products/thonet-s33",
    "what": "The pendant and window break into ripples in the mirror (.75,.32). Check the surface normals and compare before and after denoising. The red seat has daylight between the pad and the chrome frame (.48,.76). Give it a sling or a seat pan bearing on both rails.",
    "maker": "renderer",
    "title": "The hotel lounge",
    "src": "hotel-salone.jpg",
    "slug": "hotel-salone",
    "reading": "back"
  },
  {
    "picture": "school-copybook",
    "drawn": "2026-12-27T01:21+00:00",
    "verdict": "back",
    "beside": "Giornale di Brescia, copybooks, pen and inkwell on a school desk, https://api.gdb.atexcloud.io/image-service/view/acePublic/alias/contentid/1a8c48f30rajhe97cxc/0/carta-penna-e-calamaio-in-mostra-anche-lattrezzatura-scolastica.webp?f=16%3A9&w=800",
    "what": "Desk grain fills both white inkwell rims (.26,.47) and (.58,.54). Cut through the plank to expose the ink. The red pen sinks into the page edge (.61,.73) and its tail hangs above its shadow (.70,.79). Rest the barrel on the edge and lower the tail to the desk.",
    "maker": "builder",
    "title": "The inkwell",
    "src": "school-copybook.jpg",
    "slug": "school-copybook",
    "reading": "back",
    "other": [
      {
        "reader": "antigravity",
        "verdict": "pass",
        "what": "Italian two-seat elementary school desks (banchi biposto) with hinged black-painted tops, aste penmanship drills on ruled copybooks and blackboard, black copybooks with white labels, wooden dip pens, teacher's cattedra on dais, terrazzo floor, sage dado and zero party portraits all fit Portolago's 1936 primary school (rooms.md). Small notes: porcelain inkwell rings (0.26, 0.47 and 0.58, 0.54) show solid wood inside instead of dark ink holes, and the teacher's green desk lamp (0.57-0.64, 0.05-0.20) has no cord and is unusual for a sunlit elementary cattedra.",
        "drawn": "2026-12-27T01:21+00:00",
        "later": false
      },
      {
        "reader": "cold",
        "verdict": "back",
        "what": "Blackboard is navy and rippled like water or silk (0.59-1.0,0-0.23); inkwells are white rings lying on the desk, the desk's own top shows through the hole, no well, no ink: (0.578,0.541), (0.258,0.474), (0.535,0.355), (0.75,0.378); terrazzo shows long joints only, no cross joints (0.88-1.0,0.62-1.0). Notes: free ends of the pens hover (0.695,0.79), (0.24,0.65); desk tops read as rusted sheet steel, the wear in blotches and not at the edges (0.45,0.76), (0.07,0.54); both copybook pages carry the same strokes; chalk in the tray looks like bow ties (0.88,0.243); desk lamp has no flex (0.62,0.12)",
        "drawn": "2026-12-27T01:21+00:00",
        "later": false
      }
    ]
  },
  {
    "picture": "villas-coffee",
    "drawn": "2026-12-27T00:41+00:00",
    "verdict": "back",
    "beside": "The Blender, cuccumella, two cups and pastries, https://theblendermagazine.com/wp-content/uploads/2023/08/DSC4873-2048x1365.jpg",
    "what": "The pot sits on its trivet and both handles meet it, but the spout ends in a flat metal plug (.57,.28). Open the bore and turn a thin lip. The same pastry folds recur at (.09,.80) and (.16,.71). Use a different pastry or keep one.",
    "maker": "builder",
    "title": "Breakfast at the villa",
    "src": "villas-coffee.jpg",
    "slug": "villas-coffee",
    "reading": "back",
    "other": [
      {
        "reader": "antigravity",
        "verdict": "back",
        "what": "Naval officer's cap (0.54-0.75, 0.08-0.27) has a plain black chinstrap instead of an officer's gold-braided soggolo and a flat Republican-style turret above the anchor instead of the Royal Crown of Savoy (corona reale); setting a cap on a white laid breakfast tablecloth also breaks Italian naval and domestic etiquette. Neapolitan cuccumella (0.39-0.58, 0.09-0.54) still has its inverted boiler perched on top after a full cup of coffee (0.36, 0.54) has been poured, and its bare aluminium handles lack wood/bakelite grips. Rimless lidless jar (0.13-0.22, 0.41-0.61) reads as a modern glass tumbler. Move cap onto a side chair or sideboard with gold soggolo and Savoy crown, lift the upper boiler off the cuccumella with lid fitted (or empty the cup while dripping), and give the honey/jam jar a lid and spoon.",
        "drawn": "2026-12-27T00:41+00:00",
        "later": false
      },
      {
        "reader": "cold",
        "verdict": "back",
        "what": "Light. Cup handles are polygons (0.335,0.61) and (0.79,0.475), and the hole in the handle's shadow is one too (0.835,0.67); glass jar is hard to name: murky, a grey streaked patch inside the left wall (0.175,0.52), throws no amber light, and its shadow lies over the plate as a grey strip with two ruled bright lines (0.11-0.20,0.62-0.80); napkin thick and rounded like fondant, no hem, stripe breaks at the fold (0.815,0.79). Notes: spout and strap handles of the pot only butt against it (0.545,0.395); black hairline on the sugar bowl's lid (0.285,0.36). Cap, oranges, croissants and the light are good",
        "drawn": "2026-12-27T00:41+00:00",
        "later": false
      }
    ]
  },
  {
    "picture": "townhall-letters",
    "drawn": "2026-12-26T20:06:10+00:00",
    "verdict": "back",
    "beside": "Hornbach, envelope beneath a raised brass flap, https://media.hornbach.nl/hb/packshot/as.48335119.jpg?dvid=8",
    "what": "The envelope pierces the face of the STAMPE flap (.88,.45). Rotate the flap on its hinge until the lip rests on the paper. Low sun fails 5/11. Hold detail in the white opening (.08,.27) and cool the amber shade (.65,.40).",
    "maker": "renderer",
    "title": "A letter for the post",
    "src": "townhall-letters.jpg",
    "slug": "townhall-letters",
    "reading": "back"
  },
  {
    "picture": "querini-hero",
    "drawn": "2026-12-27T01:46+00:00",
    "verdict": "back",
    "beside": "La Pavoni Ideale, machine photographed with gauge and two groups, H_LaPavoni_Ideale_03.jpg, https://italy-bt.ru/blog/obzory-tovarov/istoriya-espresso-kofemashin-do-segodnyashnego-dnya/",
    "what": "The filter handles can turn and both spouts clear the grate. At (.418,.80) the spoons go through one another. Three centre lines meet on the glass axis about 94 mm above the counter. Place the bowls separately, lean the stems out against the rim and restore the kerb across the blank street (.10,.56).",
    "maker": "builder",
    "title": "Coffee on Via Querini",
    "src": "querini-hero.jpg",
    "slug": "querini-hero",
    "reading": "back",
    "other": [
      {
        "reader": "antigravity",
        "verdict": "pass",
        "what": "Pre-war Italian vertical chrome column espresso machine, inverted cups and water glasses, marble bar, green painted dado with brown stripe, and MODISTA milliner's shopfront with hat stands seen across Via Querini Stampalia under the continuous canopy are all historically right and accurately spelled. Small notes: espresso boiler (0.50-0.70, 0.01-0.70) lacks a water-level sight glass and supply pipe; sugar bowl (0.31-0.37, 0.73-0.85) repeats the model in villas-coffee; street outside (0.01-0.20, 0.37-0.70) shows no kerb line.",
        "drawn": "2026-12-27T01:46+00:00",
        "later": false
      },
      {
        "reader": "cold",
        "verdict": "back",
        "what": "Teaspoons in the glass are pinched in one waist, stems pass through each other and touch neither rim nor wall (0.418,0.80); street through the door is a blank white sheet with no kerb or footpath (0.02-0.20,0.41-0.70), both period photographs show them; upturned tumblers look like green jelly in a second shell, no contact shadow, one merges with the sugar bowl's foot (0.12-0.37,0.83-1.0). Notes: cup handle angular (0.50,0.86); marble blurred with upright streaks on its edge (0.6-0.75,0.65-0.9); pilaster pitted and dirty in a new bar (0.25-0.35,0-0.75); half a pot with a ragged rim at the left edge (0.01,0.87); bare plank from the right (0.88-1.0,0.69-1.0). Machine and MODISTA lettering are good",
        "drawn": "2026-12-27T01:46+00:00",
        "later": false
      }
    ]
  },
  {
    "picture": "hospital-hero",
    "drawn": "2026-12-27T00:14+00:00",
    "verdict": "back",
    "beside": "Mattonelle di graniglia anni 30/40, photograph of terrazzo border tiles, https://www.ebay.it/itm/276503990062",
    "what": "The caster and bench meet the floor. A continuous white slit beside the closed left door (.305,.12) carries through to the threshold. Fit a stop behind the gap. The model includes a pull on the opposite face. Check what the person leaving can use on this side.",
    "maker": "builder",
    "title": "The hospital floor",
    "src": "hospital-hero.jpg",
    "slug": "hospital-hero",
    "reading": "back",
    "other": [
      {
        "reader": "antigravity",
        "verdict": "back",
        "what": "Main double entrance doors (0.31-0.46, 0.00-0.18) have no handles, push plates or locks on either leaf. Trolley at left (0.00-0.10, 0.00-0.42) blocks the left waiting bench and carries three stacked beige slabs that do not read as a 1936 dressing cart or stretcher. Central Liberty-scroll tile square (0.38-0.58, 0.33-0.41) is unsourced and clashes with the 1936 Greek-key terrazzo border. Add door hardware, move or replace the left trolley with a 1930s enamel instrument trolley clear of the bench, and remove the unsourced central scroll tile.",
        "drawn": "2026-12-27T00:14+00:00",
        "later": false
      },
      {
        "reader": "cold",
        "verdict": "back",
        "what": "Daylight shows from floor to top between door and frame at (0.305,0-0.18), fainter at (0.460,0-0.18), and the leaves have no handle, lock or hinge; cross joints of the floor fade out from about y 0.45 to the key border at 0.75 while the long joints stay strong, so tiles read as long planks; cream pile, hanging sheet and trolley at top left (0-0.09,0-0.40) cannot be named, sheet hangs like a board; floor emblem (0.385-0.59,0.33-0.41) is flat bars with blob ends, no chips in it unlike the border, unreadable. Notes: both palms are the same plant (0.17,0.1) and (0.585,0.1); left bench's back slats turn flat lilac (0.075,0.11-0.15); garden outside is white sky and rows of like stones; desk on thin ferruled leg looks postwar (0.66,0.16)",
        "drawn": "2026-12-27T00:14+00:00",
        "later": false
      }
    ]
  },
  {
    "picture": "church-hero",
    "drawn": "2026-12-27T01:34+00:00",
    "verdict": "back",
    "beside": "Henninger’s, St Peter Church, Mansfield, rear altar, https://www.henningers.com/st-peter-church---mansfield-ohio.html",
    "what": "The brass feet and keyway hold. At (.60,.12) the window bars disappear straight into a bare edge on the left. Give the return enough depth for the frame to read. At (.94,.84) the hanging end of the cloth separates into a rounded lip. Carry the hem continuously over the turn.",
    "maker": "builder",
    "title": "At the altar",
    "src": "church-hero.jpg",
    "slug": "church-hero",
    "reading": "back",
    "other": [
      {
        "reader": "antigravity",
        "verdict": "back",
        "what": "Inner-right candlestick (0.55-0.58, 0.00-0.60) is jammed behind and touching the overhanging stone tabernacle cornice so its candle sits flush against marble. Under pre-1962 Roman rubrics (Rituale Romanum Tit. IV, Cap. I) a closed tabernacle in use required a cloth veil (conopeum); the crucifix stem on top (0.41, 0.00-0.23) is cut off above the frame. Wide steel-paned window behind the right candlesticks (0.59-0.77, 0.00-0.36) contradicts the tall narrow vertical apse windows in church-inside.jpg. Space all six candlesticks clear of the tabernacle, veil the tabernacle (or show it empty/unconsecrated), frame the full crucifix, and match the narrow apse windows.",
        "drawn": "2026-12-27T01:34+00:00",
        "later": false
      },
      {
        "reader": "cold",
        "verdict": "back",
        "what": "Window (0.595-0.775,0-0.36) has no reveal or sill and its frame shows only on the right and at the foot, on the left bars and glass run straight into the wall; tabernacle front hangs proud of the shelf and below its top edge with no shadow under it (0.36,0.75) to (0.55,0.70); altar cloth reads as a painted board: one straight groove, no weave, hem or crease (0.6-0.945,0.83-0.95), and the drop at the right end is a separate rounded lump (0.945,0.83); stone smeared with brown clouds and upright streaks (0.55-0.87,0.66-0.78). Notes: chalice outline a little angular; wall pitted like old cement",
        "drawn": "2026-12-27T01:34+00:00",
        "later": false
      }
    ]
  },
  {
    "picture": "school-sea",
    "drawn": "2026-12-27T02:17+00:00",
    "verdict": "back",
    "beside": "Theastock, Lakki school arches and round wing, https://www.islands.com/img/gallery/this-underrated-greek-island-offers-italian-influences-hidden-beaches-and-serene-aegean-sea-charm/tranquil-beaches-and-fascinating-architectural-history-in-leros-1743119975.jpg and Portolago street and hillside, film/site/archive/church-1939-900.jpg",
    "what": "The flag bracket and arcade rails hold. Road joints split into thin wedges at (.25,.88) and (.67,.91). Carry each joint through to the next bay once. Break up the repeated oval clumps on the slope (.87,.39) with irregular edges and exposed stone.",
    "maker": "builder",
    "title": "The school by the sea",
    "src": "school-sea.jpg",
    "slug": "school-sea",
    "reading": "back",
    "other": [
      {
        "reader": "antigravity",
        "verdict": "back",
        "what": "Foreground road paving (0.00-0.70, 0.78-1.00) has prominent diagonal triangular wedges violating streets.md L7 ('never in odd wedges'). Hillside right of the school (0.70-1.00, 0.27-0.65) shows smooth green slopes dotted with uniform round cushion-bushes instead of dry-stone terraced limestone hills (land.md, answers.md 01:54 UTC). Street and forecourt show zero trace of human life (streets.md L39). Replace the diagonal road joints with bay-aligned slabs, render dry-stone terraces on the background hill, and add one quiet human trace; the school elevation, crowned State flag, five arches, three-bar rails, stone plinth and nursery porthole grilles accurately match school-front.jpg and buildings.md L25.",
        "drawn": "2026-12-27T02:17+00:00",
        "later": false
      },
      {
        "reader": "cold",
        "verdict": "back",
        "what": "Joints of the street make wedges and little triangles, broken corners and doubled lines: (0.21-0.30,0.865-0.885), (0.255-0.30,0.915-1.0), (0.65-0.69,0.89-0.92), (0.675,0.92); hillside is a smooth skin set with even cushion-shaped blobs, bare grey along the crest (0.72-1.0,0.30-0.68), the period photograph shows terrace walls and close scrub; two long pole shadows with no pole, one stops exactly at a joint (0.45-0.69,0.85-1.0), (0.69-0.95,0.74-1.0); beads round the arches are as pale as the wall (0.26-0.56,0.27-0.36), dark in the period photograph and in the house sheet. Notes: cross seen edge-on reads as a stray hook (0.125,0.26-0.32) and the round window edge-on as a dent in the drum (0.124,0.35-0.40); base has pillow-shaped blocks under the arches, flat ones under the wing (0.26-0.93,0.665-0.69)",
        "drawn": "2026-12-27T02:17+00:00",
        "later": false
      }
    ]
  },
  {
    "picture": "barracks-hero",
    "drawn": "2026-12-27T01:02+00:00",
    "verdict": "back",
    "beside": "Seattle Municipal Archives, Firland Tuberculosis Hospital beds, 1927 https://upload.wikimedia.org/wikipedia/commons/3/30/Firland_Tuberculosis_Hospital_beds%2C_1927_%284072400611%29.gif",
    "what": "The same pinched pillow corner repeats at (.21,.55), (.32,.50) and (.40,.47). Grey blankets at (.07,.86) and (.33,.66) fold like rigid boards. Give each pillow its own compression and let the folds sag. The chart hangs from its clip but has three empty lines at (.22,.72). Add headings.",
    "maker": "builder",
    "title": "The ward",
    "src": "barracks-hero.jpg",
    "slug": "barracks-hero",
    "reading": "back",
    "other": [
      {
        "reader": "antigravity",
        "verdict": "back",
        "what": "Identified as the top-floor 10-bed naval sick bay of Caserma Marinai (page.new.md), so white hospital beds and bedside cabinets fit the room's function, but three faults show full-screen: (1) every tightly made unoccupied bed carries an active red-curve fever chart whose header is blank horizontal placeholder bars instead of Italian Regia Marina clinical headings (0.19-0.25, 0.66-0.92 and 0.41-0.44, 0.54-0.69); (2) bedside lockers are jammed flush between adjacent bed frames (0.05-0.42, 0.42-0.65) leaving no nursing space (rooms.md L9); (3) right-wall windows (0.85-0.98, 0.00-0.43) appear as bare slits with no casement frames, glazing bars or sills (buildings.md L12). Space the beds with clear aisles, use blank or properly headed Italian Regia Marina clinical charts on occupied-looking beds only, and add framed windows with sills.",
        "drawn": "2026-12-27T01:02+00:00",
        "later": false
      },
      {
        "reader": "cold",
        "verdict": "back",
        "what": "Sheet ends hang under the foot rails as stiff scalloped fins that look torn and pass into the bed legs (0.46,0.80), (0.295,0.92), (0.37,0.84), (0.54,0.66), (0.75,0.49), (0.82,0.49); bends of the bed tubes are flat facets (0.12,0.70), (0.29,0.63), (0.38,0.52), (0.03,0.39), (0.13,0.38); curtains are straight slats of plaster with feet at different heights, windows are blown strips without frame, bars or sill (0.865,0-0.38), (0.93-0.97,0-0.43); dado and skirting stop dead at the corner, the window wall is bare to the floor (0.91-1.0,0.26-0.57) and again at (0.86-0.88); grain of the skirting runs upright, across the board (0.61-0.73,0.57). Notes: bed legs end on the floor without foot or contact shadow; blankets like slabs of felt; mugs show no handle; white smear on the first clipboard (0.245,0.885)",
        "drawn": "2026-12-27T01:02+00:00",
        "later": false
      }
    ]
  },
  {
    "picture": "balilla-hero",
    "drawn": "2026-12-27T00:37+00:00",
    "verdict": "back",
    "beside": "London Fine, Spencer Heath and George pommel horse, c. 1930, 18.8018, photo 1 https://www.londonfine.co.uk/cdn/shop/products/18.8018-1_1024x1024.jpg?v=1643644080",
    "what": "The grips, pins, braces and two visible feet hold. At (.68,.40) the raised leather seam crosses the end panel and stops loose at (.71,.44). The edging below the studs also breaks off at (.69,.54). Join the welts at the panel and carry the binding round the end.",
    "maker": "builder",
    "title": "The vaulting horse",
    "src": "balilla-hero.jpg",
    "slug": "balilla-hero",
    "reading": "back",
    "other": [
      {
        "reader": "antigravity",
        "verdict": "pass",
        "what": "Leather pommel horse with brass tacks and telescoping wooden legs, 9-bay Swedish wall bars (spalliera svedese), tufted canvas landing mat, wood floor and plain lime walls with no party slogans all fit a 1933-38 Casa del Balilla gym (rooms.md). Small notes: landing mat (0.55-1.00, 0.72-0.99) sits skewed behind the right legs rather than square on the dismount side, and the springboard corner (0.17-0.26, 0.96-1.00) would normally be set aside while pommels are fitted.",
        "drawn": "2026-12-27T00:37+00:00",
        "later": false
      },
      {
        "reader": "cold",
        "verdict": "back",
        "what": "Seams of the horse stop in the middle of the leather on the end (0.712,0.44), (0.733,0.425), (0.693,0.545); row of studs breaks, wanders and changes its spacing round the corner (0.685-0.74,0.54-0.56); plates of the pommels stand over the front edge of the leather with a free end and a gap (0.465,0.375), (0.545,0.38); mat handles are thick stiff angular rods, not rope or web (0.61,0.82), (0.84,0.92); grain runs across the uprights of the wall bars (0.07-0.79,0.1-0.65). Notes: leather like glazed pot with a blue-white spot (0.687,0.43); two cut-off things nobody can name (0.21,0.985) and (0.003,0.3-0.55); weak contact shadow under the feet",
        "drawn": "2026-12-27T00:37+00:00",
        "later": false
      }
    ]
  },
  {
    "picture": "gonia-mansion-front",
    "drawn": "2026-12-26T22:49+00:00",
    "verdict": "back",
    "beside": "Αθέατη Λέρος, Casa Rossa, seaward photograph, bottom https://i.snap.as/VJaco2nx.jpg and AIAL, Lero – Un saluto da Portolago https://www.aial.gr/wp-content/uploads/2022/11/9_base.navale.gonia_.1912.jpg",
    "what": "The shutters turn clear of the windows and the balustrade sits on the arcade. A dark line from (.65,.83) ends in a black wedge at (.71,.84), then reappears across the bare yard to (1.00,.91). Check the ground join and close the apparent split.",
    "maker": "builder",
    "title": "Casa Rossa",
    "src": "gonia-mansion-front.jpg",
    "slug": "gonia-mansion-front",
    "reading": "back",
    "other": [
      {
        "reader": "antigravity",
        "verdict": "back",
        "what": "Casa Rossa (Naval Base HQ) stands alone in an empty weedy dirt field (0.00-1.00, 0.78-1.00) with none of the paved quay, palms, lined avenue trees, base walls or neighbouring base buildings shown in base-view.jpg, and zero human trace (streets.md L39). No crowned Regia Marina HQ flagstaff is visible (rooms.md L32), while an unexplained curved pole/wire shadow cuts across bottom-right dirt (0.65-1.00, 0.83-0.92; streets.md L39). Flanking hillsides (0.00-0.10, 0.30-0.60 and 0.89-1.00, 0.53-0.65) show smooth green grass with round bush-blobs instead of dry-stone terraces (land.md). Set the rebuilt Casa Rossa inside its paved, planted Gonia base yard with its HQ flagstaff and terraced hills.",
        "drawn": "2026-12-26T22:49+00:00",
        "later": false
      },
      {
        "reader": "cold",
        "verdict": "back",
        "what": "Thin dark curved line over the empty ground, a shadow with nothing to cast it, broken in two: (0.65-0.715,0.83-0.845) and (0.76-1.0,0.845-0.915), reads as a hose or a scratch; black-grey lump stuck to the left stone ball, cannot be named (0.068,0.705); ground is a smear without stones or a path to the steps, streaks drawn sideways (0.45-1.0,0.80-1.0), hill at left a smooth flat green slab (0-0.10,0.55-0.75). Notes: glasses on the balcony rail are a black blot (0.553,0.483); rain heads have no pipe or gutter coming in (0.113,0.43), (0.883,0.43); inner windows of the wings lose a shutter behind the middle block, left more than right (0.255,0.49), (0.74,0.49). No photograph of this house in the folder that may be named, so its design was not checked",
        "drawn": "2026-12-26T22:49+00:00",
        "later": false
      }
    ]
  },
  {
    "picture": "villas-a-front",
    "drawn": "2026-12-27T02:02+00:00",
    "verdict": "pass",
    "beside": "Travel.gr, Lakki housing and precast street fence, https://www.travel.gr/wp-content/uploads/2021/11/lakki_lerou-11.jpg",
    "what": "At the supplied 1000×562 the round window sits in its reveal (.22,.42). Both gate leaves have pins and clear the threshold (.72,.70). Trim the faint fork in the road joint (.88,.96). Check again at 1600 wide for the page.",
    "maker": "builder",
    "title": "The villa gate",
    "src": "villas-a-front.jpg",
    "slug": "villas-a-front",
    "reading": "pass",
    "other": [
      {
        "reader": "antigravity",
        "verdict": "pass",
        "what": "Faithfully matches Petracco's 1935 drawing and buildings.md L29: curved dining bay, circular porthole, porch lunette, corner ribbon window, 4.00 m raised floor, slatted concrete fence with iron double gate, potted red geraniums, net curtains, broom in porch shadow, pale road and limewashed kerb. Small notes: add a small enamelled street-number plate on the gate pier (streets.md L20) and tidy the faint V-fork in the right road joint (0.85, 0.92).",
        "drawn": "2026-12-27T02:02+00:00",
        "later": false
      },
      {
        "reader": "cold",
        "verdict": "pass",
        "what": "Notes: small wedge in the road joints (0.86-0.93,0.90-1.0), the other joints run true; end of the hedge behind the gate is a black-green lump lying half across the path (0.73-0.77,0.665-0.72); white pointed shape behind the glass door like a ghost (0.645,0.50-0.56); thin leaning stick (0.32,0.53); low white box on the roof too low for a chimney (0.373,0.407); porch roof cuts a round window in half (0.357,0.447), check against the sheet. Fence, posts and kerb agree with the real street",
        "drawn": "2026-12-27T02:02+00:00",
        "later": false
      }
    ]
  },
  {
    "picture": "customs-arms",
    "drawn": "2026-12-27T01:14+00:00",
    "verdict": "back",
    "beside": "Jeannine Cook, Évora Museum, tiled arms (P1020053.jpg), https://www.jeanninecook.com/blog-jeannine-cook-silverpoint-artist/azulejos-those-amazing-portuguese-tiles",
    "what": "The frame casts onto the brick faces and into the joints (.46,.53). Glaze catches the light along the seams through the ribbon (.56,.59). The mortar looks unusually even (.82,.39). Vary its depth a little.",
    "maker": "builder",
    "title": "The customs tiles",
    "src": "customs-arms.jpg",
    "slug": "customs-arms",
    "reading": "pass",
    "other": [
      {
        "reader": "antigravity",
        "verdict": "back",
        "what": "Lettering fails rooms.md L28 at full size: the House of Savoy motto on all three folds of the blue ribbon (0.51, 0.51; 0.59, 0.61; 0.66, 0.57) reads garbled AGRM/AERT instead of FERT, and the main inscription below (0.52-0.67, 0.59-0.70) reads garbled RAGIA DOCANA / RAGIA DOGAΛA (E shaped like A, G like C, N mashed into A) instead of clear REGIA DOGANA. Redraw the 12-tile ceramic artwork with crisp, legible FERT on all three ribbon folds and REGIA DOGANA below; the brick surround, stone frame and tile grid are otherwise solid.",
        "drawn": "2026-12-27T01:14+00:00",
        "later": false
      },
      {
        "reader": "cold",
        "verdict": "pass",
        "what": "Notes: brick bond slips right of the plaque, upright joints of two courses running stand almost in line at (0.79,0.305)-(0.79,0.33) and (0.813,0.77)-(0.90,0.794), left side is regular; the same comma-shaped scratches lie evenly on plaster, trim and even the curtain (0.06-0.13,0.1-0.75); every brick has the same bevel and even dark edge; motto reads ACRM and REGIA DOGANA is crowded, but the maker's file says it was drawn after a photograph of the panel, so compare once more and leave",
        "drawn": "2026-12-27T01:14+00:00",
        "later": false
      }
    ]
  },
  {
    "picture": "townhall-piazza",
    "drawn": "2026-12-27T00:52+00:00",
    "verdict": "back",
    "beside": "Portolago’s main square, late 1930s, Eleni Raspollini, Turin, 2020, p. 27, film/site/archive/square.jpg",
    "what": "The staff sits on its brackets (.61,.16). The curved coping runs smoothly above the arcade (.60,.47) and the palm shadow crosses the kerb and step (.51,.76). A short joint cuts off a tiny triangle in the paving (.39,.83). Run the joint to the next bay corner.",
    "maker": "builder",
    "title": "The square",
    "src": "townhall-piazza.jpg",
    "slug": "townhall-piazza",
    "reading": "pass",
    "other": [
      {
        "reader": "antigravity",
        "verdict": "back",
        "what": "Foreground square paving (0.00-1.00, 0.75-1.00) is crossed by conspicuous diagonal odd wedges violating streets.md L7 ('Joints in line with the bays, never in odd wedges'). The Town Hall flag at top centre (0.61, 0.00-0.05) is cut off by the top frame so its uncrowned civic Savoy shield (rooms.md L32, L34) cannot be checked. Re-lay the square paving joints orthogonal to the bays and raise/tilt the frame slightly so the full uncrowned civic flag clears the top edge; the Town Hall elevation, drum, shuttered bays, palm shadow and portico bicycle match square.jpg closely.",
        "drawn": "2026-12-27T00:52+00:00",
        "later": false
      },
      {
        "reader": "cold",
        "verdict": "back",
        "what": "Light, the paving only: two grids of joints cross in the empty foreground and leave a long wedge (0.35-0.60,0.82-0.875) with a stray stub of joint in its point (0.40,0.815), another line runs skew to (1.0,0.90). Notes: flag cut by the top edge so that hardly a third shows (0.62,0-0.045); large rounded shadow on the right wing comes from a building not in the picture (0.68-0.86,0.33-0.55); hole-like white specks in the trees (0.95,0.60). Building agrees with the period photograph, no crown on the flag, light agrees with itself",
        "drawn": "2026-12-27T00:52+00:00",
        "later": false
      }
    ]
  },
  {
    "picture": "townhall-bicycle",
    "drawn": "2026-12-27T00:53+00:00",
    "verdict": "pass",
    "beside": "Raymond de Berquelle, Idle Bicycle and Doorway, Greece, c. 1993, https://www.joseflebovicgallery.com/pages/books/CL178-55/raymond-de-berquelle-b-1933-aust/idle-bicycle-and-doorway-greece",
    "what": "The turned tyre bears on the red border (.64,.88), the grip meets its wall shadow (.75,.57) and the box flap has room to swing (.93,.45). Rear contact falls below frame. A small shift sideways would separate the two lamps that seem to hang from each other (.32,.23).",
    "maker": "renderer",
    "title": "The bicycle",
    "src": "townhall-bicycle.jpg",
    "slug": "townhall-bicycle",
    "reading": "pass",
    "other": [
      {
        "reader": "antigravity",
        "verdict": "pass",
        "what": "Ground-floor Post Office wall box under the Town Hall arcade has accurate 1930s Italian lettering LETTERE / S[TAMPE] (0.88-1.00, 0.30-0.71); step-through black bicycle (0.63-0.83, 0.50-1.00) has pre-war rod brakes, sprung saddle, rear rack and turned front wheel leaning cleanly on its right grip (streets.md L26); opal globe lamps are off by day (rooms.md L17); seafront railing pier shows through the colonnade. No historical faults.",
        "drawn": "2026-12-27T00:53+00:00",
        "later": false
      },
      {
        "reader": "cold",
        "verdict": "pass",
        "what": "Notes: rear wheel cut by the lower edge so its tyre never meets the floor (0.78,1.0); brake levers end free, no rod or cable (0.655,0.53), (0.725,0.565); chain case breaks into flat grey and black panes and reads almost as glass (0.73-0.80,0.79-0.87); front tyre has hardly any dark at the floor (0.648,0.885); sill of the door is a hard white line in the shade (0.49-0.515,0.665-0.69); wall pitted, one ring of scratches (0.855-0.89,0.08-0.20), old for a new building. Floor, globes, letterbox and light are good",
        "drawn": "2026-12-27T00:53+00:00",
        "later": false
      }
    ]
  },
  {
    "picture": "townhall-bicycle",
    "drawn": "2026-12-26T20:06:10+00:00",
    "verdict": "pass",
    "beside": "Raymond de Berquelle, Idle Bicycle and Doorway, Greece, c. 1993, https://www.joseflebovicgallery.com/pages/books/CL178-55/raymond-de-berquelle-b-1933-aust/idle-bicycle-and-doorway-greece",
    "what": "The turned tyre touches the tile at the red border (.64,.88), the grip meets its wall shadow (.75,.57) and the pedal clears the floor (.67,.87). Rear contact is out of frame. Low sun misses 2/11. Lift and cool the shade slightly. Tuck the small paper edge (.99,.46) under the flap when fixing the close view.",
    "maker": "renderer",
    "title": "The bicycle · page",
    "src": "../pictures/page/townhall-bicycle-1600.jpg",
    "slug": "townhall-bicycle-page",
    "reading": "pass",
    "pending": [
      "antigravity"
    ]
  },
  {
    "picture": "townhall-hall",
    "drawn": "2026-12-26T20:06:10+00:00",
    "verdict": "back",
    "beside": "Justin Potts, stair with a curved wood rail, https://twitter.com/PottsJustin/status/1639390867646554113",
    "what": "The rail follows the turn at (.50,.45). Five black vertical slits are plainly visible beside the lower risers (.50,.85) and the rail shows bands across its length at (.51,.67). Fit the risers to the wall and use the new continuous walnut on this hall too.",
    "maker": "renderer",
    "title": "The town hall stair",
    "src": "townhall-hall.jpg",
    "slug": "townhall-hall",
    "reading": "back"
  },
  {
    "picture": "townhall-council",
    "drawn": "2026-12-26T20:06:10+00:00",
    "verdict": "back",
    "beside": "Quadrante 35–36, Casa del Fascio meeting room, Como, https://www.arengario.it/sync/2013/07/terragni-documentario2-116626.jpg and Incanto Casa d’Aste, Gio Ponti 0024, https://api.incanto.auction/api/lotto/immagine/61450.jpg",
    "what": "The skirting (.23,.97) and ceiling cove (.24,.03) stand clear of the window wall. Bring both back to the plaster. At both sizes the white pad looks balanced on the bronze knob (.845,.86). Slide it sideways to show green cloth between them. Give the glass discs (.71,.15) support rods. The spare chair sits squarely on the tiles and the doors clear their handles. Room light 0/11 outside at both sizes.",
    "maker": "renderer",
    "title": "The council chamber",
    "src": "townhall-council.jpg",
    "slug": "townhall-council",
    "reading": "back"
  },
  {
    "picture": "cinema-hall",
    "drawn": "2026-12-26T20:06:10+00:00",
    "verdict": "back",
    "beside": "Visit Manchester, Stockport Plaza, stalls and stage, https://www.visitmanchester.com/event/stockport-operatic-society-anything-goes/101486101/",
    "what": "The feet land at the aisle (.34,.94) and the steps carry the footlight reflections. The balcony fills the top 42 percent of the view and takes off the screen head (.53,.42). Check the sightline from a seated eye. Advance the camera along the aisle until all four screen corners show.",
    "maker": "renderer",
    "title": "The back row",
    "src": "cinema-hall.jpg",
    "slug": "cinema-hall",
    "reading": "back"
  },
  {
    "picture": "cinema-balcony",
    "drawn": "2026-12-26T20:06:10+00:00",
    "verdict": "back",
    "beside": "Cast iron and bentwood cinema seats, rear attachments, https://www.chairish.com/product/34131667/cast-iron-and-bentwood-cinema-seats-1930s and Stockport Plaza, Visit Manchester, https://www.visitmanchester.com/event/stockport-operatic-society-anything-goes/101486101/",
    "what": "All four corners of the screen clear the rail. Keep this view. There is daylight between the near plywood backs and the iron uprights (.47,.94). The backs stop 18 mm short on each side in the model. Add the missing brackets and pivots. Two of eleven light measures outside. Ease the amber in the shadows and the saturated red of the curtain (.65,.47).",
    "maker": "renderer",
    "title": "From the balcony",
    "src": "cinema-balcony.jpg",
    "slug": "cinema-balcony",
    "reading": "back"
  },
  {
    "picture": "story-corridor",
    "drawn": "2026-12-26T20:06:10+00:00",
    "verdict": "back",
    "beside": "Αθέατη Λέρος, Caserma Regina corridor, https://i.snap.as/09hievGn.jpg",
    "what": "Room light 1/11 outside. Every pendant glows in daylight (.50,.22) and blue haze nearly erases the far door (.50,.50). Switch off the pendants and keep outdoor haze out of the passage. Retain the deep reveals and the broken reflection on the diagonal tiles (.50,.84).",
    "maker": "renderer",
    "title": "Caserma Regina",
    "src": "story-corridor.jpg",
    "slug": "story-corridor",
    "reading": "back"
  },
  {
    "picture": "school-dusk",
    "drawn": "2026-12-26T20:06:10+00:00",
    "verdict": "back",
    "beside": "Κωστής Αγγελόπουλος, Travel.gr, Lakki primary school in low sun, https://www.travel.gr/wp-content/uploads/2024/09/%CE%9B%CE%B1%CE%BA%CE%BA%CE%AF-4-scaled.jpg",
    "what": "Low sun 4/14 outside. Brighten the middle tones, cool the shade (.20,.50) and restore sky colour (.20,.05) at this hour. Join the earth to the paving without sawteeth at (.08,.74) and (.92,.77). Keep the light along the arches and the shadow in the round window (.76,.52).",
    "maker": "renderer",
    "title": "The school at dusk",
    "src": "school-dusk.jpg",
    "slug": "school-dusk",
    "reading": "back"
  },
  {
    "picture": "hotel-dusk",
    "drawn": "2026-12-26T20:06:10+00:00",
    "verdict": "back",
    "beside": "Albergo Roma and the market clock tower, L’Italia a Rodi (1946), p. 93, film/site/archive/albergo-roma.jpg",
    "what": "The top edge clips the cornice at (.58,.00). Give it sky above. At (.68,.85) the palm comes straight through a road joint. Keep its place and show the paving ending round the roots. Dusk fails 4/14. The sky is 1.41 times white, the palm crown (.70,.35) loses detail and the strongest colours run high. Rebalance sky and shade.",
    "maker": "renderer",
    "title": "The hotel at dusk",
    "src": "hotel-dusk.jpg",
    "slug": "hotel-dusk",
    "reading": "back"
  },
  {
    "picture": "film",
    "drawn": "2026-12-26T20:06:10+00:00",
    "verdict": "back",
    "beside": "Albergo Roma and the market clock tower, L’Italia a Rodi (1946), p. 93, film/site/archive/albergo-roma.jpg",
    "what": "The wet paving breaks up the reflections convincingly. At (.74,.76) the bicycle’s front tyre fades out at contact and no stand is clear. Check the tyre and show the support. Dusk fails 4/14. The sky is 1.48 times white, shadows close up in the palm (.70,.35) and the strongest colours run high. Rebalance sky and shade.",
    "maker": "renderer",
    "title": "After the rain",
    "src": "film.jpg",
    "slug": "film",
    "reading": "back"
  },
  {
    "picture": "story-dusk",
    "drawn": "2026-12-26T20:06:10+00:00",
    "verdict": "back",
    "beside": "The Leros Way, Lakki cinema entrance from the square, https://the-leros-way.com/wp-content/uploads/2023/12/Cinema-in-Lakki-e1702809907486.webp",
    "what": "Dusk 5/14 outside. A four-pixel strip of pink road separates the near front tyre from its reflection (.11,.84). Seat all four tyres on the camber. Raise the dark street and façade against the pale sky (.21,.27) and restore sky colour at dusk. Keep the warm slot (.48,.43) and broken lamp reflection (.86,.76).",
    "maker": "renderer",
    "title": "Outside the cinema",
    "src": "story-dusk.jpg",
    "slug": "story-dusk",
    "reading": "back"
  },
  {
    "picture": "story-front",
    "drawn": "2026-12-26T20:06:10+00:00",
    "verdict": "back",
    "beside": "Albergo Roma, film/site/archive/albergo-roma.jpg and myGreece.tv, Oinousses fishing boats, https://mygreece.tv/wp-content/uploads/2020/12/Greece-OInousses-island-scaled-e1608706861596.jpg",
    "what": "The white hulls cast straight vertical bands through the ripples (.46,.78 and .13,.76). Let the waves break up both edges of each reflection. Dusk fails 5/14. The pale mauve sky (.50,.12) overwhelms the grey hotel (.36,.49). Bring up the light on the quay and restore the dusk gradient.",
    "maker": "renderer",
    "title": "The waterfront",
    "src": "story-front.jpg",
    "slug": "story-front",
    "reading": "back"
  },
  {
    "picture": "story-bay",
    "drawn": "2026-12-26T20:06:10+00:00",
    "verdict": "back",
    "beside": "Meltemi Travel, Leros at twilight, https://www.meltemitravel.it/isole-greche/dodecanneso/leros-grecia.jpg and Almarmenor, Vela latina, Y 133, https://almarmenor.blogspot.com/2011/08/vela-latina.html",
    "what": "The yard goes through the mast (.71,.80). Lash it alongside and tie the angular sail in soft folds. As in story-front, the hull reflection has a straight edge (.83,.57). Break it with the ripples. Blue hour fails 6/14. Deepen the grey sky (.40,.10) and shadows so the warm lamps stand out.",
    "maker": "renderer",
    "title": "The bay",
    "src": "story-bay.jpg",
    "slug": "story-bay",
    "reading": "back"
  },
  {
    "picture": "story-promenade",
    "drawn": "2026-12-26T20:06:10+00:00",
    "verdict": "back",
    "beside": "Leros Military History, Porto Lago (Egeo) – Casa Littoria, film/site/archive/casa-littoria.jpg and Eleni Raspollini, p. 27, film/site/archive/square.jpg",
    "what": "A thin light gap separates the leftmost rear tyre from its shadow at (.814,.550). Seat all four wheels on the road. Low sun fails 9/14. Sky to white is 2.19 against a 1.25 maximum and 18% is nearly black. Restore the gold sky at (.58,.06) and enough reflected light to separate the entrance at (.71,.43) and ironwork at (.20,.74) from the shade.",
    "maker": "renderer",
    "title": "The promenade",
    "src": "story-promenade.jpg",
    "slug": "story-promenade",
    "reading": "back"
  }
]
