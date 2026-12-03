"""Replay native ranking kernels on the exact released inputs for a separate audit ledger."""
from collections import Counter
from copy import copy

import numpy as np


def emit(ledger,fit_ledger,clock,block,month,policy,native,rank,blocks,discount,coarse,fine):
    # Metrics written by the ranking kernels belong to this copy and its discarded Counter.
    model=copy(native)
    model.incumbent_id=rank["incumbent_id"]
    model.incumbent_coef=rank["incumbent_coef"]
    if tuple(b[0] for b in blocks)!=tuple(rank["history_block_ids"]):
        raise ValueError("audit history differs from the original ranking")
    state=(model.incumbent_id,model.incumbent_coef)
    tid=model.physical_ids
    work=Counter()
    q,z,y,wt=model._rows(blocks,discount,work)
    if len(y)!=rank["history_valid_rows"]:
        raise ValueError("audit mask differs from the original ranking")
    if policy.startswith("coarse") or policy=="fine8":
        coarse_mode=policy.startswith("coarse")
        grid=coarse if coarse_mode else fine
        values=(model._kernel(q,z,y,model._terms,model.anchor_id,"history",work) if coarse_mode
                else model._fine(q,z,y,work))
        keys=[(0,0.),*[(i,v) for i in tid for v in grid]]
        table=dict(zip(keys,values,strict=True))
    else:
        base,betas,losses,current=model._fit_options(q,z,y,wt,work)
        table={(0,0.):base}
        for i,v,loss in zip(tid,betas,losses,strict=True):
            fit_ledger.writerow((clock,block,month,policy,i,float(v),float(loss)))
            if v!=0:
                table[i,float(v)]=float(loss)
        table.setdefault(state,float(current))
    if len(table)!=rank["neighborhood_size"]:
        raise ValueError("different number of ranked residual representations")
    for pair,amount in ((state,rank["incumbent_loss"]),((rank["winner_id"],rank["winner_coef"]),rank["winner_loss"])):
        if not np.isclose(table[pair],amount,atol=1.e-9,rtol=0.):
            raise ValueError("different original winner or incumbent loss")
    for (i,v),loss in sorted(table.items()):
        ledger.writerow((clock,block,month,policy,i,v,float(loss)))
