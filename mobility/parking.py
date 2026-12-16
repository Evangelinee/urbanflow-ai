"""Paired lane-obstruction experiments. All stop locations are hypothetical."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from statistics import mean
from tempfile import TemporaryDirectory
import csv
import shutil
import xml.etree.ElementTree as ET
from pilot import run
from pilot.scenarios import PATHS, LEVELS, events

ROOT=Path('outputs/parking')
EDGE='822920003_0'
SEEDS=(17,29,43,59,71,89)
# Distance upstream from the split (m), occupied seconds
CASES={'A':(0,0),'B':(60,12),'C':(60,6),'D':(15,12),'E':(120,12)}
FIELDS='level seed case setback_m seconds trips stops completed_900 wait_s approach_wait_s peak_queue_m hard_brakes short_ttc collision_flags'.split()


def exposure(file):
    brakes=conflicts=0
    braking=set()
    closing=set()
    for _,step in ET.iterparse(file):
        if step.tag!='timestep':
            continue
        lanes={}
        now=set()
        risk=set()
        for car in step:
            i=car.get('id')
            if float(car.get('acceleration'))<=-3:
                now.add(i)
            lanes.setdefault(car.get('lane'),[]).append((float(car.get('pos')),float(car.get('speed')),i))
        for lane in lanes.values():
            lane.sort()
            for (x,s,i),(y,v,j) in zip(lane,lane[1:]):
                # Default passenger length is five metres.
                if s>v and 0<=y-x-5<1.5*(s-v):
                    risk.add((i,j))
        brakes+=len(now-braking)
        conflicts+=len(risk-closing)
        braking,closing=now,risk
        step.clear()
    return brakes,conflicts


def sample(args):
    routes,level,seed,case=args
    gap,seconds=CASES[case]
    with TemporaryDirectory() as tmp:
        run.OUT=out=Path(tmp)
        shutil.copy(ROOT/'mall.net.xml',out)
        shutil.copy('outputs/pilot/mall.sumocfg',out)
        (out/'filter.txt').write_text(EDGE+'\n')
        lane=ET.parse(out/'mall.net.xml').find(f".//lane[@id='{EDGE}_0']")
        length=float(lane.get('length'))
        cars=ET.Element('routes')
        for name,path in routes.items():
            ET.SubElement(cars,'route',id=name,edges=' '.join(path))
        last=-100
        selected=set()
        demand=sorted(events(seed,LEVELS[level]))
        for i,(t,name) in enumerate(demand):
            ident=f'{name}.{i}'
            car=ET.SubElement(cars,'vehicle',id=ident,route=name,depart=f'{t:.3f}',
                              departLane='best',departSpeed='max')
            if name=='right_S' and t-last>=90:
                last=t
                selected.add(ident)
                if seconds:
                    ET.SubElement(car,'stop',lane=EDGE+'_0',endPos=str(length-gap),
                                  duration=str(seconds),parking='false')
        run.write(cars,'cars.rou.xml')
        run.call('sumo','-c','mall.sumocfg','--seed',str(seed),'--stop-output','stops.xml',
                 '--queue-output','queue.xml','--fcd-output','trace.xml',
                 '--fcd-output.filter-edges.input-file','filter.txt',
                 '--fcd-output.attributes','id,lane,pos,speed,acceleration')
        trips=ET.parse(out/'trips.xml').findall('tripinfo')
        assert len(trips)==len(demand)
        stops=ET.parse(out/'stops.xml').findall('stopinfo')
        assert len(stops)==(len(selected) if seconds else 0)
        approach=[t for t in trips if t.get('id').split('.')[0] in ('surface_E','right_S')
                  and t.get('id') not in selected]
        peak=max((float(l.get('queueing_length')) for _,l in ET.iterparse(out/'queue.xml')
                  if l.tag=='lane' and l.get('id').startswith(EDGE+'_')),default=0)
        return [level,seed,case,gap,seconds,len(trips),len(stops),
                sum(float(t.get('arrival'))<=900 for t in trips),
                *[round(mean(float(t.get('waitingTime')) for t in group),4) for group in (trips,approach)],
                peak,*exposure(out/'trace.xml'),len(ET.parse(out/'collisions.xml').findall('collision'))]


def main():
    ROOT.mkdir(parents=True,exist_ok=True)
    run.OUT=ROOT
    routes=run.build(PATHS)
    jobs=[(routes,l,s,c) for l in LEVELS for s in SEEDS for c in CASES]
    with ProcessPoolExecutor(4) as pool,(ROOT/'runs.csv').open('w',newline='') as file:
        writer=csv.writer(file)
        writer.writerow(FIELDS)
        for row in pool.map(sample,jobs):
            writer.writerow(row)
            file.flush()


if __name__=='__main__':
    main()
