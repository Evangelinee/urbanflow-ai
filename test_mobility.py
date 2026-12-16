import csv
import unittest
from mobility.parking import ROOT, CASES, SEEDS, LEVELS


class ParkingTests(unittest.TestCase):
    def test_pairs(self):
        with (ROOT/'runs.csv').open() as f:
            rows=list(csv.DictReader(f))
        self.assertEqual(len(rows),90)
        for seed in SEEDS:
            for level in LEVELS:
                group=[r for r in rows if int(r['seed'])==seed and r['level']==level]
                self.assertEqual({r['case'] for r in group},set(CASES))
                self.assertEqual(len({r['trips'] for r in group}),1)
                self.assertEqual(len({r['stops'] for r in group if r['case']!='A'}),1)
                for r in group:
                    self.assertEqual(int(r['stops'])==0,r['case']=='A')
                    self.assertLessEqual(int(r['completed_900']),int(r['trips']))


class ModelTests(unittest.TestCase):
    def test_exclusions(self):
        from mobility.model import dataset
        rows=dataset()
        self.assertEqual(len(rows),80)
        self.assertFalse(any((r['level'],r['seed']) in [('Medium','89'),('High','43')] for r in rows))

    def test_policy(self):
        from mobility.model import permitted,POLICY
        self.assertEqual([c for c in CASES if permitted(c,POLICY)],['B','E'])
        self.assertFalse(any(permitted(c,dict(POLICY,minimum_setback_m=150)) for c in CASES))

    def test_reload(self):
        from mobility.model import predict,np,json
        params=[np.array(p) for p in json.loads((ROOT/'weights.json').read_text())]
        y=predict(np.array([[1,.5,1]]),params)
        self.assertEqual(y.shape,(1,4))
        self.assertTrue(np.isfinite(y).all() and (y>=0).all())
