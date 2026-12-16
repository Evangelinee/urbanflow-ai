"""Weighted multi-output neural regression and finite policy search."""
from pathlib import Path
import csv
import json
import numpy as np
from .parking import LEVELS, ROOT, SEEDS, CASES

POLICY=json.loads(Path(__file__).with_name('policy.json').read_text())
KEYS=list(POLICY['weights'])


def dataset():
    with (ROOT/'runs.csv').open() as file:
        rows=list(csv.DictReader(file))
    bad={(r['seed'],r['level']) for r in rows if int(r['collision_flags'])}
    return [r for r in rows if (r['seed'],r['level']) not in bad]


def train(x,y,weights):
    rng=np.random.default_rng(42)
    params=[]
    for a,b in [(3,16),(16,8),(8,4)]:
        params.extend([rng.normal(size=(a,b))/np.sqrt(a),np.zeros(b)])
    m=[np.zeros_like(p) for p in params]
    v=[p.copy() for p in m]
    for step in range(1,601):
        w,b,u,c,z,d=params
        h=np.tanh(x@w+b)
        k=np.tanh(h@u+c)
        dy=2*(k@z+d-y)*weights/len(x)
        dk=(dy@z.T)*(1-k*k)
        dh=(dk@u.T)*(1-h*h)
        grads=[x.T@dh,dh.sum(0),h.T@dk,dk.sum(0),k.T@dy,dy.sum(0)]
        for j,g in enumerate(grads):
            m[j]=.9*m[j]+.1*g
            v[j]=.999*v[j]+.001*g*g
            params[j]-=.01*m[j]/(1-.9**step)/(np.sqrt(v[j]/(1-.999**step))+1e-8)
    return params


def predict(x,params):
    w,b,u,c,z,d=params
    return np.maximum(0,np.tanh(np.tanh(x@w+b)@u+c)@z+d)


def permitted(case,policy):
    gap,seconds=CASES[case]
    return case!='A' and gap>=policy['minimum_setback_m'] and seconds==policy['required_occupancy_s']


def main():
    rows=dataset()
    weights=np.array([POLICY['weights'][k] for k in KEYS])
    scales=np.array([POLICY['scales'][k] for k in KEYS])
    assert np.all(weights>=0) and np.isclose(weights.sum(),1) and np.all(scales>0)
    x=np.array([[LEVELS[r['level']],float(r['setback_m'])/120,float(r['seconds'])/12] for r in rows])
    y=np.array([[float(r[k]) for k in KEYS] for r in rows])/scales
    seeds=np.array([int(r['seed']) for r in rows])
    nn=np.zeros_like(y)
    reference=np.zeros_like(y)
    for seed in SEEDS:
        test=seeds==seed
        nn[test]=predict(x[test],train(x[~test],y[~test],weights))
        for i in np.flatnonzero(test):
            reference[i]=y[(~test)&(x==x[i]).all(axis=1)].mean(axis=0)
    report={'runs':len(rows)}
    for name,p in [('network',nn),('training_cell_mean',reference)]:
        err=np.abs(y-p)
        report[name]=dict(mae=dict(zip(KEYS,(err.mean(axis=0)*scales).tolist())),
                          weighted_mae=float(err.mean(axis=0)@weights))
    # Equal weight for each demand level despite unequal numbers of valid seeds.
    scores={}
    for case in CASES:
        means=[]
        for level in LEVELS:
            mask=[r['level']==level and r['case']==case for r in rows]
            means.append(y[mask].mean(axis=0))
        avg=np.mean(means,axis=0)
        scores[case]=dict(eligible=permitted(case,POLICY),score=float(avg@weights),
                          means=dict(zip(KEYS,(avg*scales).tolist())))
    report['cases']=scores
    report['choice']=min((c for c in scores if scores[c]['eligible']),
                         key=lambda c:scores[c]['score'],default=None)
    params=train(x,y,weights)
    (ROOT/'weights.json').write_text(json.dumps([p.tolist() for p in params]))
    (ROOT/'evaluation.json').write_text(json.dumps(report,indent=2))
    print(report)


if __name__=='__main__':
    main()
