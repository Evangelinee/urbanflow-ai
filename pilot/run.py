"""Fujairah Mall straight-through SUMO experiment. Run from repository root."""
from pathlib import Path
from collections import Counter
from statistics import mean
import csv
import random
import shutil
import site
import subprocess
import xml.etree.ElementTree as ET
from city.prepare import load
from city.network import edges, local

OUT = Path('outputs/pilot')
ROUTES = {
    'tunnel_E':[847434393,750099573,750099571],
    'tunnel_W':[847434392,750099570,1285893594],
    'surface_E':[822920003,810250206,1062321802,1300537342,1062321798],
    'surface_W':[822920002,813851260,1062557044,1062322543,1411450487,986519182],
    'F19_N':[986519178,1288056855,1288056857,1062321803],
    'F19_S':[195318970,1288056856,986519181,986519186],
}


def call(name, *args):
    exe = shutil.which(name) or Path(site.USER_BASE)/'bin'/name
    subprocess.run([exe,*args],cwd=OUT,check=True)


def write(root, name):
    ET.indent(root)
    ET.ElementTree(root).write(OUT/name, encoding='utf-8')


def build(paths=ROUTES, extra_lane=False):
    OUT.mkdir(parents=True,exist_ok=True)
    nodes, ways, rels = load()
    allowed = {(w,a,b) for w,_,a,b,*_ in edges()}
    counts = Counter(j for w in {i for p in paths.values() for i in p} for j in ways[w][2])
    points = ET.Element('nodes')
    roads = ET.Element('edges')
    links = ET.Element('connections')
    signals = {}
    routes = {}
    seen, turns = set(), set()
    for name,path in paths.items():
        route = routes[name] = []
        prev = None
        for w in path:
            _, tags, ids = ways[w]
            assert prev is None or prev==ids[0]
            prev = ids[-1]
            cuts = []
            for k,j in enumerate(ids):
                light = nodes[j][1].get('highway')=='traffic_signals'
                if light or counts[j]>1 or k in (0,len(ids)-1):
                    cuts.append(k)
                    if light:
                        signals.setdefault(str(j), name)
            for a,b in zip(cuts,cuts[1:]):
                assert all((w,u,v) in allowed for u,v in zip(ids[a:b],ids[a+1:b+1]))
                eid = f'{w}_{a}'
                route.append(eid)
                if eid in seen: continue
                seen.add(eid)
                shape = ' '.join('%f,%f'%local(*nodes[j][2:]) for j in ids[a:b+1])
                ET.SubElement(roads,'edge',id=eid,to=str(ids[b]),shape=shape,
                              spreadType="center" if w==810250206 and "right_S" in paths else "right",
                              numLanes="3" if extra_lane and w==810250206 else tags.get('lanes','1'),speed=str(float(tags.get('maxspeed',20 if tags['highway']=='service' else 80 if name.startswith('tunnel') else 50))/3.6),
                              **{'from':str(ids[a])})
        for u,v in zip(route,route[1:]):
            if (u,v) in turns: continue
            turns.add((u,v))
            ET.SubElement(links,'connection',to=v,**{'from':u})
    if "mall" in routes:
        # End the mall trip before SUMO can infer an unmodelled exit.
        ET.SubElement(links,"delete",**{"from":routes["mall"][-1],"to":"195318970_13"})
    assert len(signals)==4
    for j in sorted({e.get(key) for e in roads for key in ('from','to')}):
        x,y=local(*nodes[int(j)][2:])
        ET.SubElement(points,'node',id=j,x=str(x),y=str(y),
                      type='traffic_light' if j in signals else 'priority')
    for root,file in [(points,'nodes.xml'),(roads,'edges.xml'),(links,'links.xml')]:
        write(root,file)
    call('netconvert','-n','nodes.xml','-e','edges.xml','-x','links.xml',
         '--no-turnarounds','--offset.disable-normalization','-o','mall.net.xml')
    net=ET.parse(OUT/'mall.net.xml').getroot()
    assert {t.get('id') for t in net.findall('tlLogic')}==set(signals)
    actual={(c.get('from'),c.get('to')) for c in net.findall('connection') if not c.get('from').startswith(':')}
    assert actual=={(c.get('from'),c.get('to')) for c in links.findall('connection')}
    for tl in net.findall('tlLogic'):
        size=len(tl.find('phase').get('state'))
        tl[:]=[]
        tl.set('offset','45' if signals[tl.get('id')].startswith('F19') else '0')
        for seconds,state in [(36,'G'),(3,'y'),(51,'r')]:
            ET.SubElement(tl,'phase',duration=str(seconds),state=state*size)
    write(net,'mall.net.xml')
    return routes


def demand(routes, seed):
    rng=random.Random(seed)
    events=[]
    for name in routes:
        rate=900 if name.startswith('tunnel') else 600
        t=0
        while (t:=t+rng.expovariate(rate/3600))<900:
            events.append((t,name))
    return sorted(events)


def simulate(routes, seed, mode):
    root=ET.Element('routes')
    for name,path in routes.items():
        ET.SubElement(root,'route',id=name,edges=' '.join(path))
    events=demand(routes,seed)
    for i,(t,name) in enumerate(events):
        ET.SubElement(root,'vehicle',id=f'{name}.{i}',depart=f'{t:.3f}',route=name,
                      departLane='best',departSpeed='max')
    write(root,'cars.rou.xml')
    cfg=ET.Element('configuration')
    for key,val in [('net-file','mall.net.xml'),('route-files','cars.rou.xml'),
                    ('seed',str(seed)),('step-length','0.5'),('end','1800'),
                    ('time-to-teleport','-1'),('collision.action','warn'),
                    ('collision.check-junctions','true'),('no-step-log','true'),
                    ('tripinfo-output','trips.xml'),('collision-output','collisions.xml')]:
        ET.SubElement(cfg,key,value=val)
    write(cfg,'mall.sumocfg')
    call('sumo','-c','mall.sumocfg')
    trips=ET.parse(OUT/'trips.xml').findall('tripinfo')
    assert not ET.parse(OUT/'collisions.xml').findall('collision')
    assert {t.get('id') for t in trips}=={v.get('id') for v in root.findall('vehicle')}
    for name in routes:
        group=[t for t in trips if t.get('id').split('.')[0]==name]
        yield [mode,seed,name,len(group),*[round(mean(float(t.get(k)) for t in group),3)
              for k in ('duration','waitingTime','timeLoss','departDelay')]]


def main():
    routes=build()
    results=[]
    for seed in (17,29,43):
        results.extend(simulate(routes,seed,'baseline'))
    with (OUT/'results.csv').open('w',newline='') as f:
        writer=csv.writer(f)
        writer.writerow('scenario seed route completed duration_s waiting_s loss_s insertion_delay_s'.split())
        writer.writerows(results)
    from .chart import draw
    draw(results,OUT/"waiting.png")
    print(sum(row[3] for row in results),'completed')


if __name__=='__main__':
    main()
