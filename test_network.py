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


class TurnTests(unittest.TestCase):
    def test_via_way_depends_on_entry(self):
        from city.audit import compile_rules, transitions
        rows = [(10,'a',1,2,5),(20,'b',2,3,5),(30,'c',3,4,5),(40,'d',5,2,5)]
        rel = {1:(1,dict(type='restriction',restriction='no_u_turn'),
                  [('way',10,'from'),('way',20,'via'),('way',30,'to')])}
        graph = transitions(rows,*compile_rules(rows,rel)[:3])
        self.assertEqual(list(graph[(0,())]), [(1,(2,))])
        self.assertFalse(graph[(1,(2,))])
        self.assertIn((1,()),graph[(3,())])
        self.assertIn((2,()),graph[(1,())])

    def test_only_and_no(self):
        from city.audit import compile_rules, transitions
        rows = [(10,'a',1,2,5),(20,'b',2,3,5),(30,'c',2,4,5)]
        for rule, expected in [('only_straight_on',2), ('no_right_turn',1)]:
            rel = {1:(1,dict(type='restriction',restriction=rule),
                      [('way',10,'from'),('node',2,'via'),('way',30,'to')])}
            graph = transitions(rows,*compile_rules(rows,rel)[:3])
            self.assertEqual(list(graph[(0,())]),[(expected,())])
