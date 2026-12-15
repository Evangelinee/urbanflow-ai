import unittest
import tempfile
from pathlib import Path
from PIL import Image
import shapely as s
import geometry as g
import render
from extract import extract


class Pipeline(unittest.TestCase):
    def test_units(self):
        self.assertEqual(g.local(*g.CENTER),(0,0))
        lon,lat=g.CENTER
        self.assertAlmostEqual(g.local(lon+.001,lat)[0],101,delta=1)
        self.assertAlmostEqual(g.local(lon,lat+.001)[1],111,delta=1)

    def test_height_priority(self):
        self.assertEqual(g.height({'height':'15 m','building:levels':'8'}),(15,'height'))
        self.assertAlmostEqual(g.height({'height':'30 ft'})[0],9.144)
        self.assertEqual(g.height({'building:levels':'2'}),(6.4,'levels'))
        self.assertEqual(g.height({'height':'unknown','building':'hotel'}),(22,'type'))

    def test_coast_direction(self):
        line=s.LineString([(0,-640),(0,640)])
        self.assertTrue(g.land_from(line).contains(s.Point(-1,0)))
        self.assertFalse(g.land_from(s.reverse(line)).contains(s.Point(-1,0)))
        with self.assertRaises(ValueError):
            g.land_from(s.LineString([(0,-640),(0,5)]))

    def test_extract(self):
        raw=b'<osm><node id="1" lon="56" lat="25"/><way id="42"><nd ref="1"/><tag k="natural" v="coastline"/></way></osm>'
        self.assertEqual(extract(raw)['ways'][0][2],[(56.,25.)])
        with self.assertRaises(ValueError):
            extract(b'<osm/>')

    def test_snapshot(self):
        preview=g.build()
        full=g.build(False)
        self.assertGreater(sum(preview['stats'].values()),100)
        self.assertTrue(.4<preview['land_fraction']<.9)
        self.assertGreater(preview['road_m2'],10000)
        self.assertLess(len(preview['layers']['roads'][0]),len(full['layers']['roads'][0]))
        for verts,faces in preview['layers'].values():
            self.assertTrue(faces)
            self.assertTrue(all(0<=i<len(verts) for face in faces for i in face))

    def test_resume(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            Image.new('RGB',(480,270)).save(root/'0001.png')
            (root/'0002.png').write_bytes(b'partial')
            Image.new('RGB',(24,24)).save(root/'0003.png')
            self.assertEqual(render.missing(root,'preview'),list(range(2,61)))
            with self.assertRaises(SystemExit):
                render.run(root,'full',approved=True)

    def test_duration(self):
        self.assertEqual(list(render.SHOTS),[1,76,150])
        self.assertEqual(render.PROFILES['full'],([1920,1080],30,48))
        for mode in ('preview','full'):
            _,fps,_=render.PROFILES[mode]
            self.assertEqual(len(render.missing(Path('/nonexistent'),mode))/fps,5)

    def test_review_gate(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            folder=root/render.fingerprint()/'review'
            folder.mkdir(parents=True)
            for f in render.SHOTS:
                Image.new('RGB',(1920,1080)).save(folder/f'{f:04}.png')
            self.assertEqual(render.missing(folder,'review'),[])
            with self.assertRaises(SystemExit):
                render.run(root,'full',approved=False)

    def test_terrain(self):
        rows=Path('data/ridges.csv').read_text().splitlines()
        self.assertGreater(len(rows),100)
        self.assertEqual(len(set(len(row.split(',')) for row in rows)),1)
        self.assertGreater(max(int(v) for row in rows for v in row.split(',')),500)
