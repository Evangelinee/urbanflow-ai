import unittest
from city.network import directions, edges


class NetworkTests(unittest.TestCase):
    def test_rules(self):
        road = dict(highway='residential')
        self.assertEqual(directions(road), (1, -1))
        self.assertEqual(directions(dict(road, oneway='-1')), (-1,))
        self.assertEqual(directions(dict(road, junction='roundabout')), (1,))
        self.assertEqual(directions(dict(road, access='private')), ())
        self.assertEqual(directions(dict(road, access='private', motorcar='yes')), (1, -1))

    def test_snapshot(self):
        rows = list(edges())
        self.assertEqual(len(rows), 35658)
        self.assertEqual(len({i for r in rows for i in r[2:4]}), 21708)
        self.assertTrue(all(r[2] != r[3] and r[-1] > 0 for r in rows))
