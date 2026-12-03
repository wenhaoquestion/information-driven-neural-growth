"""Three frozen functions after each original Chief Sealth split closure. Run after the issue receipt."""
from collections import Counter, defaultdict
import csv
from datetime import datetime
import gzip
from hashlib import sha256
import json
from math import log
from pathlib import Path
from time import perf_counter

import numpy as np

HERE = Path(__file__).resolve().parent
EVAL = HERE.parent / "evaluation"
CLOCKS = {"delayed": 2, "prompt": 1}
ARMS = ("guarded", "unguarded")
ROLE_KEYS = {"I": "incumbent_tree", "P": "parent_tree", "T": "nominee_tree"}
SERVICE = {"I": "m_inc", "P": "m_parent", "T": "m_tree"}
GRID = (-1.5, -1., -.5, -.25, -.125, 0., .125, .25, .5, 1., 1.5)
SCORING = ("all", "quiet", "busy")
WORK = ("rankings", "ranked_candidates", "candidate_score_rows", "fit_a_rows", "original_a_score_rows",
        "comparison_loss_rows", "parent_comparison_loss_rows", "matched_service_loss_slots")
FILES = ("issues.jsonl.gz", "panels.csv.gz", "commitments.jsonl.gz", "split_service.csv.gz", "work.json")


def read(path):
    return json.loads(path.read_bytes())


def file_sha(path):
    with path.open("rb") as stream:
        return sha256_stream(stream)


def sha256_stream(stream):
    digest = sha256()
    while chunk := stream.read(2**20):
        digest.update(chunk)
    return digest.hexdigest()


def csv_rows(path):
    with gzip.open(path, "rt", newline="") as stream:
        yield from csv.DictReader(stream)


def json_rows(path):
    with gzip.open(path, "rt") as stream:
        for line in stream:
            yield json.loads(line)


def digest(values, dtype):
    return sha256(np.asarray(values, dtype=dtype).tobytes()).hexdigest()


def freeze(t):
    return tuple(freeze(v) if isinstance(v, list) else v for v in t)


def north(tree, m, x):
    # Select a frozen leaf independently of the model's own router.
    def index(node):
        if node[0] == 0:
            return node[1]
        assert node[0] == 1
        return np.where(x[:, node[1]], index(node[3]), index(node[2]))

    idx = np.broadcast_to(index(tree), m.shape)
    use = idx != 5
    p = m.copy()
    num = m[use] * np.exp(np.array(GRID)[idx[use]])
    p[use] = num / ((1. - m[use]) + num)
    return np.clip(p, np.nextafter(0., 1.), np.nextafter(1., 0.))


def roles(rev):
    g, d, p = (rev[k] for k in ("gain_ti", "gain_tp", "gain_pi"))
    assert abs(g - d - p) < 1e-9
    fallback = "P" if p >= log(20) else "I"
    out = {"unguarded": "T" if g >= log(20) else fallback,
           "guarded": "T" if g >= log(20) and d >= log(10) else fallback}
    return out


def contents():
    receipt_file = EVAL / "execution_receipt.json"
    if not receipt_file.is_file():
        raise SystemExit("Waiting for evaluation/execution_receipt.json. No numerical ledgers opened.")
    receipt = read(receipt_file)
    assert receipt["status"] == "passed"
    hashes = {name: file_sha(EVAL / name) for name in FILES}
    assert all(receipt["sha256"][name] == h for name, h in hashes.items())
    src = EVAL / "source"
    verification = read(src / "source_verification.json")
    assert verification["status"] == "passed"
    hashes["source/assessment.csv.gz"] = file_sha(src / "assessment.csv.gz")
    assert hashes["source/assessment.csv.gz"] == verification["files"]["assessment.csv.gz"]["sha256"]
    hashes["execution_receipt.json"] = file_sha(receipt_file)
    hashes["source/source_verification.json"] = file_sha(src / "source_verification.json")
    commits = {(r["clock"], r["origin"]): r for r in json_rows(EVAL / "commitments.jsonl.gz") if r["kind"] == "issue"}
    issue = {}
    services = {}
    closures = []
    for r in json_rows(EVAL / "issues.jsonl.gz"):
        c, t = r["clock"], r["block"]
        assert r["scenario"] == "permanent"
        if r["kind"] == "issue":
            assert (c, t) not in issue
            issue[c, t] = r
            assert r["issue_commit"] == commits[c, t]["sha256"]
            for arm in ARMS:
                for s in r["arms"][arm]["service_comparisons"]:
                    if s["source"] == "warm":
                        continue
                    key = (c, arm, s["origin"])
                    assert s["block_id"] == t and key not in services
                    services[key] = s
        for arm in ARMS:
            release = r["release"].get(arm)
            v = release and release["review"]
            if v and v["edit"] == "split":
                assert 36 <= v["origin"] <= 83 and v["terminal"] == (r["kind"] == "terminal")
                assert v["block_id"] == r["due"]
                closures.append((c, arm, t, v))

    labels = {r["timestamp"]: {"": -1, "1": 1, "0": 0}[r["north"]]
              for r in csv_rows(src / "assessment.csv.gz") if r["timestamp"][:4] >= "2017"}
    assert len(labels) == 35056
    panels = defaultdict(list)
    for r in csv_rows(EVAL / "panels.csv.gz"):
        if r["phase"] == "scored":
            assert r["scenario"] == "permanent"
            panels[r["clock"], int(r["block"])].append((r["timestamp"], *(float(r["m_"+a]) for a in ("base", *ARMS))))
    assert set(panels) == {(c, t) for c in CLOCKS for t in range(36, 84)}
    for k, rows in panels.items():
        stamps, *cols = zip(*rows)
        p = {a: np.asarray(x) for a, x in zip(("base", *ARMS), cols, strict=True)}
        dates = [datetime.fromisoformat(s) for s in stamps]
        hour = np.array([d.hour for d in dates])
        day = np.array([d.weekday() for d in dates])
        x = np.column_stack((hour[:, None] >= np.arange(1, 24), day < 5, day == 5, day == 6))
        audit = np.array([sha256(("R22-north-audit|" + s[:10]).encode()).digest()[0] < 64 for s in stamps])
        y = np.array([labels[s] for s in stamps], dtype=np.int8)
        assert digest(x, "i1") == commits[k]["features_sha256"]
        assert digest(p["base"], ">f8") == commits[k]["original_m_sha256"]
        assert all(digest(p[a], ">f8") == commits[k]["arm_m_sha256"][a] for a in ARMS)
        panels[k] = dict(stamps=stamps, m=p["base"], x=x, y=y, audit=audit, served={a: p[a] for a in ARMS})
    for t in range(36, 84):
        assert panels["delayed", t]["stamps"] == panels["prompt", t]["stamps"]
    assert set(labels) == {s for t in range(36, 84) for s in panels["prompt", t]["stamps"]}
    first = defaultdict(list)
    for row in csv_rows(EVAL / "split_service.csv.gz"):
        if row["arm"] in ARMS and row["source"] != "warm":
            key = (row["clock"], row["arm"], int(row["origin"]))
            s = services[key]
            assert (s["source"], s["block_id"], s["decision_role"]) == (row["source"], int(row["block"]), row["decision_role"])
            first[key].append((row["timestamp"], *(float(row[k]) for k in (*SERVICE.values(), "m_served"))))
    assert set(services) == set(first)
    work = read(EVAL / "work.json")["scenarios"]["permanent"]["clocks"]
    return hashes, issue, services, closures, panels, first, work


def score(panel, pred, actions):
    y, audit = panel["y"], panel["audit"]
    known = audit & (y >= 0)
    result = dict(intended=len(y), audit_intended=int(audit.sum()), missing=int((audit & ~known).sum()))
    for k in SCORING:
        use = known if k == "all" else known & (y == int(k == "busy"))
        values = {r: np.where(y[use] == 1, -np.log(p[use]), -np.log1p(-p[use])) for r, p in pred.items()}
        raw = {r: v.sum().item() for r,v in values.items()}
        g = {a+b: (values[b]-values[a]).sum().item() for a, b in (("T","I"),("T","P"),("P","I"))}
        assert abs(g["TI"]-g["TP"]-g["PI"]) < 1e-10
        G, U = actions["guarded"], actions["unguarded"]
        result[k] = dict(n=int(use.sum()), loss=raw, gain=g,
                         guarded_loss=raw[G], unguarded_loss=raw[U],
                         guard_gain=(values[U]-values[G]).sum().item())
    return result


def totals(leads):
    out = {k: sum(row["score"][k] for row in leads) for k in ("intended", "audit_intended","missing")}
    for k in SCORING:
        parts = [r["score"][k] for r in leads]
        out[k] = {s: sum(p[s] for p in parts) for s in ("n", "guarded_loss", "unguarded_loss", "guard_gain")}
        out[k]["gain"] = {g: sum(p["gain"][g] for p in parts) for g in ("TI", "TP", "PI")}
        out[k]["loss"] = {g: sum(p["loss"][g] for p in parts) for g in ROLE_KEYS}
        if out[k]["n"] == 0:
            out[k].update(guarded_loss=None, unguarded_loss=None, guard_gain=None,
                          loss=dict.fromkeys(ROLE_KEYS), gain=dict.fromkeys(("TI", "TP", "PI")))
    return out


def coverage(leads, panels):
    # The exact same physical timestamp appears in both clocks within a block.
    multi = Counter(r["block"] for r in leads)
    out = {}
    for name in ("intended", "audit_intended", "held_known"):
        freq = Counter()
        for t, times in multi.items():
            p = panels["prompt",t]
            n = {"intended":len(p["y"]), "audit_intended":int(p["audit"].sum()),
                 "held_known":int((p["audit"] & (p["y"] >= 0)).sum())}[name]
            freq[times] += n
        visits, unique = sum(m*n for m,n in freq.items()), sum(freq.values())
        out[name] = dict(visits=visits, unique=unique, repeat_visits=visits-unique,
                         unique_revisited=unique-freq[1], multiplicity=dict(sorted(freq.items())))
    return out


def build():
    hashes, issue, services, closed, panels, first, work = contents()
    cases, leads = [], []
    cache = {}
    checked = set()
    for c, arm, close, v in closed:
        o = v["origin"]
        k = (c, arm, o)
        trees = {r: v[f] for r, f in ROLE_KEYS.items()}
        nomination = issue[c, o]["arms"][arm]["ranking"]
        assert nomination["edit"] == "split" and nomination["incumbent_tree"] == trees["I"]
        assert nomination["winner_tree"] == trees["T"] and nomination["parent_tree"] == trees["P"]
        assert max(nomination["history_block_ids"]) <= o-CLOCKS[c]
        terminal = v["terminal"]
        decision = v["decision_role"]
        actions = None if v["reason"] == "terminal_censored" else roles(v)
        if actions:
            assert all(actions[a] == v["dispositions"][a] for a in ARMS) and decision == actions[arm]
        else:
            assert terminal and decision == "censored"
        s = services.get(k)
        assert (s is None) == terminal
        start = s["block_id"] if s else None
        if not terminal:
            assert start == close == v["block_id"] + CLOCKS[c] and start > o
            assert s["decision_role"] == decision and s["source"] == {"I":"retained", "P":"fallback", "T":"confirmed"}[decision]
            assert v["effective_issue_id"] == (None if decision == "I" else start)
            assert all(s[f] == trees[r] for r, f in ROLE_KEYS.items())
            assert s["served_tree"] == trees[decision]
        else:
            assert not v["installed"] and v["effective_issue_id"] is None
        horizon = 0 if terminal else min(3, 84-start)
        case = dict(clock=c, arm=arm, origin=o, origin_month=issue[c,o]["month"], trees=trees, reason=v["reason"],
                    terminal=terminal, confirmation_blocks_used=v["panels_used"], last_confirmation_block=v["block_id"],
                    confirmation_known_north=v["cumulative_known_a"], ranking_candidates=nomination["candidate_count"],
                    ranking_history_blocks=nomination["history_block_ids"], confirmation_gain={g:v["gain_"+g.lower()] for g in ("TI","TP","PI")},
                    actions=actions, actual_role=decision, first_deployable_block=start, native_effective_install_id=v["effective_issue_id"],
                    horizon=horizon, leads=[])
        for j in range(horizon):
            t = start+j
            panel = panels[c,t]
            pred = {}
            for r, tree in trees.items():
                key = (c, t, freeze(tree))
                if key not in cache:
                    cache[key] = north(tree, panel["m"], panel["x"])
                pred[r] = cache[key]
            same_tree = trees[decision] == issue[c,t]["arms"][arm]["tree"]
            same_rows = (pred[decision] == panel["served"][arm])
            if same_tree:
                assert np.all(same_rows)
            if j == 0:
                assert same_tree and np.all(same_rows)
                stamps, *cols = zip(*first[k])
                assert stamps == panel["stamps"]
                for col, vref in zip(cols, (*pred.values(), panel["served"][arm]), strict=True):
                    assert np.array_equal(col, vref)
                checked.add(k)
            row = dict(lead=j+1, block=t, month=issue[c,t]["month"], selected_tree_still_actual=same_tree,
                       actual_selected_probability_disagreements=int((~same_rows).sum()),
                       score=score(panel, pred, actions))
            case["leads"].append(row)
            leads.append((c,arm,case,row))
        cases.append(case)
    assert checked == set(services)
    groups = {}
    scopes = [(c,a) for c in CLOCKS for a in ARMS] + [(c,None) for c in CLOCKS] + [(None,None)]
    for c,a in scopes:
        key = "/".join(v for v in (c,a) if v) or "combined"
        rc = [u for u in cases if (not c or u["clock"]==c) and (not a or u["arm"]==a)]
        selected = [(cs,r) for clock,arm,cs,r in leads if (not c or clock==c) and (not a or arm==a)]
        relevant = [r for _, r in selected]
        group = dict(reviews=len(rc), terminal=sum(u["terminal"] for u in rc), terminal_reasons=dict(Counter(u["reason"] for u in rc if u["terminal"])),
                     horizon=dict(Counter(u["horizon"] for u in rc)), reasons=dict(Counter(u["reason"] for u in rc if not u["terminal"])),
                     served_roles=dict(Counter(u["actual_role"] for u in rc if not u["terminal"])), visits=len(relevant),
                     intended_rows_with_changed_actual_forecast=sum(r["actual_selected_probability_disagreements"] for r in relevant),
                     later_leads_different_actual_tree=sum(not r["selected_tree_still_actual"] for r in relevant),
                     zero_observed_leads=sum(not r["score"]["all"]["n"] for r in relevant),
                     coverage=coverage(relevant,panels), total=totals(relevant))
        group["by_lead"] = {str(j):totals([r for r in relevant if r["lead"]==j]) for j in (1,2,3)}
        group["by_original_role"] = {r: totals([lead for cs,lead in selected if cs["actual_role"]==r]) for r in ROLE_KEYS}
        for name in ("all_actions","divergent_only"):
            action = {}
            for u in rc:
                if u["terminal"]:
                    continue
                g, h = (u["actions"][k] for k in ARMS)
                if name == "divergent_only" and g == h:
                    continue
                tag = h+"→"+g
                action.setdefault(tag, []).append(u)
            group[name] = {tag:dict(reviews=len(vs),score=totals([r for u in vs for r in u["leads"]])) for tag,vs in action.items()}
        groups[key] = group

    operating = {}
    for c in CLOCKS:
        for a in ARMS:
            raw = work[c]["after_terminal"]["arms"][a]
            operating[c+"/"+a] = {p: {k: raw[p][k] for k in WORK} for p in ("cut_work","scored")}
    original_path = {}
    for c in CLOCKS:
        for a in ARMS:
            issued = [issue[c,t]["arms"][a] for t in range(36,84)]
            ranks = [m["ranking"] for m in issued if m["ranking"] is not None]
            for z in ranks:
                assert max(z["history_block_ids"]) <= z["block_id"]-CLOCKS[c]
            original_path[c+"/"+a] = dict(issues=len(issued), rankings=len(ranks),
                    rankings_with_known_north=sum(z["known_a_rows"] > 0 for z in ranks),
                    eligible_split_locations=sum(z["eligible_a_splits"] for z in ranks),
                    ranked_candidates=sum(z["candidate_count"] for z in ranks),
                    strict_edit_nominations=sum(bool(z["strict"]) for z in ranks),
                    split_nominations=sum(z["edit"]=="split" for z in ranks),
                    pre_issue_closures_any_edit=sum(bool(rec["release"][a] and rec["release"][a]["review"])
                                     for rec in issue.values() if rec["clock"]==c and rec["phase"]=="scored"),
                    held_north_intended=sum(int(panels[c,t]["audit"].sum()) for t in range(36,84)),
                    north_busy=sum(int((panels[c,t]["y"]==1).sum()) for t in range(36,84)),
                    north_quiet=sum(int((panels[c,t]["y"]==0).sum()) for t in range(36,84)),
                    held_north_busy=sum(int(((panels[c,t]["y"]==1) & panels[c,t]["audit"]).sum()) for t in range(36,84)),
                    held_north_quiet=sum(int(((panels[c,t]["y"]==0) & panels[c,t]["audit"]).sum()) for t in range(36,84)),
                    intended=sum(len(panels[c,t]["y"]) for t in range(36,84)))
    unique_role_rows = sum(len(z) for z in cache.values())
    total = groups["combined"]["total"]
    costs = dict(additional_commissions=0, additional_searches=0, distinct_clock_block_trees=len(cache),
                 routed_rows_after_caching=unique_role_rows,role_row_slots=3*total["intended"],
                 scored_role_row_slots=3*total["all"]["n"],first_receipt_panels_checked=len(checked),
                 first_receipt_hours_checked=sum(len(v) for v in first.values()),original_native=operating)
    return dict(input_sha256=hashes, gains="G(U,V)=L(V)-L(U), natural-log nats. guard_gain=L(unguarded action)-L(guarded action).",
                original_path=original_path, costs=costs, groups=groups, cases=cases)


def fixture():
    # Exercise the scoring arithmetic on five artificial hours, even when the real run has no nominee.
    base = np.array([.125, .55, .39, .61, .32])
    bits = np.array([[1], [0], [1], [0], [1]], dtype=bool)
    y = np.array([1, 0, -1, 1, 0])
    panel = dict(y=y, audit=np.array([1,1,1,0,1], dtype=bool))
    pred = {r: north(t, base, bits) for r,t in {"I":[0,5], "P":[0,4], "T":[1,0,[0,1],[0,7]]}.items()}
    assert np.array_equal(base, pred["I"])
    for i,p in enumerate(base):
        tilt = .25 if bits[i,0] else -1.
        assert abs(log(pred["T"][i]/(1-pred["T"][i])) - log(p/(1-p)) - tilt) < 1e-14
    for gains, expected in [((5., 1., 4.), ("P","T")), ((3.5,1.,2.5), ("I","T")),
                            ((6.,3.,3.), ("T","T")), ((1.,-3.,4.), ("P","P")),
                            ((-1.,1.,-2.), ("I","I"))]:
        actions = roles(dict(zip(("gain_ti","gain_tp","gain_pi"),gains)))
        assert tuple(actions[k] for k in ARMS) == expected
        r = score(panel,pred,actions)
        assert r["quiet"]["n"] == 2 and r["busy"]["n"] == 1 and r["missing"] == 1
        assert abs(r["all"]["guard_gain"] - sum(r[k]["guard_gain"] for k in ("quiet","busy"))) < 1e-14
        for k in SCORING:
            assert abs(r[k]["guard_gain"]-r[k]["unguarded_loss"]+r[k]["guarded_loss"]) < 1e-14
    assert totals([])["all"]["guard_gain"] is None
    d = coverage([{"block":36},{"block":36}],{("prompt",36):panel})
    assert d["held_known"]["visits"] == 6 and d["held_known"]["unique_revisited"] == 3
    return "passed"


if __name__ == "__main__":
    started = perf_counter()
    result = build()
    result["arithmetic_fixture"] = fixture()
    result["elapsed_seconds"] = round(perf_counter()-started, 3)
    HERE.joinpath("continuation_public.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    print(json.dumps(dict(original=result["original_path"], cases=len(result["cases"]), time=result["elapsed_seconds"])))
