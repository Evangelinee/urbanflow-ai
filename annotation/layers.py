"""Generate the annotation layers from the project's unchanged study rectangle."""
from collections import Counter,defaultdict
from itertools import combinations
from pathlib import Path
import json,math
import shapely as s
from shapely.ops import transform,polygonize
from geometry import TILE,X,Y,UTM,WIDTHS,local,number,land_from,polygons,height

OUT=Path('output/annotation')
CREDIT='© OpenStreetMap contributors · ODbL 1.0 · https://www.openstreetmap.org/copyright'

def to_lonlat(x,y,z=None):
    return UTM.transform(X+x,Y+y,direction='INVERSE')

def linear(g):
    if g.geom_type=='LineString' and g.length>0: yield g
    for part in getattr(g,'geoms',[]):yield from linear(part)

def build():
    base=json.loads(Path('data/fujairah.json').read_text())
    extra=json.loads(Path('annotation/supplement.json').read_text())
    layers={k:[] for k in ('boundary','land','water','coastline','buildings','roads','parking','roundabouts','t_junctions','candidates')}
    def add(layer,g,**p):
        if not g.is_empty:
            assert g.is_valid,(layer,p)
            layers[layer].append((g,p))
    add('boundary',TILE,source='Project crop',area_m2=TILE.area)
    ways=[(str(w),t,[local(*p) for p in pts]) for w,t,pts in base['ways']]
    for w,t,xy in ways:
        if t.get('natural')=='coastline':
            for g in linear(s.LineString(xy).intersection(TILE)):
                add('coastline',g,osm_way=w)
    coast=s.union_all([g for g,p in layers['coastline']])
    land=land_from(coast)
    add('land',land,source='OSM coastline and tile boundary')
    add('water',TILE.difference(land),source='OSM coastline and tile boundary')
    for wid,pts in extra['parking'].items():
        g=s.make_valid(s.Polygon([local(*p) for p in pts])).intersection(TILE)
        add('parking',s.union_all(list(polygons(g))),osm_way=wid,amenity='parking',area_m2=round(g.area,1))
    adj=defaultdict(set)
    points={}
    way_ids=defaultdict(set)
    rings=[]
    ring_nodes=set()
    surfaces=Counter()
    for w,t,xy in ways:
        if t.get('building','no')!='no' and len(xy)>=4 and xy[0]==xy[-1]:
            for g in polygons(s.make_valid(s.Polygon(xy)).intersection(TILE)):
                h,source=height(t)
                add('buildings',g,osm_way=w,building=t['building'],area_m2=round(g.area,2),
                    height_model_m=round(h,2),height_source=source,preview=g.area>=22)
        tag=t.get('highway','')
        kind=tag.removesuffix('_link')
        if kind not in WIDTHS or t.get('area')=='yes' or t.get('tunnel')=='yes' or len(xy)<2:continue
        meta=extra['roads'][w]
        ids=meta['nodes']
        assert len(ids)==len(xy)
        line=s.LineString(xy)
        width=min(30,max(2,number(t.get('width')) or number(t.get('lanes'))*3.25 or WIDTHS[kind]))
        if line.buffer(width/2,quad_segs=3).intersection(land).area>0:surfaces[tag]+=1
        for n,pt in zip(ids,xy):
            points[n]=pt
            way_ids[n].add(w)
        for a,b in zip(ids,ids[1:]):
            if a!=b and points[a]!=points[b]:
                adj[a].add(b)
                adj[b].add(a)
        if meta.get('junction')=='roundabout':
            rings.append((line,w))
            ring_nodes.update(ids)
        clipped=s.union_all(list(linear(line.intersection(TILE))))
        if not clipped.is_empty:
            add('roads',clipped,osm_way=w,highway=tag,name=meta.get('name:en') or meta.get('name'),
                length_m=round(clipped.length,2),junction=meta.get('junction'))
    for ring in polygonize(s.union_all([g for g,w in rings])):
        if TILE.covers(ring.centroid):
            members=[w for g,w in rings if ring.boundary.intersection(g).length>.01]
            add('roundabouts',ring.boundary.intersection(TILE),osm_ways=members,
                method='Closed ring assembled from junction=roundabout ways')
    # A three-arm shared node must have two approximately straight arms and a transverse arm.
    for n,arms in sorted(adj.items()):
        p=s.Point(points[n])
        if n in ring_nodes or len(arms)!=3 or not TILE.contains(p):continue
        bearings=[math.degrees(math.atan2(points[a][1]-p.y,points[a][0]-p.x)) for a in arms]
        angles=sorted(abs((a-b+180)%360-180) for a,b in combinations(bearings,2))
        if angles[2]>=150 and angles[0]>=55 and angles[1]<=125:
            add('t_junctions',p,osm_node=n,osm_ways=sorted(way_ids[n]),angles_deg=[round(a,2) for a in angles],
                method='Three distinct neighbours, opposite >=150°, side angles 55–125°')
    # Review only. Distances are from a junction node to the nearest parking polygon.
    for p,attr in layers['t_junctions']:
        distances=[(g.distance(p),v['osm_way']) for g,v in layers['parking']]
        if not distances:continue
        d,w=min(distances)
        if d<=25:
            add('candidates',p,osm_node=attr['osm_node'],parking_way=w,distance_m=round(d,2),
                status='Review only. No incident or parking violation inferred.',method='T node within 25 m of parking polygon')
    places={name:round(TILE.distance(s.Point(local(*pt)))) for name,pt in extra['places'].values()}
    summary=dict(counts={k:len(v) for k,v in layers.items()},road_ways=Counter(p['highway'] for g,p in layers['roads']),
        surface_ways=surfaces,preview_buildings=sum(p['preview'] for g,p in layers['buildings']),
        land_m2=round(land.area),water_m2=round(TILE.area-land.area),coast_m=round(coast.length),
        place_label_distance_to_tile_m=places,road_names=sorted({p['name'] for g,p in layers['roads'] if p['name']}))
    return layers,summary

def export(layers,summary):
    folder=OUT/'geojson'
    folder.mkdir(parents=True,exist_ok=True)
    for key,items in layers.items():
        features=[dict(type='Feature',properties=p,geometry=s.geometry.mapping(transform(to_lonlat,g))) for g,p in items]
        (folder/(key+'.geojson')).write_text(json.dumps(dict(type='FeatureCollection',name=key,credit=CREDIT,features=features),ensure_ascii=False))
    (OUT/'summary.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False))

if __name__=='__main__':
    layers,summary=build()
    export(layers,summary)
    print(summary)
