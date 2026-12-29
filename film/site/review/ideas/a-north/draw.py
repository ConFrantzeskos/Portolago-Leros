"""Render just one still in a free turn. Run from the review clone with system Python."""
import argparse
from contextlib import nullcontext
import os
from pathlib import Path
import re
import subprocess
import sys
import time

root = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(root))
from pipeline.engine.gpu_queue import GpuLock

project = root.parent / 'PortolagoUE'
editor = '/Users/Shared/Epic Games/UE_5.9/Engine/Binaries/Mac/UnrealEditor-Cmd'
cli = argparse.ArgumentParser(description=__doc__)
cli.add_argument('folder', type=Path)
cli.add_argument('view', choices=['an_living','an_porch','raid_04','raid_06'])
cli.add_argument('mode', choices=['traced','lumen','proof'], default='traced', nargs='?')
args = cli.parse_args()
raid = args.view.startswith('raid_')
if raid != (args.mode == 'proof'):
    cli.error('Use proof for the raid, traced or lumen for A North.')
if raid:
    folder = os.environ.get('U3_FOLDER', 'Quay')
    assert re.fullmatch('Quay[A-Za-z0-9_]*', folder)
else:
    folder = os.environ.get('ANORTH_TRIAL', 'ANorth')
    assert re.fullmatch(r'ANorth(_[A-Za-z0-9]+)?', folder)
out = args.folder.resolve(strict=True) / 'engine'
name = args.view + '-' + args.mode
level = '/Game/' + folder + '/'
queue = 'Q_' + args.view + '_' + args.mode
if not (project/'Content'/folder/(queue+'.uasset')).exists():
    raise SystemExit('Run presets.py first')


def available():
    # Protect against older renderers launched without the shared queue.
    lines = subprocess.check_output(['ps','-ax','-o','comm=,args='],text=True).splitlines()
    for row in lines:
        if re.search(r'^(?:\S*/)?(?:[Pp]ython[.0-9]*|[Bb]lender)\s',row.strip()) and re.search(
                r'/(?:farm|trial|shoot|live|render|probe|isole/make)\.py\b|\s-b\s',row):
            raise SystemExit('Blender has the chip. Wait for the end of the run.')
        if 'UnrealEditor-Cmd ' in row and '-game ' in row:
            raise SystemExit('Another queue is running.')


with (nullcontext() if os.environ.get('PORTOLAGO_GPU_HELD') else GpuLock(owner='unreal', job=name)) as held:
    available()
    start = time.time()
    with (out/(name+'.log')).open('w') as log:
        subprocess.run([editor, str(project/'PortolagoUE.uproject'), level + args.view, '-game',
                        '-LevelSequence='+level+'S_'+args.view, '-MoviePipelineConfig='+level+queue,
                        '-EnablePlugins=MovieRenderPipeline',
                        *(['-ini:Engine:[/Script/Engine.RendererSettings]:r.PostProcessing.PropagateAlpha=1'] if raid else []),
                        '-windowed', '-resx=1280', '-resy=720',
                        '-ini:Engine:[DevOptions.Shaders]:NumUnusedShaderCompilingThreads=15',
                        '-unattended', '-nosplash', '-nosound', '-NoLoadingScreen', '-notexturestreaming',
                        '-stdout', '-FullStdOutLogOutput'], stdout=log, stderr=subprocess.STDOUT,
                       pass_fds=(held.fileno(),) if held else (), check=True, timeout=480)
    files = [p for p in out.glob(name+'.*.exr') if p.stat().st_mtime >= start]
    if len(files) != 1:
        raise RuntimeError('Expected one new EXR. Check the queue log.')
    print(files[0].name, round(time.time()-start,1),'seconds')
