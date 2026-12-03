"""Time raw standalone model calls against the original issued public predictions."""
import argparse
from collections import Counter
import gc
from pathlib import Path
from statistics import median
from time import perf_counter_ns

import numpy as np

from profile_native import inputs
from run import CLOCKS,GATED,MODES,PAIRS,TRIPLES,WARM
from contract import WRAPPERS,M
from protection_head import ProtectionHead
from storage import sha,write_json

SINGLE=dict(reference="reference",proposal="proposal",empty8="empty_h8",bank="bank",base="base",anchor="warm_anchor")
MODES_FULL=(*MODES,*WRAPPERS)


def replay(a,delay,blocks,expected):
    modes={**SINGLE,**WRAPPERS}
    ns=Counter()
    def timed(op,fn,*args,**kwargs):
        start=perf_counter_ns()
        val=fn(*args,**kwargs)
        ns[op]+=perf_counter_ns()-start
        return val
    head=timed("constructor",ProtectionHead,27,modes[a],delay,WARM,M,allowed_pairs=PAIRS,allowed_triples=TRIPLES)
    for t,b in enumerate(blocks):
        u=t-delay
        if u>=0:timed("warm_release" if u<WARM else "scored_release",head.release,u,blocks[u].y)
        op="warm_issue" if t<WARM else "cut_issue" if t==WARM else "scored_issue"
        stage=timed(op,head.issue,t,b.q,b.z)
        assert np.array_equal(stage.probabilities,b.probabilities[a]),(a,t)
        if a in WRAPPERS:
            assert np.array_equal(stage.reference.probabilities,b.probabilities["reference"])
            assert np.array_equal(stage.proposal.probabilities,b.probabilities["proposal"])
        if a in GATED:
            v=stage.native.shadow_probabilities
            assert (v is None and b.shadows[a] is None) or np.array_equal(v,b.shadows[a])
        del stage
    for u in range(len(blocks)-delay,len(blocks)):
        timed("terminal_release",head.release,u,blocks[u].y,terminal=True)
    work=head.accounting()
    from json import dumps,loads
    actual=work["wrapper"] if a in WRAPPERS else work["native"]
    assert loads(dumps(actual))==expected[a]
    return dict(ns),dict(peak_state_array_bytes=work["peak_state_array_bytes"],state_array_bytes_after_terminal=work["state_array_bytes"])


def main(directory):
    from json import loads
    bs=inputs(directory)
    work=loads((directory/"work.json").read_bytes())["clocks"]
    rows={}
    for c,delay in CLOCKS.items():
        rows[c]={a:dict(passes_ns=[]) for a in MODES_FULL}
        for i in range(3):
            for a in MODES_FULL[4*i:]+MODES_FULL[:4*i]:
                times,size=replay(a,delay,bs[c],work[c]["after_terminal"]["arms"])
                rows[c][a]["passes_ns"].append(times)
                if i==0:rows[c][a].update(size)
                else:assert all(size[k]==rows[c][a][k] for k in size)
        for arm,rec in rows[c].items():
            samples=rec["passes_ns"]
            rec["median_ns"]={k:median(z[k] for z in samples) for k in samples[0]}
            rec["median_scored_issue_us_per_intended"]=median((z["cut_issue"]+z["scored_issue"]) for z in samples)/(11662*1000)
            rec["median_scored_release_us_per_intended"]=median((z["terminal_release"]+z["scored_release"]) for z in samples)/(11662*1000)
    write_json(directory/"standalone_costs.json",dict(clocks=rows,panels_sha256=sha(directory/"panels.csv.gz"),
        scope="Three reordered passes per raw standalone ProtectionHead, including both component learners and one native WrapperHead when deployed as a mixture. One q calendar is external and priced separately. Full warm, commissioning and terminal chronology. Original issued probabilities and terminal work reproduced. State bytes are simultaneous numeric payload including commissioning, pending rows, bank and capped structures. Timings omit input parsing, inspection, drawing up schedules, and external data acquisition."))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory",type=Path,default=Path(__file__).resolve().parent)
    main(parser.parse_args().directory)
