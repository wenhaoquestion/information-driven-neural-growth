"""Check grouped warm rescoring on pre-2023 Fremont receipts. No policy or Spokane input."""

import csv
from dataclasses import dataclass
from datetime import datetime
import gzip
import hashlib
import json
import math
from pathlib import Path

import numpy as np


HERE = Path(__file__).resolve().parent
OLD = HERE.parents[1]/"round_12/evaluation"
D = np.array([-1., -.5, .5, 1.])
RHO = 2**(-.25)
ENTRIES = json.loads((OLD/"domain.json").read_text())["entries"]
PAIRS = np.array([x[:2] for x in ENTRIES[1::4]])
P = len(PAIRS)


def signs(month):
    cells = np.arange(72)
    return 2*np.column_stack((cells[:,None]//3 >= np.arange(1,24), np.tile(month>=np.arange(2,13),(72,1)),
                              cells[:,None]%3 == np.arange(3))).astype("i1")-1


@dataclass
class Panel:
    month: int
    cells: np.ndarray
    p: np.ndarray
    y: np.ndarray

    def prepare(self):
        valid = self.y >= 0
        z = signs(self.month)
        n = np.bincount(self.cells[valid], minlength=72)
        s = np.bincount(self.cells[valid], weights=self.y[valid], minlength=72).astype(int)
        assert n.max() <= 31 and np.all(s<=n)
        q = np.full(72,np.nan)
        q[self.cells] = self.p
        assert np.array_equal(q[self.cells], self.p) and np.isfinite(q).all()
        self.n, self.s, self.q = n,s,q
        self.h = np.log(q)-np.log1p(-q)
        self.valid_cells = self.cells[valid]
        self.labels = self.y[valid]
        self.products = z[:,PAIRS[:,0]]*z[:,PAIRS[:,1]]


def read_panels():
    clocks = {"delayed":{}, "prompt":{}}
    with gzip.open(OLD/"panels.csv.gz","rt",newline="") as f:
        for r in csv.DictReader(f):
            if r["phase"]!="warm" or not "2017-01"<=r["month"]<="2022-12":
                continue
            block = int(r["block"])
            month = r["month"]
            assert block == (int(month[:4])-2017)*12+int(month[-2:])-1
            pool = clocks[r["clock"]].setdefault(block,([],[],[]))
            stamp = datetime.fromisoformat(r["timestamp"])
            cell = 3*stamp.hour+max(0,stamp.weekday()-4)
            assert int(r["cell"])==cell and stamp.month==int(month[-2:])
            pool[0].append(cell)
            pool[1].append(float(r["p_base"]))
            pool[2].append(int(r["y"]) if r["y"] in ("0","1") else -1)
    for name, panels in clocks.items():
        assert sorted(panels)==list(range(72))
        clocks[name]=[Panel(i%12+1, *(np.asarray(x) for x in panels[i])) for i in range(72)]
        for panel in clocks[name]:
            panel.prepare()
    return clocks


def projection(products, plus, empty):
    even = .5*(plus[:,:2]+plus[:,3:1:-1]).sum(axis=0)
    odd = .5*(plus[:,:2]-plus[:,3:1:-1])
    inner = np.einsum("np,nk->pk",products,odd,optimize=False)
    vals = np.empty((P,4))
    vals[:,:2], vals[:,3:1:-1] = even+inner, even-inner
    return np.concatenate(([empty],vals.ravel()))


def losses(panel, anchor, grouped):
    h = panel.h if not anchor else panel.h+D[(anchor-1)%4]*panel.products[:,(anchor-1)//4]
    increments = np.r_[0.,D]
    if grouped:
        mask = panel.n>0
        eta = h[mask,None]+increments
        values = panel.n[mask,None]*np.logaddexp(0.,eta)-panel.s[mask,None]*eta
        products = panel.products[mask]
    else:
        cells = panel.valid_cells
        eta = h[cells,None]+increments
        values = np.logaddexp(0.,(1-2*panel.labels[:,None])*eta)
        products = panel.products[cells]
    loss = projection(products,values[:,1:],values[:,0].sum())
    gain = projection(products,values[:,0,None]-values[:,1:],0.)
    return loss,gain


def legal(anchor):
    mask=np.ones(len(ENTRIES),dtype=bool)
    if anchor:
        start=1+4*((anchor-1)//4)
        mask[start:start+4]=False
    return mask


def winner(table, mask):
    ids = np.flatnonzero(mask)
    return int(ids[np.argmax(np.round(table[mask],12))])


def updates(panels, anchor, compare_bank=False):
    mask = legal(anchor)
    scores = np.zeros((2,len(ENTRIES)))
    prior = np.where(mask,.5/(mask.sum()-1),0.)
    prior[0]=.5
    weights = np.tile(prior[mask],(2,1))
    max_loss = max_gain = max_mean = max_score = max_weight = 0.
    round_changes = winner_changes = 0
    for panel in panels:
        n = len(panel.labels)
        data = [losses(panel,anchor,g) for g in (False,True)]
        loss,gain = (np.stack(v) for v in zip(*data,strict=True))
        max_loss=max(max_loss,float(abs(loss[0,mask]-loss[1,mask]).max()))
        max_gain=max(max_gain,float(abs(gain[0,mask]-gain[1,mask]).max()))
        scores = RHO*scores + gain
        max_score=max(max_score,float(abs(scores[0,mask]-scores[1,mask]).max()))
        round_changes+=np.count_nonzero(np.round(scores[0,mask],12)!=np.round(scores[1,mask],12))
        winner_changes+=winner(scores[0],mask)!=winner(scores[1],mask)
        if n and compare_bank:
            block_mean = loss[:,mask]/n
            max_mean=max(max_mean,float(abs(block_mean[0]-block_mean[1]).max()))
            logw = np.log(weights)-block_mean
            w = np.exp(logw-logw.max(axis=1,keepdims=True))
            weights = .95*w/w.sum(axis=1,keepdims=True)+.05*prior[mask]
            max_weight=max(max_weight,float(abs(weights[0]-weights[1]).max()))
    assert max_loss<5e-9 and max_score<1e-9 and max_mean<1e-11 and max_weight<1e-12
    return dict(hourly_winner=winner(scores[0],mask),grouped_winner=winner(scores[1],mask),
                max_abs_sum_loss=max_loss,max_abs_block_gain=max_gain,max_abs_block_mean=max_mean if compare_bank else None,
                max_abs_ew_score=max_score,max_abs_weight=max_weight if compare_bank else None,
                differing_12_decimal_entry_scores=int(round_changes),different_prefix_winners=int(winner_changes))


def all_anchors(panel):
    # Distinct catalog IDs can have identical shifts on a given month. Verify their
    # common unmasked loss arrays once, then all legal masks retain that equality.
    shifts = {bytes(72):0}
    for a in range(1,len(ENTRIES)):
        key=(int(2*D[(a-1)%4])*panel.products[:,(a-1)//4]).astype("i1").tobytes()
        shifts.setdefault(key,a)
    err=0.
    for a in shifts.values():
        hourly,_=losses(panel,a,False)
        grouped,_=losses(panel,a,True)
        err=max(err,float(np.max(abs(hourly-grouped))))
    assert err<5e-9
    return dict(distinct_anchor_shift_vectors=len(shifts),legal_anchor_residual_combinations=
                len(ENTRIES)+(len(ENTRIES)-1)*(len(ENTRIES)-4),max_abs_sum_loss=err)


def account(panels):
    m=len(panels)
    h=sum(len(x.y) for x in panels)
    v=sum(len(x.labels) for x in panels)
    nonempty=sum(np.count_nonzero(x.n) for x in panels)
    # A month number plus array position identifies cells, months and hourly positions.
    def work(units):
        pairs=P-1  # Count a kernel that skips the collided pair. The audit also checks its masked outputs.
        return dict(anchor_sign_products=units,softplus_evaluations=5*units,
                    residual_pair_products=units*pairs,signed_projection_terms=2*units*pairs)
    return dict(months=m,intended=h,valid=v,nonempty_cells=int(nonempty),dense_cells=72*m,
                bytes=dict(dense_cell_q_n_s=10*72*m,naive_q37signs_and_ternary=46*h,
                           hourly_q_and_ternary=9*h,
                           shared_cell_q_and_packed_hourly_status=8*72*m+sum((len(x.y)+3)//4 for x in panels),
                           shared_cell_q_and_five_trits_per_byte=8*72*m+sum((len(x.y)+4)//5 for x in panels),
                           shared_cell_q_and_one_bit_at_all_valid=8*72*m+sum((len(x.y)+7)//8 for x in panels)
                           if h==v else None),
                one_pass_row_units=v,one_pass_group_units=int(nonempty),masked_row_kernel_work=work(v),
                masked_cell_kernel_work=work(int(nonempty)),ew_decay_or_bank_member_update_count=m*(1+4*(P-1)))


def main():
    receipt=json.loads((OLD/"reproduction.json").read_text())["byte_identical_sha256"]
    for name in ("domain.json","panels.csv.gz"):
        assert hashlib.sha256((OLD/name).read_bytes()).hexdigest()==receipt[name]
    clocks=read_panels()
    results={}
    for name,panels in clocks.items():
        arrived=panels[:71] if name=="delayed" else panels
        first=updates(arrived,0)
        a=first["hourly_winner"]
        residual=updates(arrived,a,True)
        assert a==first["grouped_winner"] and residual["hourly_winner"]==residual["grouped_winner"]
        results[name]=dict(account=account(arrived),anchor=a,anchor_entry=ENTRIES[a],anchor_comparison=first,
                           fixed_warm_B=ENTRIES[residual["hourly_winner"]],residual_comparison=residual)
        if name=="delayed":
            results[name]["december_pending_check"]=updates(panels,a,True)
            results[name]["pending_december_rows"]=len(panels[-1].y)
    panel=clocks["delayed"][70]
    exhaustive=all_anchors(panel)
    # All-invalid receipts retain a block boundary. Gain is zero and bank skips.
    empty=Panel(panel.month,panel.cells,panel.p,np.full_like(panel.y,-1))
    empty.prepare()
    for grouped in (True,False):
        assert all(not np.any(x) for x in losses(empty,0,grouped))
    missing=panel.y.copy()
    missing[::7]=-1
    shuffled=missing.copy()
    for cell in range(72):
        idx=np.flatnonzero(panel.cells==cell)
        shuffled[idx]=shuffled[idx[::-1]]
    perturbed=[]
    for labels in (missing,shuffled):
        example=Panel(panel.month,panel.cells,panel.p,labels)
        example.prepare()
        ordinary,_=losses(example,374,False)
        cell_loss,_=losses(example,374,True)
        assert np.max(abs(ordinary-cell_loss))<1e-10
        perturbed.append(cell_loss)
    assert np.array_equal(*perturbed)
    result=dict(fixture="Fremont 2017–2022 warm only",panels_sha256=hashlib.sha256((OLD/"panels.csv.gz").read_bytes()).hexdigest(),
                clocks=results,all_AB_on_delayed_november_2022=exhaustive,
                full_72_months=account(clocks["prompt"]),empty_receipt_passed=True,
                reordered_missing_outcomes_same_grouped_losses=True)
    (HERE/"warm_compression.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")


if __name__=="__main__":
    main()
