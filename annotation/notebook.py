"""Package the current checked-in annotation sources for offline map generation."""
import base64,json,zlib,hashlib,io,zipfile
from pathlib import Path
cells=[]
def cell(src,md=False):
    item=dict(cell_type='markdown' if md else 'code',source=src.splitlines(True),metadata={})
    if not md:
        compile(src,'cell','exec')
        item.update(execution_count=None,outputs=[])
    cells.append(item)

cell("""# UrbanFlow AI · Fujairah waterfront atlas
**Phase 1 · Geospatial annotation**  
Run all cells on a CPU runtime. This notebook uses the saved OSM data and a static reference map, so later map edits cannot silently change the analysis. Only package installation requires network access. The source bundle is local to this notebook.

Map data and standard cartography © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright). Data under ODbL 1.0. Red markers are proximity checks, not observed incidents.""",True)
paths=['geometry.py','extract.py','requirements.txt','data/fujairah.json','test_annotation.py']+['annotation/'+p for p in ['__init__.py','atlas.py','layers.py','supplement.py','supplement.json','osm_standard.png','validate.py','requirements.txt','viewer.html']]
buf=io.BytesIO()
with zipfile.ZipFile(buf,'w') as z:
    for p in paths:z.writestr(zipfile.ZipInfo(p),Path(p).read_bytes(),compress_type=zipfile.ZIP_DEFLATED)
payload=base64.b64encode(buf.getvalue()).decode()
cell("""# Restore the source and the fixed map inputs into a fresh directory
import base64, hashlib, io, os, subprocess, sys, tempfile, zipfile
from pathlib import Path
payload = (
"""+''.join("    '"+payload[i:i+120]+"'\n" for i in range(0,len(payload),120))+""")
bundle = base64.b64decode(payload)
assert hashlib.sha256(bundle).hexdigest() == '"""+hashlib.sha256(buf.getvalue()).hexdigest()+"""'
work = Path(tempfile.mkdtemp(prefix='urbanflow_atlas_'))
with zipfile.ZipFile(io.BytesIO(bundle)) as archive:
    archive.extractall(work)
os.chdir(work)
print('Project folder', work)""")
cell("""# Install the host tools. Blender is not needed for these 2D maps.
def run(*args):
    subprocess.run(args, check=True)
run('apt-get','-qq','update')
run('apt-get','-qq','install','-y','libcairo2','fonts-dejavu-core')
run(sys.executable,'-m','pip','install','-q','-r','annotation/requirements.txt')""")
cell("""## From the street network to a map
The original geometry module projects each longitude and latitude to metres. Open the file browser at the printed path. Read geometry.py for the crop and annotation/layers.py for the feature rules. Adjacent road nodes define three-arm junctions. A 25 m threshold identifies which of these are close to an OSM parking area. One polygon can have several nearby junctions.""",True)
cell("""run(sys.executable,'-m','unittest','-v','test_annotation')
run(sys.executable,'-m','annotation.atlas')
run(sys.executable,'-m','annotation.validate')""")
cell("""from IPython.display import Image,display
out = Path('output/annotation')
for p in sorted(out.glob('*.png')):
    display(Image(filename=str(p),width=1000))""")
cell("""# Download all six full-size maps, HTML viewer, GeoJSON files and summary
from google.colab import files
with zipfile.ZipFile('Fujairah_Atlas.zip','w',zipfile.ZIP_DEFLATED) as z:
    for p in out.rglob('*'):
        if p.is_file():z.write(p,p.relative_to(out))
files.download('Fujairah_Atlas.zip')""")
Path('Fujairah_Annotation.ipynb').write_text(json.dumps(dict(nbformat=4,nbformat_minor=4,metadata=dict(kernelspec=dict(name='python3',display_name='Python 3',language='python')),cells=cells),indent=1))
