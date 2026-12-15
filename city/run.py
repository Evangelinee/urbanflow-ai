"""Run the selected atlas without changing either historical pipeline."""
import time,resource,datetime
from .dashboard import dashboard
from .plates import plates
from .reference import reference
from .export import *
def main():
    if CFG['boundary']=='waterfront':
        from annotation.atlas import main as previous
        return previous()
    t=time.perf_counter()
    layers,stats=analyse()
    stats['analysis_s']=round(time.perf_counter()-t,2)
    export(layers,stats)
    reference()
    dashboard(layers,stats)
    plates(layers,stats)
    stats.update(total_s=round(time.perf_counter()-t,2),peak_linux_mib=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,1),
                 completed_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),credit=CREDIT)
    (STATS/'summary.json').write_text(json.dumps(stats,indent=2,ensure_ascii=False))
    print(stats['counts'],stats['roadside'],stats['total_s'],stats['peak_linux_mib'])
if __name__=='__main__':main()
