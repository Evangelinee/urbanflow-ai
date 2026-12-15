"""All calculations here are in local metres. Blender receives triangles."""
import json
import re
from collections import Counter
from pathlib import Path
from pyproj import Transformer
import shapely as s
from shapely.ops import polygonize

CENTER = (56.3561, 25.1305)
UTM = Transformer.from_crs(4326, 32640, always_xy=True)
X, Y = UTM.transform(*CENTER)
TILE = s.box(-550, -640, 550, 640)
WIDTHS = dict(motorway=12, trunk=11, primary=10, secondary=9, tertiary=8,
              residential=6, living_street=5, service=4, unclassified=6, road=6)


def local(lon, lat):
    x, y = UTM.transform(lon, lat)
    return x-X, y-Y


def number(value):
    m = re.fullmatch(r'([0-9]+(?:\.\d+)?)\s*(m|ft|\x27)?', str(value).strip().lower())
    return float(m[1]) * (0.3048 if m[2] in ('ft', "'") else 1) if m else 0


def height(tags):
    h = number(tags.get('height'))
    if 1 <= h <= 400:
        return h, 'height'
    floors = number(tags.get('building:levels'))
    if 1 <= floors <= 100:
        return floors*3.2, 'levels'
    return {'apartments':16, 'hotel':22, 'commercial':12, 'warehouse':8,
            'garage':3, 'shed':3, 'mosque':10}.get(tags['building'], 6.4), 'type'


def polygons(g):
    if g.geom_type == 'Polygon' and g.area > .01:
        yield s.orient_polygons(g)
    for part in getattr(g, 'geoms', []):
        yield from polygons(part)


def land_from(coast):
    # OSM directed coastline has land on its left. Probe each cut edge.
    faces = list(polygonize(s.union_all([TILE.boundary, coast])))
    if len(faces)<2:
        raise ValueError('Coastline does not partition the tile')
    land = []
    for face in faces:
        edge = face.boundary.intersection(coast)
        if edge.length < .01:
            continue
        p = max(s.get_parts(edge), key=lambda g:g.length).interpolate(.5, normalized=True)
        line = min(s.get_parts(coast), key=lambda g:g.distance(p))
        d = line.project(p)
        a, b = line.interpolate(max(0,d-.01)), line.interpolate(d+.01)
        if face.contains(s.Point(p.x-(b.y-a.y), p.y+(b.x-a.x))):
            land.append(face)
    result = s.union_all(land)
    if not 0 < result.area < TILE.area:
        raise ValueError('Check coastline direction or gaps')
    return result


def build(preview=True):
    ways = json.loads(Path('data/fujairah.json').read_text())['ways']
    buildings, roads, shores = [], [], []
    stats = Counter()
    lines=[]
    for wid, t, points in ways:
        xy = [local(*p) for p in points]
        if len(xy)<2:
            continue
        if t.get('natural') == 'coastline':
            shores.append(s.LineString(xy).intersection(TILE))
        if t.get('building','no') != 'no' and len(xy)>=4 and xy[0]==xy[-1]:
            h, src = height(t)
            for poly in polygons(s.make_valid(s.Polygon(xy)).intersection(TILE)):
                if poly.area < (22 if preview else 4):
                    continue
                buildings.append((poly.simplify(.65 if preview else .08),h,wid,src))
                stats[src]+=1
        kind = t.get('highway','').removesuffix('_link')
        if kind in WIDTHS and t.get('area')!='yes' and t.get('tunnel')!='yes':
            w = number(t.get('width')) or number(t.get('lanes'))*3.25 or WIDTHS[kind]
            w=min(30,max(2,w))
            lanes=int(number(t.get("lanes"))) or (2 if w>=7 else 1)
            lines.append((s.LineString(xy),w,lanes,w>=7))
            roads.append(s.LineString(xy).buffer(min(30,max(2,w))/2,quad_segs=3))
    coast = s.union_all(shores)
    land = land_from(coast)
    street = s.union_all(roads).intersection(land).simplify(.45 if preview else .1)
    if not buildings or street.area<=0 or not land.contains(s.Point(-500,0)):
        raise ValueError('Invalid features or reversed coast')
    layers = {}

    def mesh(name, geom, top, base=None):
        verts, faces = layers.setdefault(name, [[],[]])
        for poly in polygons(geom):
            for tri in s.get_parts(s.constrained_delaunay_triangles(poly)):
                i = len(verts)
                verts.extend((x,y,top) for x,y in s.orient_polygons(tri).exterior.coords[:-1])
                faces.append([i,i+1,i+2])
            if base is None:
                continue
            for ring in [poly.exterior,*poly.interiors]:
                for (x,y),(u,v) in zip(ring.coords,ring.coords[1:]):
                    i = len(verts)
                    verts.extend([(x,y,base),(u,v,base),(u,v,top),(x,y,top)])
                    faces.append([i,i+1,i+2,i+3])
    mesh('plinth',TILE,-6,-65)
    mesh('gold',TILE.buffer(.25,join_style=2),-10,-13)
    mesh('water',TILE,-2)
    mesh('ground',land,0,-5)
    mesh('surf',coast.buffer(1.8).intersection(TILE),.04)
    mesh('roads',street,.12)
    towers = []
    for poly,h,wid,src in buildings:
        mesh('stone'+str(wid%3),poly,h,0)
        if h>=12 and poly.area>100:
            p=poly.representative_point()
            towers.append([p.x,p.y,h])
    from detail import dress
    props=dress(layers,mesh,buildings,street,land,lines)
    return dict(props=props,layers=layers,towers=towers,stats=dict(stats),road_m2=round(street.area),
                land_fraction=round(land.area/TILE.area,4),origin=[X,Y])
