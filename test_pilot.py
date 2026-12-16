import unittest
from city.prepare import load
from pilot.run import ROUTES, demand


class PilotTests(unittest.TestCase):
    def test_demand(self):
        events=demand(ROUTES,17)
        self.assertEqual(events,demand(ROUTES,17))
        self.assertNotEqual(events,demand(ROUTES,29))
        self.assertEqual({name for _,name in events},set(ROUTES))
        self.assertTrue(all(0 <= t < 900 for t,_ in events))

    def test_grade_and_restrictions(self):
        _,ways,relations=load()
        tunnel=set()
        surface=set()
        for name,path in ROUTES.items():
            target=tunnel if name.startswith('tunnel') else surface
            for w in path:
                target.update(ways[w][2])
            if target is tunnel:
                self.assertEqual(ways[path[1]][1]['tunnel'],'yes')
            for u,v in zip(path,path[1:]):
                via=ways[u][2][-1]
                self.assertEqual(via,ways[v][2][0])
                for _,tags,members in relations.values():
                    if tags.get('type')!='restriction':
                        continue
                    if ['way',u,'from'] in members and ['node',via,'via'] in members:
                        self.assertEqual(['way',v,'to'] in members,tags['restriction'].startswith('only_'))
        # The bypass and surface routes share the outer split and merge nodes.
        self.assertEqual(tunnel & surface,{7014133860,7014133861,4929607838,9956678671})

    def test_scenarios(self):
        from pilot.scenarios import PATHS, LEVELS, events
        self.assertEqual(len(PATHS),9)
        sizes=[len(list(events(17,f))) for f in LEVELS.values()]
        self.assertTrue(sizes[0]<sizes[1]<sizes[2])
        self.assertEqual(list(events(17,1)),list(events(17,1)))
        _,ways,relations=load()
        for path in PATHS.values():
            for a,b in zip(path,path[1:]):
                via=ways[a][2][-1]
                self.assertEqual(via,ways[b][2][0])
                for _,tags,members in relations.values():
                    if tags.get('type')=='restriction' and ['way',a,'from'] in members and ['node',via,'via'] in members:
                        self.assertEqual(['way',b,'to'] in members,tags['restriction'].startswith('only_'))
