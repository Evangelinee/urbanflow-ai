"""Host-side orchestration. No third-party packages needed inside Blender."""
import argparse
import hashlib
import json
import subprocess
from pathlib import Path
from PIL import Image
from geometry import build
from review import export,SHOTS

PROFILES = {'preview':([480,270],12,16),'review':([1920,1080],30,48),'full':([1920,1080],30,48)}


def fingerprint():
    digest = hashlib.sha256()
    for name in ['review.py','scene.py','props.py','closeup.py','detail.py','data/ridges.csv','geometry.py','render.py','data/fujairah.json','requirements.txt']:
        digest.update(Path(name).read_bytes())
    return digest.hexdigest()[:16]


def valid(path,size):
    try:
        with Image.open(path) as im:
            im.load()
            return im.format=='PNG' and list(im.size)==size
    except (OSError,ValueError):
        return False


def missing(folder,mode):
    size,fps,_ = PROFILES[mode]
    frames=SHOTS if mode=='review' else range(1,5*fps+1)
    return [f for f in frames if not valid(folder/f'{f:04}.png',size)]


def run(root,mode,approved=False,limit=None):
    base = root.resolve()/fingerprint()
    review = base/'review'
    if mode=='full' and (not approved or missing(review,'review') or
                         any(not valid(review/(n+'.png'),[1920,1080]) for n in SHOTS.values())):
        raise SystemExit('Inspect the matching three Full HD stills first, then supply --approve.')
    if limit is not None and limit<1:
        raise SystemExit('Use a positive batch size.')
    folder = base/mode
    folder.mkdir(parents=True,exist_ok=True)
    size,fps,samples = PROFILES[mode]
    if mode=='full':
        import shutil
        for f in SHOTS:
            name=f'{f:04}.png'
            if not valid(folder/name,size):
                shutil.copyfile(review/name,folder/name)
    todo = missing(folder,mode)
    if todo:
        data = build(mode=='preview')
        print(folder, data['stats'], flush=True)
        data.update(size=size,fps=fps,samples=samples)
        (folder/'scene.json').write_text(json.dumps(data))
        (folder/'pending.json').write_text(json.dumps(todo[:limit]))
        subprocess.run(['blender','-b','--factory-startup','--python-exit-code','1',
                        '-P','scene.py','--',str(folder)],check=True)
    remaining = missing(folder,mode)
    if remaining:
        print(len(remaining),'frames left. Repeat the command to resume.')
        return
    if mode=='review':
        export(folder)
        print(folder/'metrics.json')
        return
    temp = folder/'encoding.mp4'
    subprocess.run(['ffmpeg','-loglevel','error','-y','-framerate',str(fps),'-start_number','1',
                    '-i',str(folder/'%04d.png'),'-frames:v',str(5*fps),'-vf',
                    "drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf:text='© OpenStreetMap contributors  /  ODbL  /  Terrain © Mapzen · SRTM':fontsize=h/54:fontcolor=white@0.85:x=12:y=h-th-8",
                    '-c:v','libx264','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',str(temp)],check=True)
    temp.replace(folder/'city.mp4')
    print(folder/'city.mp4')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--root',type=Path,default=Path('output'))
    parser.add_argument('--mode',choices=PROFILES,default='review')
    parser.add_argument('--approve',dest='approved',action='store_true')
    parser.add_argument('--limit',type=int)
    run(**vars(parser.parse_args()))
