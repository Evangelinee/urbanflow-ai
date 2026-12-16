"""Post-export integrity and extent checks."""
from .export import *
from PIL import Image
def validate():
    stats=json.loads((STATS/'summary.json').read_text())
    for key,count in stats['counts'].items():
        fc=json.loads((GEO/f'{key}.geojson').read_text())
        assert count==len(fc['features'])
        with (STATS/f'{key}.csv').open(encoding='utf-8-sig') as f:assert len(list(csv.reader(f)))==count+1
        for feature in fc['features']:
            g=s.geometry.shape(feature['geometry'])
            assert g.is_valid and not g.is_empty,(key,feature['properties'].get('osm_id'))
            a,b,c,d=g.bounds
            assert 56.2775<a<=c<56.378 and 25.0992<b<=d<25.1991
    for folder,count in [('maps',10),('screenshots',5)]:
        paths=list((ROOT/folder).glob('*.png'))
        assert len(paths)==count
        for f in paths:
            with Image.open(f) as im:
                assert (im.size==(1080,1350) if folder=='screenshots' else im.width>=1920 and im.height>=1080)
                im.verify()
    assert 'data:image/png;base64,' in (ROOT/'interactive/Fujairah_City.html').read_text()
    print('Validated 15 maps, 20 GeoJSON/CSV pairs and embedded basemap')
if __name__=='__main__':validate()
