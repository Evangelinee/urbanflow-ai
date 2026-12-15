"""Optional one-time import. Pass a raw OSM Map API response matching the baseline."""
import sys, json
from pathlib import Path
from xml.etree import ElementTree as ET
from extract import extract,URL
from geometry import local,TILE
import shapely as s

def import_osm(xml):
    raw=Path(xml).read_bytes()
    snapshot=json.loads(Path('data/fujairah.json').read_text())
    if json.loads(json.dumps(extract(raw)))!=snapshot:
        raise ValueError("Map changed. Keep the existing supplement and review the differences first.")
    root=ET.fromstring(raw)
    coords={n.get('id'):[float(n.get('lon')),float(n.get('lat'))] for n in root.findall('node')}
    roads,parking,places={},{},{}
    for e in root:
        t={a.get('k'):a.get('v') for a in e.findall('tag')}
        key=e.get('id')
        if e.tag=='node' and t.get('place') in ('suburb','neighbourhood','quarter'):
            places[key]=[t.get('name:en',t.get('name')),coords[key]]
        if e.tag!='way':continue
        ids=[n.get('ref') for n in e.findall('nd')]
        if 'highway' in t:
            roads[key]=dict(nodes=ids,**{k:t[k] for k in ('junction','name:en','name','service','layer','bridge') if k in t})
        if t.get('amenity')=='parking' and len(ids)>=4 and ids[0]==ids[-1]:
            if s.Polygon([local(*coords[n]) for n in ids]).intersects(TILE):
                parking[key]=[coords[n] for n in ids]
    dst=Path('annotation/supplement.json')
    dst.write_text(json.dumps(dict(source=URL,credit=snapshot['credit'],roads=roads,parking=parking,places=places),separators=(',',':')))

if __name__=='__main__':import_osm(sys.argv[1])
