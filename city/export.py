"""Keep full OSM tag dictionaries and nulls in WGS84 output. Store table versions for auditing."""
from .analyse import *
import csv
import shutil
ROOT=Path('outputs')
STATS=ROOT/'statistics'
GEO=ROOT/'geojson'
def write_table(path,rows):
    with path.open('w',newline='',encoding='utf-8-sig') as f:
        csv.writer(f).writerows(rows)
def export(layers,stats):
    for d in [GEO,STATS,ROOT/'interactive',ROOT/'screenshots',ROOT/'maps',Path('data/annotations/fujairah')]:
        d.mkdir(parents=True,exist_ok=True)
    for key,items in layers.items():
        fs=[]
        rows=[]
        for g,p in items:
            ll=transform(to_lonlat,g)
            fs.append(dict(type='Feature',properties=p,geometry=s.geometry.mapping(ll)))
            x,y=to_lonlat(g.representative_point().x,g.representative_point().y)
            tags=p.get('tags',{})
            row={'point_lon':x,'point_lat':y,**{k:tags.get(k) for k in ['name','name:en','name:ar','ref','lanes','width','maxspeed','oneway','junction','building','building:levels','height','parking','service']},**p}
            rows.append({k:json.dumps(v,ensure_ascii=False) if isinstance(v,(dict,list)) else v for k,v in row.items()})
        (GEO/(key+'.geojson')).write_text(json.dumps(dict(type='FeatureCollection',name=key,credit=CREDIT,features=fs),ensure_ascii=False,separators=(',',':')))
        cols=list(dict.fromkeys(k for row in rows for k in row)) or ['osm_id']
        write_table(STATS/(key+'.csv'),[cols]+[[row.get(k) for k in cols] for row in rows])
    write_table(STATS/'place_check.csv',[['name','place','point_inside_or_area_intersects','osm_id']]+stats['places'])
    write_table(STATS/'road_classes.csv',[['class','ways','segments','length_km']]+[[k,r['ways'],r['segments'],r['km']] for k,r in sorted(stats['roads'].items())])
    write_table(STATS/'proximity.csv',[['metres','all_near_parking','roadside_subset']]+[[k,v,stats['roadside'][k]] for k,v in stats['thresholds'].items()])
    shutil.copyfile(GEO/'candidates.geojson','data/annotations/fujairah/candidates.geojson')
