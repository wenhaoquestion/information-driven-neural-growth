"""An exhaustive, probability-domain worked example of an EW cut followed by four-release edits."""
import itertools
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PAIRS = ((0,1),(0,2),(2,3))
ENTRIES = [None]+[(i,j,v) for i,j in PAIRS for v in (-1.,-.5,.5,1.)]
MODES = ('mutable_one','protected_two','mutable_two','immediate')
WARM = 7
DECAY = 2**(-.25)


def make_rows():
    cube = np.array(list(itertools.product((-1,1),repeat=4)),dtype=np.int8)
    blocks=[]
    for t,n in enumerate((2,1,2,1,1,2,10,3,3,5,2,3,4,3)):
        z = np.tile(cube,(n,1))
        q = 1/(1+np.exp(-(.35*z[:,0]-.09*z[:,2]+.21*(t%3-1))))
        label = (z[:,0]*z[:,1]>0) if t<6 else (z[:,2]*z[:,3]<0)
        y=label.astype(float)
        if t==4: y[:]=np.nan
        else: y[::23]=np.nan
        blocks.append((q,z,y))
    return blocks


def probability(row,state):
    q,z,_=row
    shift=np.zeros(len(q))
    for e in state:
        i,j,d=ENTRIES[e]
        shift+=d*z[:,i]*z[:,j]
    return q/(q+(1-q)*np.exp(-shift))


def loss(row,state):
    y=row[2]
    p=probability(row,state)
    good=np.isfinite(y)
    return -float(np.log(np.where(y[good]==1,p[good],1-p[good])).sum())


def catalog():
    out=[()]
    for n in (1,2):
        out.extend(s for s in itertools.combinations(range(1,len(ENTRIES)),n)
                   if len({ENTRIES[e][:2] for e in s})==len(s))
    return out


def legal(current,anchor,mode):
    required=(anchor,) if mode=='protected_two' and anchor else ()
    cap=1 if mode=='mutable_one' or (mode=='protected_two' and not anchor) else 2
    return [s for s in catalog() if len(s)<=cap and set(required)<=set(s)
            and max(len(set(s)-set(current)),len(set(current)-set(s)))<=1]


def build():
    rows=make_rows()
    histories={}
    for delay in (2,1):
        arrive_at_cut=list(range(WARM-delay+1))
        gains=np.zeros(len(ENTRIES))
        for t in arrive_at_cut:
            costs=np.array([loss(rows[t],(i,) if i else ()) for i in range(len(ENTRIES))])
            gains=DECAY*gains+costs[0]-costs
        a=int(np.argmax(np.round(gains,12))); paths={}
        for mode in MODES:
            state=(a,) if a else ()
            pending=None; timeline=[]
            for t in range(WARM,len(rows)+delay):
                origin=t-delay; event=None
                if pending is not None and pending[0]==origin:
                    opened,incumbent,challenger=pending; pending=None
                    gain=loss(rows[opened],incumbent)-loss(rows[opened],challenger)
                    qualified=bool(np.isfinite(rows[opened][2]).any() and gain>=np.log(10))
                    installed=qualified and t<len(rows)
                    if installed: state=challenger
                    event=dict(origin=origin,incumbent=incumbent,challenger=challenger,gain=gain,
                               qualified=qualified,installed=installed,effective_issue=t if installed else None)
                if t>=len(rows):
                    timeline.append(dict(at=t,terminal=True,review=event))
                    continue
                window=list(range(max(0,origin-3),origin+1))
                search=None; nominee=None
                if pending is None:
                    choices=legal(state,a,mode)
                    losses={s:sum(loss(rows[u],s) for u in window) for s in choices}
                    selected=min(choices,key=lambda s:(round(losses[s],10),len(s),s))
                    improves=round(losses[selected],10)<round(losses[state],10)
                    search=dict(incumbent=state,window=window,valid_rows=sum(int(np.isfinite(rows[u][2]).sum()) for u in window),
                                states=[dict(ids=s,loss=losses[s]) for s in choices] if t==WARM else None,
                                count=len(choices),winner=selected,winner_loss=losses[selected],incumbent_loss=losses[state],improves=improves)
                    if improves:
                        if mode=='immediate': state=selected
                        else:
                            nominee=selected; pending=(t,state,nominee)
                timeline.append(dict(at=t,terminal=False,review=event,search=search,served=state,challenger=nominee,
                                     pending=pending[0] if pending is not None else None,
                                     issued=probability(rows[t],state).tolist(),
                                     shadow=probability(rows[t],nominee).tolist() if nominee is not None else None))
            paths[mode]=timeline
        histories[str(delay)]=dict(arrived=arrive_at_cut,pending=sorted(set(range(WARM))-set(arrive_at_cut)),
                                   original_scores=gains.tolist(),anchor=a,paths=paths)
    assert histories['2']['anchor']==4 and histories['1']['anchor']==9
    return dict(width=4,pairs=PAIRS,entries=ENTRIES,warm_blocks=WARM,
                rows=[dict(q=q.tolist(),z=z.tolist(),y=[int(v) if np.isfinite(v) else None for v in y]) for q,z,y in rows],
                clocks=histories)


if __name__=='__main__':
    d=build()
    file=HERE/'boundary.json'
    raw=json.dumps(d,allow_nan=False,separators=(',',':'))+'\n'
    if file.exists():
        assert json.loads(file.read_text())==json.loads(raw)
    else:
        file.write_text(raw)
    print({k:(v['anchor'],v['paths']['mutable_two'][0]['search']['window']) for k,v in d['clocks'].items()})
