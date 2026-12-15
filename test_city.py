import unittest
from city.analyse import analyse,verify,TILE,s
class CityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.layers,cls.stats=analyse()
    def test_reference(self):
        g,p=verify()
        self.assertEqual(len(p['node_ids']),229)
        self.assertAlmostEqual(g.area/1e6,65.053628,places=5)
        self.assertLess(g.intersection(TILE).area,TILE.area)
        self.assertEqual(len(self.layers['landmarks']),4)
    def test_clipping(self):
        clip=verify()[0].buffer(.001)
        s.prepare(clip)
        for key,items in self.layers.items():
            for g,p in items:self.assertTrue(g.is_valid and clip.covers(g),key)
        self.assertAlmostEqual(self.stats['water_km2']+self.stats['land_km2'],verify()[0].area/1e6)
    def test_network(self):
        self.assertEqual(len({p['osm_id'] for g,p in self.layers['roads']}),3951)
        self.assertEqual(self.stats['segments'],8584)
        self.assertAlmostEqual(self.stats['total_km'],639.824,places=3)
        self.assertEqual(len(self.layers['roundabouts']),44)
        for k,num in [('t_junctions',3),('four_way',4)]:
            for g,p in self.layers[k]:self.assertEqual(len(p['bearings']),num)
    def test_proximity(self):
        self.assertEqual(list(self.stats['roadside'].values()),[147,312,485])
        self.assertEqual(list(self.stats['thresholds'].values()),[606,832,1090])
        shapes=s.STRtree([g for g,p in self.layers['parking']])
        for pt,p in self.layers['candidates']:
            self.assertAlmostEqual(pt.distance(shapes.geometries[shapes.nearest(pt)]),p['distance_m'])
            if p['roadside']:self.assertGreater(p['distance_m'],0)
