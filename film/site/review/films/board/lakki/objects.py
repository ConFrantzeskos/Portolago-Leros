"""Original design studies for a possible summer in Lakki. Coordinates are drawing units."""
from math import pi, cos, sin
from pathlib import Path
import html

here = Path(__file__).resolve().parent
ink, brass, cream, blue, olive = '#162e36','#dda45e','#fff4d7','#285986','#17625b'
def fmt(x):
    return str(round(x, 1))
def xy(x,y):
    return fmt(x)+' '+fmt(y)
def line(d,c=ink,w=2,fill='none'):
    art.append(f'<path d="{d}" stroke="{c}" stroke-width="{w}" fill="{fill}"/>')
def disc(x,y,w,h,c,stroke='none',sw=1):
    art.append(f'<ellipse cx="{x}" cy="{y}" rx="{w}" ry="{h}" fill="{c}" stroke="{stroke}" stroke-width="{sw}"/>')
def seg(x,y,u,v,c,w=2):
    line('M'+xy(x,y)+' L'+xy(u,v),c,w)
def case(x,y,r,h,a,b,c,lip=1.8):
    line(f'M{x-r} {y}v{h}a{r} {a} 0 0 0 {2*r} 0v-{h}',ink,lip,b)
    disc(x,y,r,a,c,ink,lip)
def gradient(name, colours):
    stops=''.join(f'<stop offset="{p}%" stop-color="{c}"/>' for p,c in colours)
    art.append(f'<linearGradient id="{name}">{stops}</linearGradient>')
def ground(y,r):
    line(f'M{325-r} {y-18} l{2*r-90} -29 157 49 -{2*r-95} 24 z','none',0,'#101c2947')
    for k in range(1,7):
        seg(280-r+32*k,y+4+3*k,452+10*k,y-7+3*k,'#111b2d44',1)
def stamp(key, desc, back):
    text=''.join(art)
    title=html.escape(desc)
    (here/(key+'.svg')).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 660 520" width="1320" height="1040" stroke-linecap="round" stroke-linejoin="round"><title>{title}</title><rect width="660" height="520" fill="{back}"/>{text}</svg>\n')
    setup()
def setup():
    art.clear()
    gradient('brass',[(0,'#784722'),(14,'#c98e4d'),(29,'#f9e0a1'),(64,'#be7831'),(90,'#975125'),(100,'#f7cd72')])
    gradient('milk',[(0,'#d79a4f'),(21,'#ffe49b'),(50,'#fffbd7'),(76,'#fff2b9'),(100,'#e49e4b')])
    gradient('steel',[(0,'#687777'),(17,'#d6dfd5'),(34,'#fcf4dc'),(57,'#949690'),(86,'#667571'),(100,'#cbd3cb')])
    gradient('lagoon',[(0,'#092e37'),(11,'#146260'),(30,'#2d8476'),(40,'#136562'),(79,'#073a3b'),(100,'#0c5351')])
    gradient('enamel',[(0,'#102c52'),(8,'#184467'),(26,'#2e6697'),(33,'#457daa'),(42,'#2b5d89'),(72,'#133859'),(95,'#102d50'),(100,'#1d557d')])
art=[]
setup()
gold='url(#brass)'
light='url(#milk)'
silver='url(#steel)'

# A folding awning. The alternating gores follow the same projection as the roller.
for i in range(11):
    seg(92,136+24*i,558,69+24*i,'#90a9a7',1)
for x,y in [(178,153),(561,98)]:
    seg(x,y-18,x,y+192,ink,14)
    seg(x-3,y-18,x-3,y+192,cream,6)
    seg(x-100,y+154,x,y+189,ink,8)
    seg(x-100,y+154,x,y+189,cream,3)
    disc(x,y+189,8,8,brass,ink)
    disc(x,y+189,2,2,ink)
for i in range(16):
    x,y=174+24*i,152-3.45*i
    c=cream if i%2==0 else '#284f78'
    line(f'M{x} {y}l24 -3.45c-27 56 -61 112 -98 159l-24 3.45c37 -47 71 -103 98 -159Z',ink,1,c)
    line(f'M{x-98} {y+159}l24 -3.45v30q-11 23 -24 3.45z',ink,1.1,('#ebd9b1' if i%2==0 else '#17354e'))
    seg(x-98,y+183,x-74,y+179.55,'#d07141',2)
disc(80,308,6,6,brass,ink,2)
seg(161,150,571,91,ink,13)
seg(161,147,571,88,'#e9e0c4',5)
disc(159,149,8,12,brass,ink)
seg(571,96,571,390,ink,2)
seg(576,101,576,390,ink,2)
disc(573,390,7,16,brass,ink)
stamp('flats','Striped folding shade with a pull and hinged struts','#bdd4cf')

# Citrus press and cut fruit, with ribs following the slope of the cone.
ground(413,212)
disc(483,350,98,20,'#b186554f')
case(285,319,165,62,55,'#b4593d','#ffefc2')
line('M141 344L79 331L129 300',ink,2,'#fff1ce')
line('M79 331L121 373L141 373V344Z',ink,1.25,'#b4593d')
disc(285,329,143,43,'#c17242',ink)
disc(285,329,129,39,'#ffcc4d',ink)
for i in range(22):
    a=i*pi/11
    disc(round(285+111*cos(a)),round(329+31*sin(a)),4,2,'#9a4832')
line('M203 325Q216 283 233 216Q250 152 285 144Q320 152 337 216Q355 283 367 325Q297 363 203 325Z',ink,2,'#fff2c7')
for j in range(-4,5):
    line(f'M285 148 Q{285+11*j} 186 {285+18*j} {342-j*j}',('#d79762' if j<1 else '#b95536'),5)
    line(f'M285 150 Q{289+11*j} 186 {290+18*j} {342-j*j}',cream,2)
art.append('<g transform="translate(26 51)">')
disc(462,221,84,81,'#e8a929',ink,1.8)
disc(451,213,78,75,cream,ink)
for j in range(9):
    a,b=j*2*pi/9+.04,(j+1)*2*pi/9-.04
    def wedge(theta,r):
        return xy(451+r*cos(theta),213+.96*r*sin(theta))
    line('M'+wedge(a,10)+' L'+wedge(a,65)+' A65 62 0 0 1 '+wedge(b,65)+' L'+wedge(b,10)+'Z','none',0,'#ee9e26' if j%2 else '#f6b42d')
    for n in (a+.14,b-.13):
        line('M'+wedge(n,22)+' L'+wedge(n,56),'#ffd667',1.8)
line('M485 144 Q494 88 573 85 Q564 131 485 144',ink,1.5,'#306459')
seg(489,141,554,97,cream,1)
art.append('</g>')
stamp('villa','A ceramic citrus press over a bowl with a pouring lip','#efd5ae')

# Two folded steel trestles carry the curved bench. The seat is a bundle of ash slats.
ground(397,207)
for x,y in ((168,309),(431,271)):
    line(f'M{x-28} {y+8}l76 43v75l-18 3v-64l-44 -23v62l-14 -6Z',ink,2,olive)
    line(f'M{x+48} {y+51}l23 -4v75l-23 4z',ink,1.5,'#0c4546')
line("M132 307l81 45v16l-81 -45Z",ink,1.4,"#a96635")
for side in (0,1):
    for k in range(9):
        y=307+5*k if not side else 309-17.4*k
        x=131+9*k if not side else 132-2*k
        d=f'M{x} {y} q226 7 374 -77 l{9 if not side else -2} {5 if not side else -15.5} q-148 84 -374 77Z'
        if not side and k==8:line(f'M{x+9} {y+5}q226 7 374 -77v15q-148 84 -374 77z',ink,1.5,'#95562f')
        line(d,ink,1.25,'#eebd76' if k%3 else '#e6a661')
        if side:
            line(f'M{x} {y}q226 7 374 -77',cream,1.4)
            for dx,dy in ((36,-6),(314,-55)):disc(x+dx,round(y+dy),2.4,2.4,ink)
for x,y in ((184,281),(438,227)):
    for s,t in ((x,y+55),(x+76,y+76)):
        disc(s,t,10,5,brass,ink,1.8)
        disc(s-6,t,1.4,1.4,ink)
        disc(s+6,t,1.4,1.4,ink)
    line(f'M{x} {y+55}v-61q0 -27 24 -16l39 19q13 7 13 21v52',ink,11)
    line(f'M{x} {y+55}v-61q0 -27 24 -16l39 19q13 7 13 21v52',brass,6)
stamp('hospital','Arc of ash slats on green trestles, with two arm rests','#e0dfc9')

# Stackable school stools. A cut in the middle of the seat makes a handhold.
ground(402,223)
def stool(x,y,k,c,rim,twist=0,top=True):
    for a,b in ((-65,-6),(65,-6),(-40,15),(40,15)):
        a+=twist if b>0 else -twist
        line(f'M{x+a} {y+b}l{a*.31} {k}h{a*.09}',ink,14)
        line(f'M{x+a} {y+b}l{a*.31} {k}h{a*.09}',c,10)
        seg(x+a*1.31-4,y+b+k+1,x+a*1.31+4,y+b+k+1,ink,7)
    case(x,y,83,15,27,rim,c)
    if not top: return
    line(f'M{x-25} {y}h50',ink,10)
    line(f'M{x-22} {y+1}h46',rim,3)
stool(435,201,157,'#ecac30','#b66132',-9,False)
stool(435,161,157,'#e67648','#a74237',0,False)
stool(435,121,157,'#c84130','#9b3725',10)
stool(215,241,165,'#185f76','#124257')
stamp('school','Three vermilion and gold stools stacked beside one in blue','#f4ddac')
# A stone top and a spun bronze foot. A single glass throws a small oval shadow.
ground(426,153)
case(325,408,126,11,30,ink,olive)
line('M209 407 Q297 404 302 317V195H347V317Q349 402 441 407Q324 459 209 407',ink,2,'url(#lagoon)')
line('M302 295q23 6 46 0v6q-23 6 -46 0Z',ink,1,gold)
case(325,186,204,21,56,'#af9073','#f7ead3')
for j in range(8):
    x,y=225+j*27,153+(j%3)*17
    line(f'M{x} {y}l19 6l2 5l20 3l-4 2l22 8','#c7b59e',1)
disc(401,175,52,10,'#7660544d')
line('M328 91l9 78q28 18 56 0l9 -78',ink,2,'#edf3dc99')
disc(365,91,37,11,'#f0faeb99',ink,2)
disc(365,127,32,9,'#b2d3d1',ink)
seg(337,105,343,164,'#ffffff',4)
seg(398,96,390,169,ink,1.2)
disc(267,203,40,8,'#724d3f55')
line('M220 202 Q251 162 288 197 Q274 218 220 202Z',ink,1.5,'#d78a53')
for x in [244,255,266]:
    line(f'M{x-7} 197l7 -8',cream,2.8)
stamp('square','Two places under the arcade, with a water glass and a bread roll','#d5b8a3')

# A folding hand fan. Thin lines at every alternate fold, rivet through the sticks.
for i in range(31):
    a=pi*(1.12+.76*i/31)
    b=pi*(1.12+.76*(i+1)/31)
    def point(r,t):
        return xy(330+r*cos(t),393+r*sin(t))
    line(f'M{point(94,a)}L{point(300,a)}L{point(300,b)}L{point(94,b)}Z',ink,1,cream if i%2==0 else '#d6bba0')
    for r,c,w in ((283,'#255780',18),(262,'#255780',3),(148,'#27577b',6)):
        line('M'+point(r,a)+'L'+point(r,b),c,w)
    if i%2==0:
        line('M330 410L'+point(142,(a+b)/2),'#ad7041',6)
        line('M330 410L'+point(142,(a+b)/2),'#ecc08b',2)
for a in (1.12*pi,1.88*pi):
    line('M330 410L'+point(301,a),ink,12)
    line('M330 410L'+point(301,a),brass,8)
disc(330,410,16,16,gold,ink,2)
disc(330,410,5,5,ink)
stamp('church','A folding fan of linen with a blue double border and a brass rivet','#7c9c96')

# Foyer pendant, light held behind overlapping pressed metal shades.
for r,op in ((230,'0d'),(198,'0d'),(164,'14'),(135,'18')):disc(330,268,r,r,'#ffc97b'+op)
seg(330,-5,330,175,ink,9)
seg(328,-5,328,160,brass,3)
case(330,110,32,37,9,gold,'#eec994')
disc(330,282,121,130,light,ink,2)
for r,y in [(205,270),(175,223),(139,180)]:
    line(f'M{330-r} {y}l{r-34} -51h68l{r-34} 51q-{r} 42 -{2*r} 0Z',ink,2,'#b9442e')
    disc(330,y,r,23,'#8b3927',ink,1.6)
    line(f'M{330-r} {y}q{r} 46 {2*r} 0','#f0b168',4)
line('M211 276Q225 404 330 408Q435 404 449 276Q345 251 211 276Z','none',0,light)
disc(330,385,59,8,gold)
stamp('cinema','An opal globe behind three vermilion shades on the cinema landing','#231e32')

# A light for a table. The joint is drawn on the outside of a ribbed green ceramic foot.
for radius,alpha in ((234,'0d'),(179,'15'),(143,'22')):
    disc(330,200,radius,radius,'#ffd780'+alpha)
ground(411,135)
disc(330,408,104,24,'#081b20')
case(330,320,90,81,21,'url(#lagoon)','#258370')
for j in range(-8,9):
    a=j*pi/18
    x=330+90*sin(a)
    seg(x,320+21*cos(a),x,401+21*cos(a),'#092932',3)
    seg(x+1.9,320+21*cos(a),x+1.9,401+21*cos(a),'#5ca383',.9)
case(330,305,54,16,14,gold,cream)
disc(330,308,24,5,gold,ink)
case(330,181,14,127,6,gold,brass)
line('M197 219Q197 76 330 76Q463 76 463 219Q339 272 197 219Z',ink,2,light)
line('M197 219Q339 272 463 219','#d89446',4)
line('M225 170Q235 117 282 109','#fffdf0',7)
stamp('market','A low opal light with a foot of fluted green earthenware','#092e36')

# Folding chair. Two crossed pairs of legs, pinned through the centre.
line('M179 435L292 393L530 437L601 442L413 482Z','none',0,'#17132d50')
for i in range(5):seg(245+i*17,429+i*7,502+i*12,422+i*5,'#26183266',1)
for x,y in ((0,0),(234,46.8)):
    for d in (f'M{x+179} {y+435}L{x+371} {y+85}', f'M{x+292} {y+393}l-113 -122'):
        line(d,ink,15)
        line(d,'#c9ccbb',10)
        line(d,'#f4d8a4',2)
    disc(x+235.5,y+332,11,11,ink)
    disc(x+235.5,y+332,7,7,brass)
for j in range(13):
    x,y=371+18*j,85+3.6*j
    line(f'M{x} {y}l18 3.6 -37 67 -18 -3.6Z',ink,.75,cream if j%2 else '#e49328')
    x,y=179+18*j,271+3.6*j
    line(f'M{x} {y}l18 3.6 113 -42 -18 -3.6Z',ink,.85,cream if j%2 else '#e49328')
for x,y in ((179,271),(292,229),(371,85),(334,152)):
    seg(x-7,y-1,x+237,y+47,ink,8)
    seg(x-7,y-3,x+237,y+45,brass,4)
stamp('street','A folding chair in saffron and unbleached cotton for the doorway','#994537')

# Two enamel dishes clipped together. The handle folds flat against the lid.
ground(427,173)
for y in (296,194):
    case(320,y,142,93,39,'url(#enamel)','#4e7995')
    line(f'M178 {y+73}a142 39 0 0 0 284 0','#f6dcb2',3)
    case(320,y-4,150,12,41,cream,'#265d88')
line('M171 189Q183 132 320 132Q457 132 469 189Q331 260 171 189',ink,1.4,'url(#enamel)')
disc(320,158,96,19,'#164164',cream,2)
case(320,138,29,22,8,gold,brass)
line('M198 406V176Q198 130 227 99Q253 65 320 65Q387 65 413 99Q442 130 442 176V406',ink,13)
line('M198 406V176Q198 130 227 99Q253 65 320 65Q387 65 413 99Q442 130 442 176V406',brass,8)
line('M265 73 Q320 57 375 73',ink,23)
line('M265 73 Q320 57 375 73','#b46c3c',16)
for x in (198,442):
    for y in (232,332):
        line(f'M{x-12} {y-26}h24v46h-24z',ink,2,gold)
        disc(x,y+9,4,4,ink)
    line(f'M{x-7} 194v28h14v-28q-7 -11 -14 0Z',ink,2,'#e6a950')
    line(f'M{x-9} 235v-29h18v29q-9 10 -18 0z',ink,2,gold)
    seg(x-6,215,x+6,215,ink,3)
    seg(x-5,229,x+5,229,cream,2)
seg(517,374,546,219,ink,16)
seg(517,374,546,219,'#bdc2b9',13)
disc(547,199,26,42,silver,ink,2)
stamp('hotel','A deep blue enamel supper carrier with two dishes and a nickel spoon','#cea466')
