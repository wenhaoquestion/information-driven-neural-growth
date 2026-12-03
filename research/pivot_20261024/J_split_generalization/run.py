#!/usr/bin/env python3
"""One-shot true tanh SSD: independent direction audit and complete-time controls."""
import time
MODULE_START = time.perf_counter()
import os
import sys
sys.dont_write_bytecode = True
THREAD_KEYS = ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
               "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS")
for key in THREAD_KEYS:
    os.environ[key] = "1"
import argparse
import csv
import fcntl
import hashlib
import json
import platform
import resource
import traceback
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
import core

HERE = Path(__file__).resolve().parent
PIVOT = HERE.parent
ROOT = PIVOT.parent.parent
NAMESPACE = "P09-J1-SSD-GENERALIZATION/v1"
PLAN = "CONTINUE04_SSD_GENERALIZATION_ZH.md"
ARMS = ["ssd", "continue4", "random_split", "zero_clone", "random_birth", "fixed5"]
CFG = dict(namespace=NAMESPACE, dimension=6, parent_width=4, new_width=5,
           teacher_widths=[2,8], noise_levels=[.05,.5], train_n=256,
           audit_n=2048, eval_n=4096, calibration_n=8192, batch=128,
           parent_steps=4000, recovery_steps=1500, lr=.05, epsilon=.15,
           parent_trace_steps=[0,500,1000,2000,4000], step_cap=100000,
           primary_metric="noisy eval MSE at complete learner time boundary",
           primary_conditions="teacher_width=8, both noises equally weighted within each block",
           mean_relative_gate=.05, mean_absolute_gate=.005, block_win_gate=3)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def stamp():
    return datetime.now(timezone.utc).isoformat()


def rng(block, width, component):
    raw = hashlib.sha256(f"{NAMESPACE}/{block}/{width}/{component}".encode()).digest()
    return np.random.default_rng(int.from_bytes(raw[:16], "little"))


def check_control():
    for p in (PIVOT/"STOP.json",ROOT/"STOP.json",ROOT/"research/STOP.json",
              ROOT/"research/continuous_20261012/STOP.json"):
        if p.exists():
            raise RuntimeError(f"STOP present: {p}")
    t = json.loads((PIVOT/"THREADS.json").read_text())
    assert t["current_plan"] == PLAN, "Active research plan changed"
    worker = next(x for x in t["workers"] if x["role"] == "B_replacement")
    assert worker["task_id"] == "P09-J1-SSD-GENERALIZATION"
    for state in (t.get("state",""),worker.get("state","")):
        if any(token in state.lower() for token in ("pause","stop","cancel","hold")):
            raise RuntimeError(f"Control state: {state}")
    return t


def guard(start, limit):
    check_control()
    if time.perf_counter()-start >= limit:
        raise TimeoutError(f"Batch numerical limit {limit}s reached")


def stash(arrays, tag, p):
    for key,value in p.items():
        arrays[f"{tag}__{key}"] = value.copy()


def mse(p,x,y):
    return float(np.mean((core.predict(p,x)-y)**2))


def metrics(p,data,partition):
    pred = core.predict(p,data[f"x_{partition}"])
    return {"mse":float(np.mean((pred-data[f"y_{partition}"])**2)),
            "mean_function_mse":float(np.mean((pred-data[f"mu_{partition}"])**2))}


def world_data(block,width,sigma):
    gen = rng(block,width,"teacher")
    theta = np.zeros((width,7))
    theta[:,:6] = gen.normal(size=(width,6))/np.sqrt(6)
    theta[:,6] = gen.normal(size=width)*.2
    teacher = dict(theta=theta,a=gen.normal(size=width)/np.sqrt(width),c=np.array(0.))
    raw_teacher = core.clone(teacher)
    xcal = np.column_stack((rng(block,width,"calibration").normal(size=(8192,6)),np.ones(8192)))
    values = core.predict(teacher,xcal)
    center,scale = float(values.mean()),float(values.std())
    assert scale > 1e-8
    teacher["a"] /= scale
    teacher["c"][...] = -center/scale
    data = {"x_calibration":xcal}
    for part,n in (("train",256),("audit",2048),("eval",4096)):
        x = np.column_stack((rng(block,width,part+"_x").normal(size=(n,6)),np.ones(n)))
        noise = rng(block,width,part+"_noise").normal(size=n)
        mu = core.predict(teacher,x)
        data.update({f"x_{part}":x,f"noise_{part}":noise,f"mu_{part}":mu,f"y_{part}":mu+sigma*noise})
    return data,teacher,raw_teacher,dict(signal_center=center,signal_scale=scale)


def select_ssd(p,x,y):
    matrices = core.splitting_matrices(p,x,y)
    eig = [np.linalg.eigh(s) for s in matrices]
    j = int(np.argmin([e[0][0] for e in eig]))
    value = float(eig[j][0][0])
    vector = eig[j][1][:,0]
    # Resolve the arbitrary eigenvector sign deterministically; +/- children are equivalent.
    if vector[np.argmax(np.abs(vector))] < 0:
        vector = -vector
    return dict(j=j, eigenvalue=value, vector=vector, split=value<0,
                matrices=matrices, eigenvalues=np.stack([e[0] for e in eig]))


def audit_direction(p,selection,data):
    j,v = selection["j"],selection["vector"]
    out = {}
    for part in ("train","audit"):
        x = data[f"x_{part}"]
        h = np.tanh(x@p["theta"][j])
        factor = p["a"][j]*(-2*h*(1-h*h))*(x@v)**2
        prediction = core.predict(p,x)
        for response in ("y","mu"):
            values = (prediction-data[f"{response}_{part}"])*factor
            mean,se = float(values.mean()),float(values.std(ddof=1)/np.sqrt(len(values)))
            out[f"{part}_{response}"] = dict(mean=mean,se=se,normal_description=[mean-1.96*se,mean+1.96*se])
    return out


def train_path(p,x,y,batch_rng,global_start,limit,fixed_steps=None,target_seconds=None,trace_steps=()):
    assert fixed_steps is not None or target_seconds is not None
    started = time.perf_counter()
    excluded = 0.
    step = 0
    saved = {}
    trace = []
    initial_rng = batch_rng.bit_generator.state
    def elapsed():
        return time.perf_counter()-started-excluded
    if 0 in trace_steps:
        tick = time.perf_counter()
        g = core.gradient(p,x,y)
        trace.append(dict(step=0,train_mse=mse(p,x,y),gradient_norm=float(np.sqrt(sum(np.sum(a*a) for a in g.values()))),parameters=core.clone(p)))
        excluded += time.perf_counter()-tick
    if target_seconds is not None and target_seconds <= 0:
        saved["time"] = dict(p=core.clone(p),steps=0,fit_seconds=0.,rng_state=initial_rng)
    while ((fixed_steps is not None and step < fixed_steps) or
           (target_seconds is not None and "time" not in saved)):
        if step%100 == 0:
            guard(global_start,limit)
            assert all(np.isfinite(a).all() for a in p.values())
        if step >= CFG["step_cap"]:
            raise RuntimeError("Training step cap hit")
        ix = batch_rng.integers(len(y),size=CFG["batch"])
        core.sgd(p,x[ix],y[ix],CFG["lr"])
        step += 1
        runtime = elapsed()
        if target_seconds is not None and "time" not in saved and runtime >= target_seconds:
            tick = time.perf_counter()
            saved["time"] = dict(p=core.clone(p),steps=step,fit_seconds=runtime,rng_state=batch_rng.bit_generator.state)
            excluded += time.perf_counter()-tick
        if fixed_steps is not None and step == fixed_steps:
            tick = time.perf_counter()
            saved["fixed"] = dict(p=core.clone(p),steps=step,fit_seconds=runtime,rng_state=batch_rng.bit_generator.state)
            excluded += time.perf_counter()-tick
        if step in trace_steps:
            tick = time.perf_counter()
            g = core.gradient(p,x,y)
            trace.append(dict(step=step,train_mse=mse(p,x,y),gradient_norm=float(np.sqrt(sum(np.sum(a*a) for a in g.values()))),parameters=core.clone(p)))
            excluded += time.perf_counter()-tick
    return dict(saved=saved,trace=trace,total_updates=step,total_fit_seconds=elapsed(),
                diagnostic_seconds=excluded,initial_rng=initial_rng,final_rng=batch_rng.bit_generator.state)


def make_action(p,selection,arm,block,width):
    if arm == "fixed5":
        return core.init(rng(block,width,"fixed5_init"),5)
    if arm == "random_birth":
        return core.birth(p,rng(block,width,"birth"))
    if arm == "continue4" or not selection["split"]:
        return core.clone(p)
    direction = selection["vector"]
    eps = CFG["epsilon"]
    if arm == "random_split":
        direction = rng(block,width,"random_split_direction").normal(size=7)
        direction /= np.linalg.norm(direction)
    if arm == "zero_clone":
        eps = 0.
    return core.split(p,selection["j"],direction,eps)


def run_world(block,width,sigma,out,global_start,limit):
    ident = f"{block}_h{width}_noise{str(sigma).replace('.','p')}"
    arrays = {}
    meta = dict(id=ident,block=block,teacher_width=width,sigma=sigma,status="running",arms={})
    try:
        tick = time.perf_counter()
        data,teacher,raw_teacher,normalization = world_data(block,width,sigma)
        arrays.update(data)
        stash(arrays,"teacher",teacher); stash(arrays,"teacher_raw",raw_teacher)
        meta.update(normalization=normalization,data_setup_seconds=time.perf_counter()-tick)
        tick = time.perf_counter()
        p = core.init(rng(block,width,"parent_init"),4)
        batch_rng = rng(block,width,"batches")
        parent_initial_rng = batch_rng.bit_generator.state
        parent_init_seconds = time.perf_counter()-tick
        stash(arrays,"parent_initial",p)
        parent = train_path(p,data["x_train"],data["y_train"],batch_rng,global_start,limit,
                            fixed_steps=4000,trace_steps=CFG["parent_trace_steps"])
        parent_cost = parent_init_seconds + parent["saved"]["fixed"]["fit_seconds"]
        p = parent["saved"]["fixed"]["p"]
        stash(arrays,"parent_checkpoint",p)
        trace_rows=[]
        for row in parent["trace"]:
            stash(arrays,f"parent_trace_{row['step']}",row["parameters"])
            trace_rows.append({k:v for k,v in row.items() if k!="parameters"})
        meta["parent"] = dict(init_seconds=parent_init_seconds,learner_seconds=parent_cost,
            diagnostic_seconds=parent["diagnostic_seconds"],trace=trace_rows,
            initial_rng=parent_initial_rng,checkpoint_rng=batch_rng.bit_generator.state,
            actual_updates=parent["total_updates"],actual_fit_seconds=parent["total_fit_seconds"])
        tick = time.perf_counter()
        selection = select_ssd(p,data["x_train"],data["y_train"])
        selection_cost = time.perf_counter()-tick
        meta["selection"] = {k:v for k,v in selection.items() if k not in ("vector","matrices","eigenvalues")}
        meta["selection"]["seconds"] = selection_cost
        arrays.update(splitting_matrices=selection["matrices"],splitting_eigenvalues=selection["eigenvalues"],ssd_vector=selection["vector"])
        tick = time.perf_counter()
        meta["direction_audit"] = audit_direction(p,selection,data)
        meta["parent_train"] = metrics(p,data,"train")
        meta["parent_eval"] = metrics(p,data,"eval")
        meta["audit_parent_eval_seconds"] = time.perf_counter()-tick
        order = ["ssd"]+rng(block,width,"arm_order").permutation(ARMS[1:]).tolist()
        meta["execution_order"] = order
        anchor = None
        for arm in order:
            guard(global_start,limit)
            tick = time.perf_counter()
            current = make_action(p,selection,arm,block,width)
            child_rng = rng(block,width,"batches")
            if arm != "fixed5":
                child_rng.bit_generator.state = batch_rng.bit_generator.state
            action_seconds = time.perf_counter()-tick
            before = 0. if arm=="fixed5" else parent_cost
            score_charge = selection_cost if arm in ("ssd","random_split","zero_clone") else 0.
            before += score_charge+action_seconds
            stash(arrays,arm+"_action",current)
            tick = time.perf_counter()
            initial_metrics = dict(train=metrics(current,data,"train"),eval=metrics(current,data,"eval"))
            diagnostic_seconds = time.perf_counter()-tick
            if arm == "ssd":
                fitted = train_path(current,data["x_train"],data["y_train"],child_rng,
                                    global_start,limit,fixed_steps=1500)
                endpoint = fitted["saved"]["fixed"]
                anchor = before+endpoint["fit_seconds"]
            else:
                fitted = train_path(current,data["x_train"],data["y_train"],child_rng,
                    global_start,limit,fixed_steps=None if arm=="fixed5" else 1500,target_seconds=anchor-before)
                endpoint = fitted["saved"]["time"]
            actual = before+endpoint["fit_seconds"]
            excess = max(0.,actual-anchor)
            budget_valid = before<=anchor and excess<=max(.005,.05*anchor)
            stash(arrays,arm+"_primary",endpoint["p"])
            tick = time.perf_counter()
            primary = dict(train=metrics(endpoint["p"],data,"train"),eval=metrics(endpoint["p"],data,"eval"))
            same_updates = None
            if "fixed" in fitted["saved"]:
                fixed = fitted["saved"]["fixed"]
                stash(arrays,arm+"_same_updates",fixed["p"])
                same_updates = dict(train=metrics(fixed["p"],data,"train"),eval=metrics(fixed["p"],data,"eval"),
                                    steps=fixed["steps"],fit_seconds=fixed["fit_seconds"])
            diagnostic_seconds += time.perf_counter()-tick+fitted["diagnostic_seconds"]
            meta["arms"][arm] = dict(initial=initial_metrics,primary=primary,same_updates=same_updates,
                width=int(len(endpoint["p"]["a"])),parameters=int(sum(v.size for v in endpoint["p"].values())),
                action_seconds=action_seconds,charged_selection_seconds=score_charge,
                charged_parent_seconds=0. if arm=="fixed5" else parent_cost,
                primary_steps=endpoint["steps"],primary_fit_seconds=endpoint["fit_seconds"],
                target_complete_seconds=anchor,actual_complete_seconds=actual,
                boundary_excess_seconds=excess,boundary_excess_ratio=excess/anchor,budget_valid=budget_valid,
                actual_fit_updates=fitted["total_updates"],actual_fit_seconds=fitted["total_fit_seconds"],
                additional_after_primary_updates=fitted["total_updates"]-endpoint["steps"],
                initial_batch_rng=fitted["initial_rng"],primary_batch_rng=endpoint["rng_state"],
                final_research_batch_rng=fitted["final_rng"],diagnostic_seconds=diagnostic_seconds)
        meta["anchor_seconds"] = anchor
        meta["status"] = "completed"
    except BaseException as exc:
        meta.update(status="failed_or_stopped",error=repr(exc),traceback=traceback.format_exc())
    finally:
        tick = time.perf_counter()
        np.savez(out/(ident+".npz"),**arrays)
        meta["save_seconds"] = time.perf_counter()-tick
    return meta


def negative_control(block,sigma,out):
    ident = f"negative_{block}_noise{str(sigma).replace('.','p')}"
    tick = time.perf_counter()
    data,p,raw,norm = world_data(block+"_noise_control",4,sigma)
    selection = select_ssd(p,data["x_train"],data["y_train"])
    child = core.split(p,selection["j"],selection["vector"],CFG["epsilon"]) if selection["split"] else core.clone(p)
    result = dict(id=ident,block=block,sigma=sigma,oracle_diagnostic_only=True,
        selected_node=selection["j"],train_eigenvalue=selection["eigenvalue"],split=selection["split"],
        direction_audit=audit_direction(p,selection,data),parent_eval=metrics(p,data,"eval"),
        split_eval=metrics(child,data,"eval"),parent_train=metrics(p,data,"train"),split_train=metrics(child,data,"train"))
    arrays=dict(data,ssd_vector=selection["vector"],splitting_matrices=selection["matrices"])
    stash(arrays,"oracle_parent",p);stash(arrays,"split",child)
    np.savez(out/(ident+".npz"),**arrays)
    result["actual_seconds"] = time.perf_counter()-tick
    return result


def evaluate_gate(worlds):
    complete = len(worlds)==16 and all(w["status"]=="completed" for w in worlds)
    comparable = complete and all(a["budget_valid"] for w in worlds for a in w["arms"].values())
    transfer = {}
    for sigma in CFG["noise_levels"]:
        selected = [w for w in worlds if w["teacher_width"]==8 and w["sigma"]==sigma]
        wins = [w["block"] for w in selected if w["selection"]["split"] and
                w["direction_audit"]["audit_y"]["mean"]<0 and
                w["arms"]["ssd"]["initial"]["eval"]["mse"]<w["parent_eval"]["mse"]]
        transfer[str(sigma)] = dict(blocks=wins,n=len(wins),passed=len(wins)>=3)
    per_block = {}
    for block in ("e00","e01","e02","e03"):
        selected = [w for w in worlds if w["block"]==block and w["teacher_width"]==8]
        per_block[block] = {arm:float(np.mean([w["arms"][arm]["primary"]["eval"]["mse"] for w in selected])) for arm in ARMS}
    comparisons = {}
    for arm in ARMS[1:]:
        ssd = np.array([v["ssd"] for v in per_block.values()])
        other = np.array([v[arm] for v in per_block.values()])
        absolute = float(np.mean(other)-np.mean(ssd))
        relative = float(absolute/np.mean(other)) if np.mean(other)>0 else None
        wins = int(np.sum(ssd<other))
        passed = bool(relative is not None and np.isfinite(relative) and relative>=.05 and absolute>=.005 and wins>=3)
        comparisons[arm] = dict(ssd_mean=float(ssd.mean()),control_mean=float(other.mean()),
            absolute_improvement=absolute,relative_improvement=relative,block_wins=wins,passed=passed)
    passed = comparable and all(v["passed"] for v in transfer.values()) and all(v["passed"] for v in comparisons.values())
    return dict(complete=complete,time_comparable=comparable,transfer=transfer,per_block=per_block,
                comparisons=comparisons,passed=passed,decision="refer_to_coordinator" if passed else "close_current_diagnostic_and_scale")


def main():
    parser = argparse.ArgumentParser();parser.add_argument("phase",choices=["smoke","dev","eval"])
    args = parser.parse_args()
    threads = check_control()
    phase = args.phase
    if phase != "smoke":
        prior = json.loads((HERE/("smoke" if phase=="dev" else "dev")/"results.json").read_text())
        assert prior["status"]=="completed", "Previous phase did not complete"
        assert prior["source_sha256"]==sha(__file__) and prior["core_sha256"]==sha(HERE/"core.py")
    previous = [json.loads(p.read_text())["numeric_lock_seconds"] for p in HERE.glob("*/results.json") if "numeric_lock_seconds" in json.loads(p.read_text())]
    remaining = 300-sum(previous)
    limit = min(28 if phase=="smoke" else 80,remaining)
    assert limit>0
    out = HERE/phase
    assert not (out/"results.json").exists(), "Refuse to overwrite previous results"
    out.mkdir(exist_ok=True)
    report = dict(phase=phase,config=CFG,started_utc=stamp(),source_sha256=sha(__file__),
        core_sha256=sha(HERE/"core.py"),protocol_sha256=sha(HERE/"protocol.md"),threads_at_start=threads,
        command=[sys.executable]+sys.argv,environment=dict(python=sys.version,numpy=np.__version__,
        platform=platform.platform(),numpy_config=np.__config__.CONFIG,threads={k:os.environ[k] for k in THREAD_KEYS}),
        worlds=[],negative_controls=[],numeric_limit_seconds=limit,prior_numeric_seconds=sum(previous))
    lock = open(PIVOT/"TRAINING.lock","a+")
    try:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    except BlockingIOError:
        (out/"lock_busy.json").write_text(json.dumps(dict(at_utc=stamp(),status="lock_busy_no_compute")))
        print("Lock busy; no numerical work performed");return 75
    started=time.perf_counter()
    try:
        if phase=="smoke":
            report["geometry_checks"] = core.check_geometry()
            jobs=[("s00",2,.5),("s00",8,.05)]
        else:
            blocks=["d00","d01"] if phase=="dev" else ["e00","e01","e02","e03"]
            jobs=[(block,width,sigma) for block in blocks for width in CFG["teacher_widths"] for sigma in CFG["noise_levels"]]
        for block,width,sigma in jobs:
            guard(started,limit)
            world=run_world(block,width,sigma,out,started,limit)
            report["worlds"].append(world)
            print(json.dumps(dict(id=world["id"],status=world["status"],elapsed=time.perf_counter()-started)),flush=True)
            (out/"results.json").write_text(json.dumps(report,indent=2))
            if world["status"]!="completed":
                raise RuntimeError(world["error"])
        if phase=="eval":
            for block in ("e00","e01","e02","e03"):
                for sigma in CFG["noise_levels"]:
                    guard(started,limit)
                    report["negative_controls"].append(negative_control(block,sigma,out))
            report["gate"]=evaluate_gate(report["worlds"])
        report["status"]="completed"
    except BaseException as exc:
        report.update(status="failed_or_stopped",error=repr(exc),traceback=traceback.format_exc())
    finally:
        report["numeric_lock_seconds"]=time.perf_counter()-started
        fcntl.flock(lock,fcntl.LOCK_UN);lock.close()
    report["finished_utc"]=stamp()
    report["module_wall_seconds"]=time.perf_counter()-MODULE_START
    report["peak_rss_bytes"]=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    report["artifact_bytes_before_final_write"]=sum(p.stat().st_size for p in HERE.rglob("*") if p.is_file())
    assert report["artifact_bytes_before_final_write"]<128*1024**2
    (out/"results.json").write_text(json.dumps(report,indent=2))
    print(json.dumps(dict(phase=phase,status=report["status"],numeric_seconds=report["numeric_lock_seconds"],gate=report.get("gate")),indent=2))
    return 0 if report["status"]=="completed" else 1


if __name__=="__main__":
    sys.exit(main())
