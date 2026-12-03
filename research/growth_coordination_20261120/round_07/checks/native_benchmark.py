"""Width-only throughput fixture. Compile a temporary C99 library with system cc."""
import ctypes
import hashlib
import json
from pathlib import Path
import platform
import statistics
import subprocess
import sys
import tempfile
from time import perf_counter_ns
from types import SimpleNamespace

import numpy as np

HERE=Path(__file__).resolve().parent
R6=HERE.parents[1]/"round_06"
sys.path.insert(0,str(R6/"checks"))
from resource_audit import data
from cost_bank import CostBank
from fixed_bank import FixedBank

WIDTHS=(3,4,45)
PASSES=6


def compile_kernel(tmp):
    path=Path(tmp)/"native-bank.so"
    flags=["cc","-O3","-std=c11","-ffp-contract=off","-fPIC","-shared",str(HERE/"native_bank.c"),"-o",str(path),"-lm"]
    subprocess.run(flags,check=True)
    fn=ctypes.CDLL(str(path)).replay
    array=lambda kind:np.ctypeslib.ndpointer(dtype=kind,flags="C_CONTIGUOUS")
    fn.argtypes=[ctypes.c_int]*4+[array(np.int32)]*3+[array(np.uint8),array(np.float64),array(np.uint8)]+[array(np.float64)]*5
    fn.restype=None
    return fn


def bank_arrays(tree,k):
    split=[]; left=[]; features=[]; inc=[]; sides=[]; choices=[]
    for node in tree.nodes:
        if isinstance(node,tuple):
            split.append(node[0]); left.append(node[1])
        else:
            scores=np.logaddexp.reduce(node.searches,axis=2).sum(axis=1)
            ids=np.arange(tree.j) if k==tree.j else np.argsort(-scores,kind="stable")[:k]
            split.append(-len(features)-1); left.append(0); features.append(ids)
            inc.append(node.weights); sides.append(node.searches[ids])
            prior=np.full(k+1,-np.log(2*k)); prior[0]=-np.log(2)
            choices.append(prior)
    return ([np.asarray(x,dtype=np.int32) for x in (split,left,features)],
            [np.array(x,dtype=np.float64) for x in (inc,sides,choices)])


def perf_c(fn,k,tree,native_inputs,profile):
    router,state=bank_arrays(tree,k)
    z,b,y=native_inputs
    result=np.empty(len(y))
    phases=np.zeros(3)
    start=perf_counter_ns()
    fn(len(y),tree.j,k,int(profile),*router,z,b,y,*state,result,phases)
    end=perf_counter_ns()
    timing=dict(total=(end-start)/len(y)/1000)
    if profile:
        timing.update({key:ns/len(y)/1000 for key,ns in zip(("selection","forecast_math","update"),phases)})
    return timing,result


class Plain:
    """One outer router and an unmodified original FixedBank inside each leaf."""
    def __init__(self,tree,k):
        router,state=bank_arrays(tree,k)
        self.split,self.left,self.ids=router
        self.banks=[]
        for root,side in zip(state[0],state[1]):
            leaf=SimpleNamespace(weights=root,searches=side)
            self.banks.append(FixedBank(SimpleNamespace(j=k,nodes=[leaf])))

    def select(self,bits):
        node=0
        while self.split[node]>=0:
            node=self.left[node]+bits[self.split[node]]
        leaf=-self.split[node]-1
        return self.banks[leaf],np.asarray(bits,dtype=np.intp)[self.ids[leaf]]


class PrevalidatedCostBank(CostBank):
    """A measured ablation only; all input bits verified before timing."""
    @staticmethod
    def _sides(bits,ids):
        return np.asarray(bits,dtype=np.intp)[ids]


def perf_py(kind,k,tree,sample,profile=False):
    if kind=="numpy":
        model=Plain(tree,k)
    elif kind=="raw":
        model=FixedBank(tree)
    else:
        wrap=CostBank if kind=="metered" else PrevalidatedCostBank
        model=wrap(tree,mode="full" if k==45 else "fixed",budget=k)
    result=np.empty(len(sample))
    stage=np.zeros(3,dtype=np.int64)
    loop_start=perf_counter_ns()
    for i,(base,bits,y) in enumerate(sample):
        if profile:
            start=perf_counter_ns()
        if kind=="numpy":
            head,flags=model.select(bits)
            if profile:
                selected=perf_counter_ns()
            p,ticket=head.forecast(base,flags)
        else:
            if profile:
                selected=perf_counter_ns()
            p,ticket=model.forecast(base,bits)
        if profile:
            offered=perf_counter_ns()
        if kind=="numpy":
            head.update(base,y,ticket)
        elif kind=="raw":
            model.update(base,y,ticket)
        else:
            model.update(base,bits,y,ticket)
        if profile:
            done=perf_counter_ns()
            stage[0]+=selected-start
            stage[1]+=offered-selected
            stage[2]+=done-offered
        result[i]=p
    timing=dict(total=(perf_counter_ns()-loop_start)/len(sample)/1000)
    if profile:
        timing.update({key:ns/len(sample)/1000 for key,ns in zip(("selection","forecast_math","update"),stage)})
    return timing,result


def summary(runs):
    return {key:{"median":statistics.median(x[key] for x in runs),
                 "range":[min(x[key] for x in runs),max(x[key] for x in runs)]} for key in runs[0]}


def main():
    tree,sample,warm=data()
    clock=perf_counter_ns()
    bits=np.array([r[1] for r in sample],dtype=np.uint8)
    base=np.array([r[0] for r in sample])
    y=np.array([r[2] for r in sample],dtype=np.uint8)
    encoding_us=(perf_counter_ns()-clock)/1000/len(y)
    assert np.all(bits<=1) and np.all(y<=1)
    inputs=(bits,base,y)
    gold={k:perf_py("metered",k,tree,sample)[1] for k in WIDTHS}
    raw=perf_py("raw",45,tree,sample)[1]
    assert np.array_equal(raw,gold[45])
    tasks=[(name,k) for name in ("c","numpy","metered","prevalidated") for k in WIDTHS]+[("raw",45)]
    records={task:[] for task in tasks}
    errors={task:0. for task in tasks}
    prof={}
    with tempfile.TemporaryDirectory(prefix="jc-fixed-width-bench-") as tmp:
        kernel=compile_kernel(tmp)
        # Rotate candidates and implementations together, and alternate direction.
        for p in range(PASSES):
            order=tasks[p*3%len(tasks):]+tasks[:p*3%len(tasks)]
            if p%2: order=order[::-1]
            for task in order:
                kind,k=task
                timing,output=(perf_c(kernel,k,tree,inputs,False) if kind=="c" else perf_py(kind,k,tree,sample))
                errors[task]=max(errors[task],float(np.max(abs(output-gold[k]))))
                records[task].append(timing)
        for kind in ("c","numpy"):
            for k in WIDTHS:
                def one():
                    return (perf_c(kernel,k,tree,inputs,True) if kind=="c" else perf_py(kind,k,tree,sample,True))[0]
                prof[f"{kind}_{k}"]=summary([one() for _ in range(3)])
    assert max(errors.values())<1e-10,errors
    filename=HERE/"native_benchmark.json"
    result=dict(fixture="I-94 existing warm fit and first 4,096 scored rows. No model selection or promotions.",
                counts=dict(warm=warm["hours"],deployed=len(y),routes=warm["live_leaves"],dictionary=tree.j),
                environment=dict(system=platform.platform(),python=sys.version.split()[0],numpy=np.__version__,
                                 compiler=subprocess.check_output(["cc","--version"],text=True).splitlines()[0]),
                ledger_input_sha256=hashlib.sha256(bits.tobytes()+base.astype("<f8").tobytes()+y.tobytes()).hexdigest(),
                dataset_array_materialization_us_per_case=encoding_us,
                implementation_sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (
                    HERE/"native_bank.c", Path(__file__),R6/"prototype/cost_bank.py",
                    HERE.parents[1]/"round_03/checks/fixed_bank.py")},
                us_per_case={f"{a}_{k}":summary(v)["total"] for (a,k),v in records.items()},
                max_abs_probability_error={f"{a}_{k}":v for (a,k),v in errors.items()},
                timed_stages_us_per_case=prof)
    filename.write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    print(json.dumps(result["us_per_case"],indent=2))


if __name__=="__main__":
    main()
