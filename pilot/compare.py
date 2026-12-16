from pilot.scenarios import PATHS,events,run,ET,Path,csv,mean
import shutil
ROOT=Path("outputs/film")

def main():
    ROOT.mkdir(exist_ok=True,parents=True)
    with (ROOT/'comparison.csv').open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow('cycle lanes seed completed wait loss finished900 collisions'.split())
        for cycle,lanes in [(90,2),(90,3),(60,2),(60,3),(72,2),(80,2)]:
            run.OUT=out=ROOT/f'{cycle}-{lanes}'
            routes=run.build(PATHS,lanes==3)
            net=ET.parse(out/'mall.net.xml')
            for tl in net.findall('tlLogic'):
                if tl.get('offset')!='0':tl.set('offset',str(cycle//2))
                for p,duration in zip(tl,[cycle//2-9,3,cycle//2+6]):
                    p.set('duration',str(duration))
            run.write(net.getroot(),'mall.net.xml')
            shutil.copy('outputs/pilot/mall.sumocfg',out)
            for seed in [17,29,59]:
                cars=ET.Element('routes')
                for name,path in routes.items():
                    ET.SubElement(cars,'route',id=name,edges=' '.join(path))
                demand=sorted(events(seed,1.7))
                for i,(t,name) in enumerate(demand):
                    ET.SubElement(cars,'vehicle',id=f'{name}.{i}',route=name,depart=f'{t:.3f}',departLane='best',departSpeed='max')
                run.write(cars,'cars.rou.xml')
                run.call('sumo','-c','mall.sumocfg','--seed',str(seed),*(['--fcd-output','trace.xml'] if seed==17 else []))
                trips=ET.parse(out/'trips.xml').findall('tripinfo')
                assert len(trips)==len(demand)
                row=[cycle,lanes,seed,len(trips),*[mean(float(t.get(k)) for t in trips) for k in ('waitingTime','timeLoss')],sum(float(t.get('arrival'))<=900 for t in trips),len(ET.parse(out/'collisions.xml').findall('collision'))]
                print(row,flush=True)
                w.writerow(row)
if __name__=='__main__':main()
