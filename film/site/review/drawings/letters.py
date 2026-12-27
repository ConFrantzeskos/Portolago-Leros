"""A simple compass-and-rule hand for titles, local names and dimensions.
Each stroke is specified relative to a cap height of ten units.
"""
from html import escape

shape={
'©':(10,'M10 5A5 5 0 1 0 0 5A5 5 0 1 0 10 5ZM6.8 3.1A2.55 2.55 0 1 0 6.8 6.9'),
'°':(3.2,'M3.2 1.6A1.6 1.6 0 1 0 0 1.6A1.6 1.6 0 1 0 3.2 1.6Z'),
'À':(8,'M0 10L4 0L8 10M1.5 6.25H6.5M2.6 -3.5L4.5 -1.8'),
'A':(8,'M0 10L4 0L8 10M1.5 6.25H6.5'),
'B':(7,'M0 0V10H4A2.65 2.65 0 0 0 4 4.7H0H3.5A2.35 2.35 0 0 0 3.5 0Z'),
'C':(9,'M8.5 1.5A5 5 0 1 0 8.5 8.5'),
'D':(8,'M0 0V10H3A5 5 0 0 0 3 0Z'),
'E':(6,'M6 0H0V10H6M0 4.7H5'),
'F':(6,'M6 0H0V10M0 4.7H5'),
'G':(10,'M8.5 1.5A5 5 0 1 0 10 5H5.5'),
'H':(7,'M0 0V10M7 0V10M0 5H7'),
'I':(.3,'M0 0V10'),
'J':(5,'M5 0V7.5A2.5 2.5 0 0 1 0 7.5'),
'K':(7,'M0 0V10M7 0L0 6M2.45 3.9L7 10'),
'L':(6,'M0 0V10H6'),
'M':(9,'M0 10V0L4.5 8L9 0V10'),
'N':(8,'M0 10V0L8 10V0'),
'O':(10,'M10 5A5 5 0 1 0 0 5A5 5 0 1 0 10 5Z'),
'P':(7,'M0 10V0H4A2.8 2.8 0 0 1 4 5.6H0'),
'Q':(10,'M10 5A5 5 0 1 0 0 5A5 5 0 1 0 10 5ZM6.8 7L10 10.5'),
'R':(7,'M0 10V0H4A2.65 2.65 0 0 1 4 5.3H0M3.5 5.3L7 10'),
'S':(6.5,'M6.1 1.2C5 -1 0 0 .25 2.5C.5 5.4 6.5 4 6.5 7.4C6.5 10.4 1.5 11 0 8.5'),
'T':(7,'M0 0H7M3.5 0V10'),
'U':(7,'M0 0V6.5A3.5 3.5 0 0 0 7 6.5V0'),
'V':(8,'M0 0L4 10L8 0'),
'W':(12,'M0 0L3 10L6 1L9 10L12 0'),
'X':(7,'M0 0L7 10M7 0L0 10'),
'Y':(8,'M0 0L4 5.5L8 0M4 5.5V10'),
'Z':(7,'M0 0H7L0 10H7'),
'0':(6,'M0 3A3 3 0 0 1 6 3V7A3 3 0 0 1 0 7Z'),
'1':(3,'M0 2L3 0V10'),
'2':(6,'M0 3A3 3 0 0 1 6 3C6 5 1 8 0 10H6'),
'3':(6,'M0 0H5.8L2 4.5A2.9 2.9 0 1 1 0 8.2'),
'4':(7,'M5 10V0L0 7H7'),
'5':(6,'M6 0H1L.5 4.6A3.1 3.1 0 1 1 0 8'),
'6':(6,'M5.2 0L.5 5.3A3 3 0 1 0 .6 5.2'),
'7':(6,'M0 0H6L1.4 10'),
'8':(6,'M3 4.3A2.15 2.15 0 1 1 3.01 4.3A2.85 2.85 0 1 1 3 4.3'),
'9':(6,'M.8 10L5.5 4.7A3 3 0 1 0 5.4 4.8'),
"'":(.5,'M.5 .0L0 2.1'),
'.':(.6,'M0 9.2V10'),
',':(.8,'M.7 9L0 11.3'),
'+':(6,'M0 5H6M3 2V8'),
'-':(5,'M0 5H5'),
'/':(4,'M0 10L4 0'),
' ':(4,''),
}
def letter(p,x,y,caption,h=24,colour='#182f37',space=3.3,weight=1.05,aspect=.90,align=0):
    w=(sum(shape[c][0]+space for c in caption)-space)*h*.1*aspect
    start=x-w*align
    p.put(f'<g aria-label="{escape(caption)}" transform="translate({start:.2f} {y}) scale({.1*h*aspect:.3f} {.1*h:.3f})" stroke="{colour}" stroke-width="{weight}" stroke-linecap="square" stroke-linejoin="bevel" fill="none">')
    i=0
    for c in caption:
        width,path=shape[c]
        if path:p.put(f'<path d="{path}" transform="translate({i:.2f} 0)"/>')
        i+=width+space
    p.put('</g>')
    return start+w
