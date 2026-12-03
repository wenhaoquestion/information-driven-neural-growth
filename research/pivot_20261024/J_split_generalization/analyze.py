#!/usr/bin/env python3
"""Saved-state verification and descriptive analysis; no new fitting or selection."""
import os
import sys
sys.dont_write_bytecode=True
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","VECLIB_MAXIMUM_THREADS","NUMEXPR_NUM_THREADS","BLIS_NUM_THREADS"):
    os.environ[k]="1"
os.environ["MPLCONFIGDIR"]="/tmp/p09_j1_mpl"
os.environ["XDG_CACHE_HOME"]="/tmp/p09_j1_cache"
import csv
import fcntl
import json
import time
from pathlib import Path
import numpy as np
import core
import run

HERE=Path(__file__).resolve().parent
OUT=HERE/"analysis"
OUT.mkdir(exist_ok=True)
assert not (OUT/"results.json").exists(), "Refuse to overwrite analysis"
run.check_control()
reports={p:json.loads((HERE/p/"results.json").read_text()) for p in ("smoke","dev","eval")}
assert all(r["status"]=="completed" for r in reports.values())
assert all(r["source_sha256"]==run.sha(HERE/"run.py") and r["core_sha256"]==run.sha(HERE/"core.py")
           and r["protocol_sha256"]==run.sha(HERE/"protocol.md") for r in reports.values())
lock=open(HERE.parent/"TRAINING.lock","a+")
try:
    fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
except BlockingIOError:
    raise SystemExit("Lock busy; analysis did not run")
started=time.perf_counter()
result=dict(source_hashes={p:run.sha(HERE/p/"results.json") for p in reports},checks=[],conditions={},negative_controls=[],costs={})
try:
    eval_worlds=reports["eval"]["worlds"]
    all_rows=[]
    for phase,report in reports.items():
        for w in report["worlds"]:
            run.guard(started,30)
            z=np.load(HERE/phase/(w["id"]+".npz"))
            parent={k:z[f"parent_checkpoint__{k}"] for k in ("theta","a","c")}
            v=z["ssd_vector"];j=w["selection"]["j"]
            matrix=core.splitting_matrices(parent,z["x_train"],z["y_train"])
            assert np.max(np.abs(matrix-z["splitting_matrices"]))<1e-12
            assert abs(float(v@matrix[j]@v)-w["selection"]["eigenvalue"])<1e-11
            audit_x=z["x_audit"];h=np.tanh(audit_x@parent["theta"][j])
            contributions=(core.predict(parent,audit_x)-z["y_audit"])*parent["a"][j]*(-2*h*(1-h*h))*(audit_x@v)**2
            assert abs(float(contributions.mean())-w["direction_audit"]["audit_y"]["mean"])<1e-12
            for arm,record in w["arms"].items():
                if arm!="fixed5":
                    assert record["initial_batch_rng"]==w["parent"]["checkpoint_rng"]
                else:
                    assert record["initial_batch_rng"]==w["parent"]["initial_rng"]
                for kind,tag in (("initial","action"),("primary","primary"),("same_updates","same_updates")):
                    if record[kind] is None:
                        continue
                    model={k:z[f"{arm}_{tag}__{k}"] for k in parent}
                    predicted=core.predict(model,z["x_eval"])
                    assert abs(float(np.mean((predicted-z["y_eval"])**2))-record[kind]["eval"]["mse"])<1e-12
                    assert abs(float(np.mean((predicted-z["mu_eval"])**2))-record[kind]["eval"]["mean_function_mse"])<1e-12
                if arm in ("continue4","zero_clone","random_birth"):
                    action={k:z[f"{arm}_action__{k}"] for k in parent}
                    assert np.max(np.abs(core.predict(action,z["x_eval"])-core.predict(parent,z["x_eval"])))<1e-12
                all_rows.append(dict(phase=phase,world=w["id"],block=w["block"],teacher_width=w["teacher_width"],sigma=w["sigma"],arm=arm,
                    train_lambda=w["selection"]["eigenvalue"],audit_lambda=w["direction_audit"]["audit_y"]["mean"],
                    primary_mse=record["primary"]["eval"]["mse"],primary_mean_function_mse=record["primary"]["eval"]["mean_function_mse"],
                    instant_mse_delta=record["initial"]["eval"]["mse"]-w["parent_eval"]["mse"],
                    same_updates_mse=None if record["same_updates"] is None else record["same_updates"]["eval"]["mse"],
                    width=record["width"],primary_steps=record["primary_steps"],
                    complete_seconds=record["actual_complete_seconds"],budget_seconds=record["target_complete_seconds"],
                    excess_seconds=record["boundary_excess_seconds"],research_updates=record["actual_fit_updates"]))
            result["checks"].append(dict(phase=phase,world=w["id"],saved_risks="pass",matrix_direction="pass",audit_fixed_direction="pass",paired_batch_rng="pass"))
    for width in (2,8):
        for sigma in (.05,.5):
            worlds=[w for w in eval_worlds if w["teacher_width"]==width and w["sigma"]==sigma]
            key=f"h{width}_sigma{sigma}"
            means={a:float(np.mean([w["arms"][a]["primary"]["eval"]["mse"] for w in worlds])) for a in run.ARMS}
            clean={a:float(np.mean([w["arms"][a]["primary"]["eval"]["mean_function_mse"] for w in worlds])) for a in run.ARMS}
            same={a:float(np.mean([w["arms"][a]["same_updates"]["eval"]["mse"] for w in worlds])) for a in run.ARMS if a!="fixed5"}
            result["conditions"][key]=dict(primary_means=means,mean_function_means=clean,same_updates_means=same,
                train_lambda=[w["selection"]["eigenvalue"] for w in worlds],
                audit_lambda=[w["direction_audit"]["audit_y"]["mean"] for w in worlds],
                audit_se=[w["direction_audit"]["audit_y"]["se"] for w in worlds],
                audit_upper_below_zero=sum(w["direction_audit"]["audit_y"]["normal_description"][1]<0 for w in worlds),
                train_instant_delta=[w["arms"]["ssd"]["initial"]["train"]["mse"]-w["parent_train"]["mse"] for w in worlds],
                eval_instant_delta=[w["arms"]["ssd"]["initial"]["eval"]["mse"]-w["parent_eval"]["mse"] for w in worlds],
                predicted_train_mse_delta=[run.CFG["epsilon"]**2*w["selection"]["eigenvalue"] for w in worlds],
                parent_final_gradient=[w["parent"]["trace"][-1]["gradient_norm"] for w in worlds],
                parent_trace_train_mse=[{r["step"]:r["train_mse"] for r in w["parent"]["trace"]} for w in worlds])
    for control in reports["eval"]["negative_controls"]:
        z=np.load(HERE/"eval"/(control["id"]+".npz"))
        parent={k:z[f"oracle_parent__{k}"] for k in ("theta","a","c")}
        child={k:z[f"split__{k}"] for k in parent}
        assert np.array_equal(core.predict(parent,z["x_eval"]),z["mu_eval"])
        assert control["parent_eval"]["mean_function_mse"]==0
        v=z["ssd_vector"];j=control["selected_node"]
        clean_matrix=core.splitting_matrices(parent,z["x_audit"],z["mu_audit"])
        assert np.max(np.abs(clean_matrix))==0
        clean_mse=float(np.mean((core.predict(child,z["x_eval"])-z["mu_eval"])**2))
        assert abs(clean_mse-control["split_eval"]["mean_function_mse"])<1e-12 and clean_mse>=0
        result["negative_controls"].append(dict(id=control["id"],sigma=control["sigma"],train_lambda=control["train_eigenvalue"],
            audit_lambda=control["direction_audit"]["audit_y"]["mean"],audit_se=control["direction_audit"]["audit_y"]["se"],
            train_mse_delta=control["split_train"]["mse"]-control["parent_train"]["mse"],
            eval_noisy_mse_delta=control["split_eval"]["mse"]-control["parent_eval"]["mse"],
            eval_mean_function_mse_delta=clean_mse))
    def corr(x,y):
        return float(np.corrcoef(x,y)[0,1]) if np.std(x)>0 and np.std(y)>0 else None
    for width in (2,8):
        ws=[w for w in eval_worlds if w["teacher_width"]==width]
        x=[w["selection"]["eigenvalue"] for w in ws]
        result[f"descriptive_association_h{width}"]=dict(points=8,independent_blocks=4,
            train_lambda_to_audit_lambda=corr(x,[w["direction_audit"]["audit_y"]["mean"] for w in ws]),
            train_prediction_to_eval_instant_delta=corr(x,[w["arms"]["ssd"]["initial"]["eval"]["mse"]-w["parent_eval"]["mse"] for w in ws]),
            train_lambda_to_same_updates_ssd_minus_random=corr(x,[w["arms"]["ssd"]["same_updates"]["eval"]["mse"]-w["arms"]["random_split"]["same_updates"]["eval"]["mse"] for w in ws]),
            train_lambda_to_complete_time_ssd_minus_continue=corr(x,[w["arms"]["ssd"]["primary"]["eval"]["mse"]-w["arms"]["continue4"]["primary"]["eval"]["mse"] for w in ws]))
    worlds=[w for r in reports.values() for w in r["worlds"]]
    arms=[a for w in worlds for a in w["arms"].values()]
    result["costs"]=dict(phase_numeric_seconds={p:r["numeric_lock_seconds"] for p,r in reports.items()},
        phase_subprocess_seconds={p:json.loads((HERE/p/"execution.json").read_text())["subprocess_wall_seconds"] for p in reports},
        learner_paths=len(worlds)*(1+len(run.ARMS)),worlds=len(worlds),negative_controls=8,
        actual_updates=sum(w["parent"]["actual_updates"] for w in worlds)+sum(a["actual_fit_updates"] for a in arms),
        actual_fit_seconds=sum(w["parent"]["actual_fit_seconds"] for w in worlds)+sum(a["actual_fit_seconds"] for a in arms),
        selection_seconds=sum(w["selection"]["seconds"] for w in worlds),
        diagnostic_extra_updates=sum(a["additional_after_primary_updates"] for a in arms),
        mean_eval_anchor=float(np.mean([w["anchor_seconds"] for w in eval_worlds])),
        max_eval_boundary_excess=max(a["boundary_excess_seconds"] for w in eval_worlds for a in w["arms"].values()),
        max_eval_boundary_excess_ratio=max(a["boundary_excess_ratio"] for w in eval_worlds for a in w["arms"].values()),
        eval_step_ranges={a:[min(w["arms"][a]["primary_steps"] for w in eval_worlds),max(w["arms"][a]["primary_steps"] for w in eval_worlds)] for a in run.ARMS},
        max_peak_rss_bytes=max(r["peak_rss_bytes"] for r in reports.values()))
    result["gate"]=reports["eval"]["gate"]
    with open(HERE/"actions.csv","w") as f:
        writer=csv.DictWriter(f,fieldnames=all_rows[0]);writer.writeheader();writer.writerows(all_rows)
    result["analysis_compute_before_plot_seconds"]=time.perf_counter()-started
    # Standard plotting, all within this same numerical process and lock.
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig,axes=plt.subplots(1,2,figsize=(11.5,4.4),layout="constrained")
    colors={2:"#5086a7",8:"#9b4d85"}
    for width in (2,8):
        for sigma in (.05,.5):
            ws=[w for w in eval_worlds if w["teacher_width"]==width and w["sigma"]==sigma]
            axes[0].scatter([w["selection"]["eigenvalue"] for w in ws],
                [w["direction_audit"]["audit_y"]["mean"] for w in ws],
                marker="o" if sigma==.05 else "^",color=colors[width],s=36,label=f"Teacher {width}, noise {sigma}")
    controls=result["negative_controls"]
    axes[0].scatter([c["train_lambda"] for c in controls],[c["audit_lambda"] for c in controls],
                    marker="x",color="#aa7226",s=44,label="True-parent noise control")
    axes[0].axhline(0,lw=.8,color="#777777");axes[0].axvline(0,lw=.8,color="#777777")
    axes[0].set(xlabel="Training-selected splitting eigenvalue",ylabel="Independent audit curvature, frozen direction",
                title="Direction transfer and noise-only selections")
    axes[0].legend(frameon=False,fontsize=8)
    blocks=reports["eval"]["gate"]["per_block"]
    names=["Continue 4","Random split","Zero clone","Random birth","Fixed 5"]
    for i,arm in enumerate(run.ARMS[1:]):
        differences=[b["ssd"]-b[arm] for b in blocks.values()]
        axes[1].scatter([i-.12+j*.08 for j in range(4)],differences,color="#9b4d85",s=32)
        axes[1].scatter(i,float(np.mean(differences)),marker="_",s=190,color="black")
    axes[1].axhline(0,lw=.8,color="#777777")
    axes[1].axhline(-.005,lw=.8,ls="--",color="#999999",label="Absolute gate only: -0.005")
    axes[1].set_xticks(range(5),names,rotation=20)
    axes[1].set(ylabel="SSD minus comparator eval MSE",title="Complete-time endpoint: teacher 8, both noises\nDots = four blocks; bar = mean; lower favors SSD")
    axes[1].legend(frameon=False,fontsize=8)
    for ax in axes:
        ax.spines[["top","right"]].set_visible(False);ax.grid(axis="y",alpha=.13)
    fig.suptitle("J1 · One symmetric 4→5 split · Frozen exploratory protocol",fontsize=12)
    fig.savefig(HERE/"summary.png",dpi=180);plt.close(fig)
    result["status"]="verified"
finally:
    result["numeric_lock_seconds"]=time.perf_counter()-started
    fcntl.flock(lock,fcntl.LOCK_UN);lock.close()
result["cumulative_numeric_seconds"]=sum(r["numeric_lock_seconds"] for r in reports.values())+result["numeric_lock_seconds"]
result["artifact_bytes_before_final_write"]=sum(p.stat().st_size for p in HERE.rglob("*") if p.is_file())
assert result["cumulative_numeric_seconds"]<=300 and result["artifact_bytes_before_final_write"]<128*1024**2
(OUT/"results.json").write_text(json.dumps(result,indent=2))
print(json.dumps({k:v for k,v in result.items() if k not in ("checks","conditions")},indent=2))
print("CONDITION MEANS",json.dumps(result["conditions"],indent=2))
