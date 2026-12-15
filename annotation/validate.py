"""Run after generating the atlas. Validates files without network access."""
from pathlib import Path
import json
from PIL import Image
from shapely.geometry import shape
from .layers import OUT
from .atlas import names

def validate():
    counts=json.loads((OUT/'summary.json').read_text())['counts']
    for k,n in counts.items():
        d=json.loads((OUT/'geojson'/f'{k}.geojson').read_text())
        assert len(d['features'])==n
        for item in d['features']:
            g=shape(item['geometry'])
            assert g.is_valid,(k,item['properties'])
            a,b,c,e=g.bounds
            assert 56.3505<a<=c<56.3617 and 25.1245<b<=e<25.1365
    for name in names:
        with Image.open(OUT/(name+'.png')) as im:
            assert im.size==(2200,1580)
            im.verify()
    html=(OUT/'Fujairah_Interactive.html').read_text()
    assert '%%' not in html and 'data:image/png;base64,' in html and 'OpenStreetMap' in html
    print('Validated six PNG plates, ten GeoJSON layers and the offline HTML package.')

if __name__=='__main__':validate()
