"""Metric spatial analysis. Geometry is clipped before measurement and export."""
from collections import Counter,defaultdict
from itertools import combinations
import math
from shapely.ops import polygonize
from geometry import polygons,WIDTHS
from annotation.layers import linear
from .extent import *
from .prepare import load

def area_parts(g):
    return s.union_all(list(polygons(s.make_valid(g))))
def categories(t):
    if t.get('building','no')!='no':yield 'buildings'
    if t.get('amenity')=='parking':yield 'parking'
    if t.get('natural')=='water' or t.get('landuse') in ('reservoir','basin'):yield 'inland_water'

def network(layers,xy,arcs,excluded,settings,put,clip):
    # Work with original node IDs. A 2D crossing cannot create an edge.
    rejected=Counter()
    for n,connections in arcs.items():
        point=s.Point(xy[n])
        if n in excluded or len(connections)<3 or not clip.contains(point):continue
        if len(connections)>4:
            rejected['complex']+=1
            continue
        levels=set()
        for data in connections.values():
            for _,t in data:
                levels.add((t.get('layer','0'),t.get('bridge','no')!='no',t.get('tunnel','no')!='no'))
        if len(levels)>1:
            rejected['mixed_grade']+=1
            continue
        bearings=sorted(math.degrees(math.atan2(xy[j][1]-point.y,xy[j][0]-point.x))%360 for j in connections)
        gaps=[b-a for a,b in zip(bearings,bearings[1:]+[360+bearings[0]])]
        ids=sorted({w for data in connections.values() for w,_ in data})
        if len(gaps)==3:
            angles=sorted(min(g,360-g) for g in gaps)
            if not (angles[2]>=settings['straight_min'] and angles[0]>=settings['side_min'] and angles[1]<=settings['side_max']):
                rejected['other_three_arm']+=1
                continue
            category='t_junctions'
        else:
            if min(gaps)<20:
                rejected['ambiguous_four_arm']+=1
                continue
            category='four_way'
        put(category,point,node_id=n,way_ids=ids,bearings=[round(a,2) for a in bearings],source='inferred')
    if layers['parking']:
        shapes=[g for g,p in layers['parking']]
        idx=s.STRtree(shapes)
        for k in ['t_junctions','four_way']:
            for pt,p in layers[k]:
                j=int(idx.nearest(pt))
                dist=pt.distance(shapes[j])
                if dist<=max(settings['thresholds_m']):
                    area=layers['parking'][j][1]
                    roadside=dist>0 and any(t.get('highway')!='service' for data in arcs[p['node_id']].values() for _,t in data)
                    put('candidates',pt,**p,roadside=roadside,kind=k,parking_id=area['osm_id'],parking_type=area['osm_type'],
                        distance_m=dist,interpretation='Proximity screen only. No observed conflict.')
    return rejected

def analyse():
    clip,meta=extent()
    nodes,ways,rels=load()
    xy={i:local(x,y) for i,(v,t,x,y) in nodes.items()}
    layers={k:[] for k in 'boundary land water coastline inland_water roads buildings parking parking_nodes parking_aisles roundabouts mini_roundabouts t_junctions four_way signals crossings crossing_ways candidates places landmarks'.split()}
    def put(k,g,**p):
        if not g.is_empty:layers[k].append((g,p))
    put('boundary',clip,**meta)
    members=defaultdict(list)
    for ri,(v,t,ms) in rels.items():
        for typ,ident,role in ms:members[typ,ident].append(ri)
    def properties(typ,i,t,v):
        return dict(osm_type=typ,osm_id=i,version=v,tags=t,relation_ids=members.get((typ,i),[]),source='OSM')
    lines={i:s.LineString([xy[j] for j in ids]) for i,(v,t,ids) in ways.items() if len(ids)>1}
    coast=[]
    for i,(v,t,ids) in ways.items():
        if t.get('natural')!='coastline':continue
        coast.append(lines[i])
        g=s.union_all(list(linear(lines[i].intersection(clip))))
        put('coastline',g,**properties('way',i,t,v))
    # Fujairah's coast separates the west mainland from the Gulf to the east.
    box=s.box(*(s.envelope(clip).buffer(100).bounds))
    faces=list(polygonize(s.union_all([box.boundary,*coast])))
    mainland=[p for p in faces if p.covers(s.Point(box.bounds[0]+1,clip.centroid.y))]
    assert len(mainland)==1 and not mainland[0].covers(s.Point(box.bounds[2]-1,clip.centroid.y))
    land=area_parts(mainland[0].intersection(clip))
    skip=set()
    incomplete=[]
    for i,(v,t,ms) in rels.items():
        if t.get('type')!='multipolygon' or not list(categories(t)):continue
        if any(j not in lines for k,j,r in ms if k=='way'):
            incomplete.append(i);continue
        def rings(role):
            return s.union_all(list(polygonize([lines[j] for k,j,r in ms if k=='way' and (r or 'outer')==role])))
        outer=rings('outer')
        if outer.is_empty:
            incomplete.append(i);continue
        poly=area_parts(outer.difference(rings('inner')).intersection(clip))
        for cat in categories(t):
            put(cat,poly,**properties('relation',i,t,v),members=ms)
            skip.update((cat,j) for k,j,r in ms if k=='way' and r!='inner')
    arcs=defaultdict(lambda:defaultdict(list))
    circular=[]
    reserved=set()
    links=[]
    places=[]
    for i,(v,t,x,y) in nodes.items():
        pt=s.Point(xy[i])
        if t.get('place'):
            places.append([t.get('name:en') or t.get('name'),t['place'],clip.covers(pt),i])
        if not clip.covers(pt):continue
        p=properties('node',i,t,v)
        for cat,val in [('signals','traffic_signals'),('crossings','crossing'),('mini_roundabouts','mini_roundabout')]:
            if t.get('highway')==val:put(cat,pt,**p)
        if t.get('amenity')=='parking':put('parking_nodes',pt,**p)
        if t.get('place'):put('places',pt,**p)
        if t.get('highway')=='mini_roundabout':reserved.add(i)
    for i,(v,t,ids) in ways.items():
        if i not in lines:continue
        line=lines[i];p=properties('way',i,t,v)
        if len(ids)>=4 and ids[0]==ids[-1]:
            for cat in categories(t):
                if (cat,i) in skip:continue
                poly=area_parts(s.make_valid(s.Polygon(line.coords)).intersection(clip))
                put(cat,poly,**p)
            if t.get('place') in ['suburb','neighbourhood','quarter','town','locality','village'] and t.get('name'):
                area=s.make_valid(s.Polygon(line.coords))
                places.append([t.get('name:en',t['name']),t['place'],area.intersection(clip).area>0,i])
            if i in (535216190,195209154,195279485,315470866):
                pt=s.Polygon(line.coords).representative_point()
                if clip.contains(pt):put('landmarks',pt,**p)
        tag=t.get('highway','')
        if t.get('footway')=='crossing' or (tag=='path' and t.get('path')=='crossing'):
            put('crossing_ways',s.union_all(list(linear(line.intersection(clip)))),**p)
        if tag.removesuffix('_link') not in WIDTHS or t.get('area')=='yes':continue
        if t.get('junction')=='roundabout':
            circular.append((line,i))
            reserved.update(ids)
        for a,b in zip(ids,ids[1:]):
            if a==b or xy[a]==xy[b]:continue
            arcs[a][b].append((i,t));arcs[b][a].append((i,t))
        g=s.union_all(list(linear(line.intersection(clip))))
        if g.is_empty:continue
        p.update(highway=tag,node_ids=ids,length_m=g.length)
        put('roads',g,**p)
        if t.get('service')=='parking_aisle':put('parking_aisles',g,**p)
        links.append((i,ids,tag))
    for ring in polygonize(s.union_all([l for l,i in circular])):
        if clip.contains(ring.centroid):
            parts=[i for l,i in circular if l.intersection(ring.boundary).length>.01]
            put('roundabouts',ring.boundary.intersection(clip),way_ids=parts,source='OSM junction=roundabout')
    pools=s.union_all([g for g,p in layers['inland_water']])
    land=area_parts(land.difference(pools))
    put('land',land,source='Derived from OSM coastline and water areas')
    put('water',area_parts(clip.difference(land)),source='Study polygon minus land')
    rejected=network(layers,xy,arcs,reserved,CFG,put,clip)
    segments=Counter()
    for i,ids,tag in links:
        cuts=[0]+[j for j in range(1,len(ids)-1) if len(arcs[ids[j]])!=2]+[len(ids)-1]
        for a,b in zip(cuts,cuts[1:]):
            segments[tag]+=sum(1 for _ in linear(s.LineString([xy[j] for j in ids[a:b+1]]).intersection(clip)))
    counts={k:len(v) for k,v in layers.items()}
    table={}
    for g,p in layers['roads']:
        row=table.setdefault(p['highway'],dict(ways=0,km=0,segments=segments[p['highway']]))
        row['ways']+=1
        row['km']+=g.length/1000
    limits={str(d):sum(p['distance_m']<=d for _,p in layers['candidates']) for d in CFG['thresholds_m']}
    missing={k:sum(k not in p['tags'] for _,p in layers['roads']) for k in ['name','name:en','name:ar','lanes','maxspeed','oneway','width']}
    narrow={str(d):sum(p['distance_m']<=d and p['roadside'] for _,p in layers['candidates']) for d in CFG['thresholds_m']}
    result=dict(roadside=narrow,boundary={k:v for k,v in meta.items() if k not in ('node_ids','tags')},counts=counts,roads=table,
        total_km=sum(a['km'] for a in table.values()),segments=sum(segments.values()),thresholds=limits,excluded_nodes=rejected,
        road_missing=missing,building_missing={k:sum(k not in p['tags'] for g,p in layers['buildings']) for k in ['height','building:levels']},
        places=sorted(places,key=lambda a:str(a[0])),coast_km=sum(g.length for g,p in layers['coastline'])/1000,
        land_km2=land.area/1e6,water_km2=(clip.area-land.area)/1e6,incomplete_relations=incomplete,
        landmarks=[p['tags'].get('name:en') for g,p in layers['landmarks']])
    return layers,result
if __name__=='__main__':
    layers,stats=analyse()
    print(json.dumps(stats,indent=2))
