"""Make a compact, attribution-preserving snapshot without contributor metadata."""
import json
import sys
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

URL = 'https://api.openstreetmap.org/api/0.6/map?bbox=56.345,25.115,56.37,25.14'
KEYS = 'building height building:levels highway width lanes natural tunnel area'.split()


def extract(raw):
    root = ET.fromstring(raw)
    nodes = {n.get('id'): (float(n.get('lon')), float(n.get('lat')))
             for n in root.findall('node')}
    ways = []
    for way in root.findall('way'):
        tags = {t.get('k'): t.get('v') for t in way.findall('tag') if t.get('k') in KEYS}
        if 'building' in tags or 'highway' in tags or tags.get('natural') == 'coastline':
            ways.append([int(way.get('id')), tags, [nodes[n.get('ref')] for n in way.findall('nd')]])
    if not any(t.get('natural') == 'coastline' for _, t, _ in ways):
        raise ValueError('Missing coastal geometry')
    return dict(source=URL, credit='© OpenStreetMap contributors, ODbL 1.0', ways=ways)


if __name__ == '__main__':
    raw = Path(sys.argv[1]).read_bytes() if len(sys.argv)>1 else urllib.request.urlopen(
        urllib.request.Request(URL, headers={'User-Agent':'UrbanFlow-AI/1.0 educational map extract'}), timeout=90).read()
    Path('data/fujairah.json').write_text(json.dumps(extract(raw), separators=(',', ':')))
