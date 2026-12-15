"""Regenerate the self-contained notebook after changing code or map data."""
import base64
import json
import zlib
from pathlib import Path

cells=[]
def add(source,kind='code'):
    cell=dict(cell_type=kind,metadata={},source=source.splitlines(True))
    if kind=='code':
        compile(source,'cell','exec')
        cell.update(outputs=[],execution_count=None)
    cells.append(cell)


add("""# UrbanFlow AI · Fujairah waterfront
**Phase 1 · Procedural miniature city** | Three Full HD review stills · CPU · Cycles

Run in a fresh Google Colab runtime. The default uses the embedded source and map. To work from GitHub instead, fill in the public repository URL. Mount Drive to resume after a runtime reset. The final cell stays disabled until you opt in.

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. Elevation © [Mapzen](https://github.com/tilezen/joerd/blob/master/docs/attribution.md) / SRTM.""",'markdown')
add("""from pathlib import Path
import os, sys, subprocess, tempfile, base64, zlib
REPO = '' # @param {type:"string"}
USE_DRIVE = True # @param {type:"boolean"}
if USE_DRIVE:
    from google.colab import drive
    drive.mount('/content/drive')
root = Path('/content/drive/MyDrive/UrbanFlow-AI' if USE_DRIVE else '/content/urbanflow-output')
project = Path(tempfile.mkdtemp(prefix='urbanflow-'))
if REPO:
    assert REPO.startswith('https://github.com/')
    subprocess.run(['git','clone','--depth','1',REPO,str(project)],check=True)
os.chdir(project)
print(project, root)""")
add('## Restore the source\nThese cells write the included files only in embedded mode. Expand each cell to study the implementation.','markdown')
for name in ['requirements.txt','setup_colab.sh','extract.py','elevation.py','geometry.py','detail.py','props.py','closeup.py','review.py','scene.py','render.py','test_phase1.py']:
    add(f"# {name}\nif not REPO:\n    Path('{name}').write_text(r'''"+Path(name).read_text()+"''')")
for file in ('data/fujairah.json','data/ridges.csv'):
    payload=base64.b64encode(zlib.compress(Path(file).read_bytes())).decode()
    add(f"# Compressed {file}\nif not REPO:\n    Path('data').mkdir(exist_ok=True)\n    payload = (\n"+''.join("        '"+payload[i:i+100]+"'\n" for i in range(0,len(payload),100))+ f"    )\n    Path('{file}').write_bytes(zlib.decompress(base64.b64decode(payload)))")
add('## Install and test\nThe setup downloads Blender 4.3.2 and checks its SHA-256 digest. Geometry runs in the host Python process. Blender reads only mesh coordinates and render settings.','markdown')
add("""def run(*args):
    subprocess.run(args,check=True)
run('bash','setup_colab.sh')
run(sys.executable,'-m','unittest','-v')
run(sys.executable,'-c',"from geometry import build; d=build(False); print({k:d[k] for k in ['origin','stats','land_fraction','road_m2']})")""")
add('## Render and inspect\nRerun this cell after an interruption. Check that water stays on the seaward side, the corners stay visible and street textures remain sharp. Inspect gaps against the [map](https://www.openstreetmap.org/#map=16/25.1305/56.3561).','markdown')
add("""from IPython.display import Video, Image, display
def movie(mode='review'):
    extras = ['--mode','full','--approve','--limit','10'] if mode=='full' else []
    cmd = [sys.executable,'render.py','--root',str(root),*extras]
    with open('render.log','w') as log:
        result = subprocess.run(cmd,stdout=log,stderr=subprocess.STDOUT)
    print(Path('render.log').read_text()[-1200:])
    result.check_returncode()
    key = subprocess.check_output([sys.executable,'-c','from render import fingerprint; print(fingerprint())'],text=True).strip()
    folder=root/key/mode
    if mode=='review':
        for name in ('City_Overview','Neighbourhood','Street_Closeup'):
            display(Image(filename=str(folder/(name+'.png')),width=960))
        print((folder/'metrics.json').read_text())
    elif (folder/'city.mp4').exists():
        display(Video(str(folder/'city.mp4'),embed=True,width=960))
movie()""")
add('## Optional 1080p render\nOnly enable this after you have reviewed all three stills. The 150-frame render runs in batches of ten. Repeat the final cell until the movie appears.','markdown')
add("""APPROVE_FULL = False # @param {type:"boolean"}
if APPROVE_FULL:
    movie('full')""")
Path('UrbanFlow_AI.ipynb').write_text(json.dumps(dict(cells=cells,nbformat=4,nbformat_minor=4,
    metadata=dict(kernelspec=dict(name='python3',display_name='Python 3',language='python'))),indent=1))
