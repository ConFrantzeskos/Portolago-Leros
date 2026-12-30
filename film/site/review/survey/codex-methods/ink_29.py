"""Independent ink-profile checks. Run at the codex root with -B, numpy, Pillow and pypdf. Pass O0076 as argv[1]."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from pypdf import PdfReader


def plate(source, page, oid):
    reader = PdfReader(next(Path('../library', source).glob('*.pdf')))
    return next(obj.image for obj in reader.pages[page-1].images
                if obj.indirect_reference.idnum == oid)


def peaks(a, x, y, dx, dy, axis, span):
    strip = a[y:y+dy, x:x+dx]
    profile = np.median(strip, axis=axis)
    pos = y if axis else x
    return [int(pos+i+1) for i in range(len(profile)-2)
            if profile[i] > profile[i+1] <= profile[i+2]
            and np.percentile(profile, 85) - profile[i+1] > span]


# Known-answer test for both axes, noise from an annotation and a planted shift.
sample = np.full((60, 120), 255)
sample[[8, 13, 42]] = 0
sample[:, 91] = 0
assert peaks(sample, 6, 3, 106, 52, 1, 40) == [8, 13, 42]
assert peaks(sample, 6, 3, 106, 52, 0, 40) == [91]
sample[42] = 255
sample[51] = 0
assert peaks(sample, 6, 3, 106, 52, 1, 40) == [8, 13, 51]

# Includes letters, pipes, boundaries and both faces. Read beside original.
def show(source, im, cuts):
    a = np.asarray(im.convert('L'))
    for x,y,dx,dy,axis,minimum in cuts:
        print(source, (x,y,dx,dy), 'y' if axis else 'x', peaks(a,x,y,dx,dy,axis,minimum))


show('X0183', plate('X0183',260,9712),
     [(x,563,36,167,1,17) for x in (192,420,536,632,714,954,1188,1285,1570)] +
     [(762,y,165,18,0,32) for y in (287,350,449,525,762,851)] +
     [(1325,496,197,21,0,30),(32,274,70,20,0,35),(425,432,350,13,0,165),
      (448,395,13,159,1,150),(620,410,8,131,1,160)])
show('X0002', plate('X0002',44,527),
     [(365,390,14,120,1,24),(481,333,125,9,0,31),(481,541,125,9,0,20),
      (267,306,226,5,0,160),(301,293,8,89,1,160),(393,285,9,95,1,160)])
show('O0076', Image.open(sys.argv[1]),
     [(719,1220,30,148,1,17),(891,1398,139,20,0,21),(613,1115,288,7,0,142)])
show('X0041', Image.open('../library/X0041/page_38.jpg'),[(419,230,7,60,1,22)])
show('X0037', Image.open('../library/X0037/page_27.jpg'),[(430,489,36,2,0,40),(438,514,4,46,1,20)])
