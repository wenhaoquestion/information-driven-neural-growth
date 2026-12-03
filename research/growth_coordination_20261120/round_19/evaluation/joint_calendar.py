"""Complete-pair Seattle calendar and the original pooled, quarter and month baselines."""
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
import sys

import numpy as np

sys.path.append(str(Path(__file__).resolve().parents[2]/"round_15/evaluation"))
from calendar_base import calendar_panel as directional, month_index

PREDICATES=tuple(f"hour>={i}" for i in range(1,24))+("weekday","Saturday","Sunday")
STATES=("00","10","01","11")
CALENDARS=("base","month","pooled","product")


@dataclass(frozen=True)
class CalendarPanel:
    stamps:tuple
    cells:np.ndarray
    bits:np.ndarray
    month_index:int
    ambiguous:int
    nonexistent:int


def panel(index):
    data=directional(index)
    cells=(data.cells[::2]//2).copy()
    bits=data.bits[::2,:26].copy()
    cells.setflags(write=False)
    bits.setflags(write=False)
    return CalendarPanel(data.stamps[::2],cells,bits,index,data.ambiguous,data.nonexistent)


def product(q):
    n=q[:,1]+q[:,3];s=q[:,2]+q[:,3]
    return np.column_stack(((1-n)*(1-s),n*(1-s),(1-n)*s,n*s))


class Calendar:
    def __init__(self,mode):
        if mode not in CALENDARS:raise ValueError("unknown paired calendar")
        self.mode=mode
        self.pooled=np.zeros((72,4),dtype=np.int64)
        groups=12 if mode=="month" else 0 if mode=="pooled" else 4
        self.groups=np.zeros((groups,72,4),dtype=np.int64)
        self.pending={}
        self.state_bytes=self.pooled.nbytes+self.groups.nbytes
        self.pending_bytes=0
        self.peak_bytes=self.state_bytes
        self.work=Counter()

    def issue(self,t,block):
        slot=block.month_index%12
        if self.mode!="month":slot//=3
        prob=(self.pooled+.5)/(self.pooled.sum(axis=1,keepdims=True)+2)
        if len(self.groups):
            counts=self.groups[slot]
            prob=(counts+32*prob)/(counts.sum(axis=1,keepdims=True)+32)
        q=prob[block.cells]
        if self.mode=="product":q=product(q)
        cells=block.cells.copy()
        if t in self.pending:raise ValueError("duplicate calendar issue")
        self.pending[t]=(slot,cells)
        self.pending_bytes+=cells.nbytes
        self.peak_bytes=max(self.peak_bytes,self.state_bytes+self.pending_bytes)
        self.work.update(issued_blocks=1,issued_hours=len(cells),joint_probability_values=q.size,
                         computed_pooled_state_entries=288,computed_group_state_entries=288*bool(len(self.groups)),
                         product_case_values=q.size*(self.mode=="product"))
        return q

    def release(self,t,y):
        slot,cells=self.pending.pop(t)
        if y.shape!=(len(cells),2):raise ValueError("wrong paired release shape")
        valid=np.all(y>=0,axis=1)
        states=y[valid,0]+2*y[valid,1]
        delta=np.bincount(4*cells[valid].astype(np.int64)+states,minlength=288).reshape(72,4)
        self.pooled+=delta
        if len(self.groups):self.groups[slot]+=delta
        self.pending_bytes-=cells.nbytes
        self.work.update(releases=1,released_hours=len(cells),complete_updates=len(states),discordant_updates=int(np.sum((states==1)|(states==2))),
                         unavailable_pairs=int((~valid).sum()))
        return dict(block_id=t,rows=len(cells),complete=len(states),states=delta.sum(axis=0).tolist())

    def accounting(self):
        return dict(mode=self.mode,work=dict(self.work),fixed_state_bytes=self.state_bytes,pending_bytes=self.pending_bytes,
                    current_numeric_bytes=self.state_bytes+self.pending_bytes,peak_numeric_bytes=self.peak_bytes,
                    pending_origins=list(self.pending),arrived_complete_pairs=int(self.pooled.sum()))
