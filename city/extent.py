"""Load and verify the archived reference before any classification."""
from .fetch import RAW,ET,Path,hashlib,json
import shapely as s
from geometry import local,UTM,X,Y,TILE
from annotation.layers import to_lonlat,CREDIT
from shapely.ops import transform
CFG=json.loads(Path('city/config.json').read_text())
def tags(e):return {v.get('k'):v.get('v') for v in e.findall('tag')}
def refs(e):return [int(n.get('ref')) for n in e.findall('nd')]
def verify():
    root=ET.parse(RAW/'full.xml')
    way=root.find('way')
    v=ET.parse(RAW/'14.xml').find('way')
    nodes={int(n.get('id')):n for n in root.findall('node')}
    assert way.get('id')==v.get('id')=='872858707' and v.get('version')=='14'
    assert refs(way)==refs(v) and tags(way)==tags(v) and way.get('version')=='14'
    assert max(n.get('timestamp') for n in nodes.values())<=v.get('timestamp')
    assert refs(way)[0]==refs(way)[-1] and tags(way)['place']=='city'
    coords=[(float(nodes[i].get('lon')),float(nodes[i].get('lat'))) for i in refs(way)]
    g=s.Polygon([local(*p) for p in coords])
    assert g.is_valid
    return g,dict(osm_way=872858707,version=14,timestamp=way.get('timestamp'),tags=tags(way),node_ids=refs(way),
        latest_node_edit=max(n.get('timestamp') for n in nodes.values()),bounds=s.Polygon(coords).bounds,
        area_km2=g.area/1e6,perimeter_km=g.length/1000,centroid_lonlat=to_lonlat(g.centroid.x,g.centroid.y),
        previous_overlap_km2=g.intersection(TILE).area/1e6)
def extent():
    poly,info=verify()
    if CFG['boundary']=='way/872858707':return poly,info
    if CFG['boundary']=='waterfront':return TILE,{'name':'Waterfront rectangle'}
    raise ValueError('Only verified boundaries are supported')
if __name__=='__main__':
    g,p=verify()
    boundary=dict(type='Feature',properties=p,geometry=s.geometry.mapping(transform(to_lonlat,g)))
    Path('data/boundaries/fujairah').mkdir(parents=True,exist_ok=True)
    Path('data/boundaries/fujairah/city.geojson').write_text(json.dumps(dict(type='FeatureCollection',credit=CREDIT,features=[boundary]),ensure_ascii=False))
    print({k:v for k,v in p.items() if k not in ['node_ids','tags']},g.bounds)
