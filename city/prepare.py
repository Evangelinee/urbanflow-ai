"""Merge tiles by element type and ID. Drop contributor metadata from the portable snapshot."""
from .extent import *
import lzma
DATA=Path('data/processed/fujairah/osm.json.xz')
def pack():
    manifest=json.loads((RAW/'manifest.json').read_text())
    nodes,ways,rels={},{},{}
    for filename,meta in sorted(manifest.items()):
        if not filename.endswith('.osm'):continue
        f=RAW/filename
        assert hashlib.sha256(f.read_bytes()).hexdigest()==meta['sha256']
        for e in ET.parse(f).getroot():
            if e.tag not in ('node','way','relation'):continue
            i=int(e.get('id')); v=int(e.get('version')); t=tags(e)
            dest={'node':nodes,'way':ways,'relation':rels}[e.tag]
            if i in dest and dest[i][0]>=v:continue
            if e.tag=='node':dest[i]=[v,t,float(e.get('lon')),float(e.get('lat'))]
            elif e.tag=='way':dest[i]=[v,t,refs(e)]
            else:dest[i]=[v,t,[(m.get('type'),int(m.get('ref')),m.get('role')) for m in e.findall('member')]]
    keys={'highway','building','junction','place','parking','amenity','natural','water','landuse','crossing'}
    rels={i:r for i,r in rels.items() if keys.intersection(r[1]) or r[1].get('type') in ('restriction','route','multipolygon')}
    members={id for _,_,ms in rels.values() for kind,id,role in ms if kind=='way'}
    ways={i:w for i,w in ways.items() if i in members or keys.intersection(w[1]) or 'Fujairah Fort' in str(w[1])}
    used={i for _,_,ids in ways.values() for i in ids}
    nodes={i:n for i,n in nodes.items() if i in used or keys.intersection(n[1])}
    DATA.parent.mkdir(parents=True,exist_ok=True)
    DATA.write_bytes(lzma.compress(json.dumps([nodes,ways,rels],ensure_ascii=False,separators=(',',':')).encode()))
    print('Nodes, ways, relations',len(nodes),len(ways),len(rels))
def load():
    return [{int(i):v for i,v in d.items()} for d in json.loads(lzma.decompress(DATA.read_bytes()))]
if __name__=='__main__':pack()
