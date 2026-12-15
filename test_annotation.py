import unittest
import shapely as s
from annotation.layers import build,TILE

class AnnotationChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.layers,cls.summary=build()

    def test_coverage(self):
        land,water=[self.layers[k][0][0] for k in ('land','water')]
        self.assertAlmostEqual(land.area+water.area,1408000)
        self.assertEqual(land.intersection(water).area,0)
        for items in self.layers.values():
            for g,p in items:
                self.assertTrue(g.is_valid and TILE.buffer(.0001).covers(g))

    def test_roads(self):
        self.assertEqual(sum(self.summary['road_ways'].values()),197)
        self.assertEqual(sum(self.summary['surface_ways'].values()),199)
        self.assertEqual(self.summary['road_ways']['primary'],0)
        self.assertEqual(self.summary['road_ways']['trunk'],29)

    def test_footprints_and_parking(self):
        self.assertEqual(len(self.layers['buildings']),194)
        self.assertEqual(len(self.layers['parking']),9)
        self.assertTrue(all(p['amenity']=='parking' and g.area>0 for g,p in self.layers['parking']))

    def test_junctions(self):
        self.assertEqual(sorted(len(p['osm_ways']) for g,p in self.layers['roundabouts']),[1,8])
        self.assertEqual(len(self.layers['t_junctions']),131)
        for g,p in self.layers['t_junctions']:
            a,b,c=p['angles_deg']
            self.assertTrue(a>=55 and b<=125 and c>=150)

    def test_screening(self):
        expected={v['osm_node'] for node,v in self.layers['t_junctions']
                  if any(g.distance(node)<=25 for g,p in self.layers['parking'])}
        actual={p['osm_node'] for g,p in self.layers['candidates']}
        self.assertEqual(expected,actual)
        self.assertEqual(len(actual),36)
