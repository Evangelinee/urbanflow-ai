"""Three demand levels on an expanded version of the mall pilot."""
import csv
import random
from collections import Counter
from statistics import mean
from pathlib import Path
import xml.etree.ElementTree as ET
from . import run

OUT=Path('outputs/traffic')
PATHS=dict(run.ROUTES, right_S=[822920003,814094777,986519186],
           right_E=[986519178,810250204,1396534138,1062321798],
           mall=run.ROUTES['surface_W'][:-1]+[502489879])
LEVELS={'Low':0.5,'Medium':1,'High':1.7}


def events(seed, factor):
    for name in PATHS:
        rng=random.Random(f'{seed}-{name}')
        rate={'tunnel':900,'surface':600,'F19':600,'right':120,'mall':90}[name.split('_')[0]]
        t=0
        while (t:=t+rng.expovariate(rate*factor/3600))<900:
            yield t,name


def sample(routes, level, seed):
    cars=ET.Element('routes')
    for name,path in routes.items():
        ET.SubElement(cars,'route',id=name,edges=' '.join(path))
    demand=sorted(events(seed, LEVELS[level]))
    for i,(t,name) in enumerate(demand):
        ET.SubElement(cars,'vehicle',id=f'{name}.{i}',route=name,depart=f'{t:.3f}',
                      departLane='best',departSpeed='max')
    run.write(cars,'cars.rou.xml')
    run.call('sumo','-c','mall.sumocfg','--seed',str(seed),'--fcd-output','positions.xml','--queue-output','queues.xml')
    assert not ET.parse(OUT/'collisions.xml').findall('collision')
    trips=ET.parse(OUT/'trips.xml').findall('tripinfo')
    assert {t.get('id') for t in trips}=={v.get('id') for v in cars.findall('vehicle')}
    heat=Counter()
    queues=[]
    frames=[]
    for _,step in ET.iterparse(OUT/'positions.xml'):
        if step.tag!='timestep': continue
        t=float(step.get('time'))
        vehicles=[(float(v.get('x')),float(v.get('y')),float(v.get('angle')),float(v.get('speed')),v.get('id')) for v in step]
        if t<900:
            stopped=[(int(x//5),int(y//5)) for x,y,a,s,i in vehicles if s<0.1]
            heat.update(stopped)
            queues.append(len(stopped))
        if seed==43 and level=='High' and 450<=t<=540:
            frames.append(vehicles)
        step.clear()
    assert len(queues)==1800
    metrics=[level,seed,len(trips),*[round(mean(float(v.get(k)) for v in trips),3)
              for k in ['waitingTime','timeLoss','departDelay']],round(mean(queues),3),max(queues)]
    print(metrics,flush=True)
    peak=max((float(l.get('queueing_length')) for _,l in ET.iterparse(OUT/'queues.xml') if l.tag=='lane'),default=0)
    metrics.append(peak)
    return metrics,heat,frames


def main():
    run.OUT=OUT
    routes=run.build(PATHS)
    (OUT/'mall.sumocfg').write_bytes(Path('outputs/pilot/mall.sumocfg').read_bytes())
    layers={}
    with (OUT/'comparison.csv').open('w',newline='') as f:
        writer=csv.writer(f)
        writer.writerow('level seed trips wait_s loss_s insertion_s mean_stopped peak_stopped peak_lane_queue_m'.split())
        for level in LEVELS:
            layers[level]=Counter()
            for seed in (17,29,43):
                row,h,frames=sample(routes,level,seed)
                writer.writerow(row)
                layers[level].update(h)
    import json
    (OUT/'visual.json').write_text(json.dumps([frames,{k:list(v.items()) for k,v in layers.items()}]))


if __name__=='__main__':
    main()
