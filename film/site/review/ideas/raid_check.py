"""Run in the Blender environment. Apply the proposed changes only to temporary copies."""
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch
import shutil
import subprocess
import sys

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
VISION = ROOT / 'pipeline/vision'


def check_colour(layers):
    curve = ([0., 1.], [0., 1.])
    orange = np.array([1., .4, 0.])
    edge = np.array([[0., .2, .5, .8, 1.]])
    opacity = edge[..., None]
    for key in ([0,1,0], [0,0,1]):
        rgb = orange * opacity + key * (1 - opacity)
        light, cover = layers.theirs(rgb, 'key', key, curve, None, edge)
        np.testing.assert_allclose(cover, edge)
        np.testing.assert_allclose(light[0,2], orange)
        np.testing.assert_allclose(light[0,0], 0)
        rgba = np.dstack((np.broadcast_to(orange,rgb.shape),edge))
        straight, alpha = layers.theirs(rgba, 'alpha', key, curve, None)
        for ground in (0,1):
            expected = straight * alpha[...,None] + (1-alpha[...,None]) * ground
            np.testing.assert_allclose(light * cover[...,None] + (1-cover[...,None]) * ground, expected, atol=1e-6)
        print('Recovered at half cover', key, light[0,2], cover[0,2])
    # Isolate the distance test. A mast stands in front of the middle pixel.
    deep = SimpleNamespace(mine=np.ones_like(edge), near=np.array([[9,9,2,9,9]]), far=np.full_like(edge,10))
    with patch.object(layers, 'over', side_effect=lambda plate,*a,**k: (plate, None, None)):
        for ground in (0.,1.):
            plate = np.full_like(rgb,ground)
            frame = layers.between(plate, deep, None, [], light, cover, 5)
            expected = orange * opacity + ground*(1-opacity)
            expected[0,2] = ground
            np.testing.assert_allclose(frame, expected, atol=1e-6)


def reject(function, *args):
    try:
        function(*args)
    except (ValueError, subprocess.CalledProcessError, OSError):
        return
    raise AssertionError(f'Should have rejected {args}')


def check_input(raid, folder):
    shot = next(q for q in raid.SHOTS if q['shot']=='raid-06')
    ffmpeg = shutil.which('ffmpeg')
    files = folder/'pictures'
    files.mkdir()
    options = dict(how='alpha', first=120, ffmpeg=ffmpeg, **{'with':files})

    def save(i):
        Image.new('RGBA', (16,9), (i%256,0,0,128)).save(files/f'{i}.png')

    def read(**kwargs):
        return raid.delivery(dict(options, **kwargs), shot, 16, 9)

    save(0)
    reject(read)
    trim = read(last=120)
    assert trim(119)[0] is None and trim(120)[0] is not None and trim(121)[0] is None
    # Record the exclusions join passes to the original cloud renderer before,
    # on and after a one-frame replacement. No artist plates are needed.
    from contextlib import ExitStack
    import shoot
    dummy = np.zeros((9,16,3),np.float32)
    lens = SimpleNamespace(at=np.zeros(3),ahead=np.ones(3))
    plates = [folder/'plate'/f'{i:04}.exr' for i in (119,120,121)]
    with ExitStack() as stack:
        def stub(module, name, value):
            return stack.enter_context(patch.object(module,name,return_value=value))
        stub(raid,'taken',(shot,plates))
        stub(raid,'printed',0)
        stub(shoot,'read',dummy)
        stub(raid.layers,'curve',([0,1],[0,1]))
        stub(raid.layers,'Deep',SimpleNamespace(lens=lens))
        stub(raid.layers,'over',(dummy,None,None))
        stub(raid.layers,'between',dummy)
        stub(raid.layers,'write',None)
        sky = stub(raid,'sky',[])
        raid.join([str(folder),'raid-06','with='+str(files),'first=120','last=120'])
        assert [call.args[2] for call in sky.call_args_list] == [set(),{'blast'},set()]
    for i in range(1,192):
        save(i)
    impact = read()
    for i in (2, 10, 121, 191):
        assert round(impact(120+i)[0][0,0,0]*255)==i
    reject(lambda:read(first=0))
    save(192)
    reject(read)
    for i in range(193,312):
        save(i)
    assert round(read(first=0)(311)[0][0,0,0]*255)==55
    (files/'2.png').rename(files/'001.png')
    reject(lambda:read(first=0))
    (files/'001.png').rename(files/'712.png')
    reject(lambda:read(first=0))
    (files/'712.png').write_bytes(b'bad png')
    (files/'712.png').rename(files/'2.png')
    reject(lambda:read(first=0))
    save(2)
    Image.new('RGB',(16,9)).save(files/'2.png')
    reject(lambda:read(first=0))
    save(2)
    masked = read(first=0,how='key',matte=files)
    assert round(masked(28)[1][0,0]*255)==28
    assert ffmpeg and shutil.which('ffprobe'), 'Movie checks need ffmpeg and ffprobe'
    movie = folder/'return.mkv'
    subprocess.run([ffmpeg,'-v','error','-framerate','24','-i',str(files/'%d.png'),'-frames:v','3',
                    '-c:v','ffv1','-pix_fmt','bgra',str(movie)],check=True)
    def video(last, tool=ffmpeg):
        return read(last=last,ffmpeg=tool,**{'with':movie})
    assert round(video(122)(122)[0][0,0,0]*255)==2
    reject(video,121)
    reject(video,123)
    reject(video,122,'/usr/bin/false')
    print('Passed clocks, natural order, offsets, trim, colour and matte, bad sequences and movie decoding')


work = ROOT/'work'
work.mkdir(exist_ok=True)
with TemporaryDirectory(dir=work) as tmp:
    folder = Path(tmp)
    target = folder/'pipeline/vision'
    target.mkdir(parents=True)
    for name in ('layers.py','raid.py'):
        shutil.copyfile(VISION/name,target/name)
    subprocess.run(['patch','-s','-p1','-i',str(HERE/'raid.patch')],cwd=folder,check=True)
    sys.path[:0] = [str(target),str(VISION)]
    import raid
    assert all(Path(m.__file__).parent == target for m in (raid,raid.layers))
    check_colour(raid.layers)
    check_input(raid,folder)
