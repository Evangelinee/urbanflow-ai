"""Cache the selected way, its reference and tiled OSM XML responses."""
from pathlib import Path
import math,subprocess,time,hashlib,json,datetime
from xml.etree import ElementTree as ET
RAW=Path("data/raw/fujairah")
API='https://api.openstreetmap.org/api/0.6/'
AGENT='UrbanFlowAI/1.0 (+https://github.com/Evangelinee/urbanflow-ai)'
def get(url,dest):
    dest.parent.mkdir(exist_ok=True,parents=True)
    if not dest.exists():
        tmp=dest.with_suffix('.part')
        for k in range(3):
            status=subprocess.check_output(['curl','-sSL','--max-time','95','-A',AGENT,'-w','%{http_code}',url,'-o',str(tmp)]).decode()
            if status=='200':
                tmp.replace(dest)
                break
            if status=='400':return False
            time.sleep(3+3*k)
        if not dest.exists():raise RuntimeError((url,status))
    return True
def collect():
    result={}
    def fetch(path,url):
        p=RAW/path
        if not get(url,p):return False
        result[path]=dict(url=url,utc=datetime.datetime.fromtimestamp(p.stat().st_mtime,datetime.timezone.utc).isoformat(),sha256=hashlib.sha256(p.read_bytes()).hexdigest())
        print(path,p.stat().st_size,flush=True)
        return True
    for suffix in ('14','full'):fetch(suffix+'.xml',API+'way/872858707/'+suffix)
    nodes=ET.parse(RAW/'full.xml').findall('node')
    xs,ys=zip(*[(float(n.get('lon')),float(n.get('lat'))) for n in nodes])
    def tile(w,s,e,n,key):
        box=','.join(f'{v:.6f}' for v in [w,s,e,n])
        if fetch('tile_'+key+'.osm',API+'map?bbox='+box):return
        if len(key)>6:raise RuntimeError(box)
        for i,(a,b) in enumerate([(w,(w+e)/2),((w+e)/2,e)]):
            for j,(c,d) in enumerate([(s,(s+n)/2),((s+n)/2,n)]):tile(a,c,b,d,key+str(i)+str(j))
    w,s=min(xs)-.003,min(ys)-.003
    dx,dy=(max(xs)+.003-w)/4,(max(ys)+.003-s)/4
    for j in range(4):
        for i in range(4):tile(w+i*dx,s+j*dy,w+(i+1)*dx,s+(j+1)*dy,str(i)+str(j))
    (RAW/'manifest.json').write_text(json.dumps(result,indent=2))
if __name__=='__main__':collect()
