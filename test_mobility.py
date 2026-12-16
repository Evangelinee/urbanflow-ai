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
