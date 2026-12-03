#!/usr/bin/env python3
"""One fixed continuous-quadrature I1 check; no stochastic training/data."""
import os
for key in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[key] = "1"
import csv
import fcntl
import hashlib
import json
from pathlib import Path
import platform
import resource
import signal
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
PIVOT = HERE.parent
PROJECT = PIVOT.parents[1]
OUT = HERE/"numerical_check"
START = time.perf_counter(); CPU_START = time.process_time()
A0, W0, SIGMA = 1.2, 1.1, .7
DELTAS = [.1, .07, .05, .035, .025, .0175, .0125, .00875]
DEGREES = [256, 512]
RESULT = dict(task="P09-I1-SPLIT-EVIDENCE", status="created", parameters=dict(a0=A0,w0=W0,sigma=SIGMA),
    deltas=DELTAS, quadrature_degrees=DEGREES, random_data="none", seed="not applicable",
    command=".venv/bin/python research/pivot_20261024/I_split_evidence/check.py", failures=[])
ROWS, ITERATIONS, COEFFICIENTS, ARRAYS = [], [], [], {}


def control():
    for p in (PROJECT/"STOP.json", PIVOT/"STOP.json", PROJECT/"research/continuous_20261012/STOP.json"):
        if p.exists(): raise RuntimeError(f"STOP exists: {p}")
    state = json.loads((PIVOT/"THREADS.json").read_text())
    worker = next(w for w in state["workers"] if w["role"] == "E_trainable_barriers")
    if state.get("resume") != "RESUME09" or worker.get("task_id") != RESULT["task"]:
        raise RuntimeError("Current task/resume mismatch")
    if any(tag in value.lower() for value in (state["state"], worker["state"]) for tag in ("stop", "paus", "cancel")):
        raise RuntimeError("Current control forbids computation")
    return dict(state=state["state"], worker=worker["state"], task=worker["task_id"], current_plan=state["current_plan"])


def write_json(path, obj):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(obj, indent=2, ensure_ascii=False, allow_nan=False)+"\n")
    tmp.replace(path)


def write_csv(path, rows):
    if not rows: return
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)


def deadline(signum, frame): raise TimeoutError("I1 fixed first-check 28-second trigger")


def evaluate(p, delta, x, wt, y):
    a, w = p
    tp, tm = np.tanh((w+delta)*x), np.tanh((w-delta)*x)
    sp, sm = 1-tp*tp, 1-tm*tm
    h = .5*(tp+tm)
    hw = .5*x*(sp+sm)
    hww = -x*x*(tp*sp+tm*sm)
    residual = a*h-y
    J = np.column_stack((h, a*hw))
    gradient = J.T@(wt*residual)/SIGMA**2
    hessian = J.T@(wt[:, None]*J)
    cross = float(wt@(residual*hw)); ww = float(wt@(residual*a*hww))
    hessian += np.array([[0., cross], [cross, ww]])
    hessian /= SIGMA**2
    kl = float(wt@(residual*residual)/(2*SIGMA**2))
    return kl, gradient, hessian, residual


def run_degree(degree):
    control(); started = time.perf_counter()
    x, wt = np.polynomial.legendre.leggauss(degree); wt = wt/2
    tanh0 = np.tanh(W0*x); sech0 = 1-tanh0*tanh0; y = A0*tanh0
    J = np.column_stack((tanh0, A0*x*sech0))
    q = -A0*x*x*tanh0*sech0
    G = J.T@(wt[:, None]*J)
    h = J.T@(wt*q)
    b = -np.linalg.solve(G, h)
    normal = q+J@b
    C = float(wt@(normal*normal)/(2*SIGMA**2))
    fixed_C = float(wt@(q*q)/(2*SIGMA**2))
    coeff = dict(degree=degree, gram=G.tolist(), gram_eigenvalues=np.linalg.eigvalsh(G).tolist(),
        gram_condition=float(np.linalg.cond(G)), J_star_q=h.tolist(), profile_displacement_b=b.tolist(),
        C=C, fixed_parent_coefficient=fixed_C, q_normal_squared_norm=float(wt@(normal*normal)),
        projected_normal_orthogonality=float(np.linalg.norm(J.T@(wt*normal))))
    COEFFICIENTS.append(coeff)
    ARRAYS[f"x_{degree}"] = x; ARRAYS[f"weight_{degree}"] = wt
    ARRAYS[f"q_{degree}"] = q; ARRAYS[f"normal_{degree}"] = normal
    ARRAYS[f"J_{degree}"] = J
    p0 = np.array([A0,W0])
    for delta in DELTAS:
        control(); p = p0+b*delta**2; status="max_iterations"; accepted=0; rejected=0
        for iteration in range(50):
            kl, gradient, Hess, residual = evaluate(p,delta,x,wt,y)
            gradnorm=float(np.max(np.abs(gradient))); mineig=float(np.linalg.eigvalsh(Hess)[0])
            base = dict(degree=degree, delta=delta, iteration=iteration, a=float(p[0]),w=float(p[1]),
                kl=kl,gradient_inf=gradnorm,hessian_min_eigenvalue=mineig)
            if gradnorm<=1e-14:
                ITERATIONS.append(dict(**base, trial=-1, step_factor=0., candidate_a=None,candidate_w=None,
                    candidate_kl=None,accepted=False,reason="gradient_tolerance"))
                status="gradient_tolerance"; break
            step=np.linalg.solve(Hess,gradient)
            if float(np.max(np.abs(step)))<=1e-12:
                ITERATIONS.append(dict(**base, trial=-1,step_factor=0.,candidate_a=None,candidate_w=None,
                    candidate_kl=None,accepted=False,reason="step_tolerance"))
                status="step_tolerance"; break
            found=False
            for trial in range(16):
                factor=2.**(-trial); candidate=p-factor*step
                reason=None; ck=None
                if not np.isfinite(candidate).all(): reason="nonfinite_parameter"
                elif np.max(np.abs(candidate-p0))>.1: reason="outside_fixed_box"
                else:
                    ck, _, _, _ = evaluate(candidate,delta,x,wt,y)
                    if not np.isfinite(ck): reason="nonfinite_kl"
                    elif ck>kl: reason="kl_increase"
                good=reason is None
                ITERATIONS.append(dict(**base, trial=trial,step_factor=factor,candidate_a=float(candidate[0]),
                    candidate_w=float(candidate[1]),candidate_kl=ck,accepted=good,reason="accepted" if good else reason))
                if good:
                    p=candidate; accepted+=1; found=True; break
                rejected+=1
            if not found: status="backtracking_exhausted"; break
        kl, gradient, Hess, residual=evaluate(p,delta,x,wt,y)
        fixed_kl=evaluate(p0,delta,x,wt,y)[0]
        symmetry_error=float(np.max(np.abs(residual-evaluate(p,-delta,x,wt,y)[3])))
        row=dict(degree=degree,delta=delta,a=float(p[0]),w=float(p[1]),status=status,
            accepted_newton_steps=accepted,rejected_candidates=rejected,gradient_inf=float(np.max(np.abs(gradient))),
            hessian_min_eigenvalue=float(np.linalg.eigvalsh(Hess)[0]),kl=kl,kl_over_delta4=kl/delta**4,
            analytic_C=C,relative_coefficient_error=(kl/delta**4-C)/C,
            scaled_remainder=(kl-C*delta**4)/delta**6,
            displacement_a_over_delta2=float((p[0]-A0)/delta**2),displacement_w_over_delta2=float((p[1]-W0)/delta**2),
            displacement_coefficient_error=float(np.linalg.norm((p-p0)/delta**2-b)),
            fixed_parent_kl_over_delta4=fixed_kl/delta**4,fixed_parent_coefficient=fixed_C,
            max_parameter_offset=float(np.max(np.abs(p-p0))),symmetry_max_error=symmetry_error)
        ROWS.append(row)
        assert np.isfinite(kl) and np.max(np.abs(p-p0))<=.1
        assert symmetry_error<1e-14
    coeff["degree_wall_seconds"]=time.perf_counter()-started


def main():
    global np
    RESULT["control_at_start"]=control(); OUT.mkdir(exist_ok=False)
    RESULT.update(source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        protocol_sha256=hashlib.sha256((HERE/"protocol.md").read_bytes()).hexdigest(),
        environment=dict(python=sys.version,executable=sys.executable,platform=platform.platform(),
            thread_limits={k:os.environ[k] for k in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","MKL_NUM_THREADS","VECLIB_MAXIMUM_THREADS","NUMEXPR_NUM_THREADS","BLIS_NUM_THREADS")}))
    write_json(OUT/"results.json",RESULT)
    lock=(PIVOT/"TRAINING.lock").open("a+b")
    try: fcntl.flock(lock.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
    except BlockingIOError:
        RESULT["status"]="lock_busy_no_numeric_work";write_json(OUT/"results.json",RESULT);return 75
    begin=time.perf_counter();signal.signal(signal.SIGALRM,deadline);signal.setitimer(signal.ITIMER_REAL,28)
    try:
        import numpy as np
        RESULT["environment"]["numpy"]=np.__version__; RESULT["status"]="running"
        for degree in DEGREES: run_degree(degree)
        convergence=all(abs(r["relative_coefficient_error"])<=.02 for r in ROWS if r["delta"] in DELTAS[-2:])
        degree_C_error=abs(COEFFICIENTS[0]["C"]-COEFFICIENTS[1]["C"])/COEFFICIENTS[1]["C"]
        solver_success=all(r["status"] in ("gradient_tolerance","step_tolerance") for r in ROWS)
        paired=[]
        for delta in DELTAS:
            l,r=[row for row in ROWS if row["delta"]==delta]
            paired.append(dict(delta=delta,absolute_KL_difference=abs(l["kl"]-r["kl"]),
                               relative_KL_difference=abs(l["kl"]-r["kl"])/r["kl"],
                               parameter_linf_difference=max(abs(l["a"]-r["a"]),abs(l["w"]-r["w"]))))
        RESULT.update(coefficients=COEFFICIENTS,quadrature_comparison=paired,
            checks=dict(solver_success=solver_success,last_two_delta_coefficient_within_2pct=convergence,
                relative_C_degree_difference=degree_C_error,degree_C_within_1e_7=degree_C_error<=1e-7),
            status="passed" if solver_success and convergence and degree_C_error<=1e-7 else "check_failed",
            interpretation="Deterministic continuous quadrature check; does not prove nondegeneracy, integral powers, or empirical evidence.")
    except BaseException as exc:
        RESULT["status"]="failed_or_interrupted";RESULT["failures"].append(dict(exception=repr(exc),traceback=traceback.format_exc()))
        raise
    finally:
        signal.setitimer(signal.ITIMER_REAL,0)
        write_csv(OUT/"profile.csv",ROWS);write_csv(OUT/"iterations.csv",ITERATIONS)
        if "np" in globals(): np.savez_compressed(OUT/"quadrature_arrays.npz",**ARRAYS)
        RESULT["coefficients"]=COEFFICIENTS
        RESULT["numeric_seconds"]=time.perf_counter()-begin
        fcntl.flock(lock.fileno(),fcntl.LOCK_UN);lock.close()
        RESULT["process_wall_before_final_json"]=time.perf_counter()-START
        RESULT["process_cpu_before_final_json"]=time.process_time()-CPU_START
        RESULT["peak_rss_native"]=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        RESULT["peak_rss_unit"]="bytes" if sys.platform=="darwin" else "KiB"
        RESULT["output_bytes_before_final_json"]=sum(p.stat().st_size for p in OUT.rglob("*") if p.is_file())
        write_json(OUT/"results.json",RESULT)
        print(json.dumps({k:RESULT.get(k) for k in ("status","numeric_seconds","checks","output_bytes_before_final_json")}),flush=True)
    return 0


if __name__=="__main__":sys.exit(main())
