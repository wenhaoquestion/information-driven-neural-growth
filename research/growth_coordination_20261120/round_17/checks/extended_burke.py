"""Follow each separately frozen R16 Burke nominee through available 2025 confirmation releases."""

import argparse
import csv
import gzip
import hashlib
import json
import math
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path


HERE=Path(__file__).resolve().parent
R16=HERE.parent.parent/"round_16"
DATA=R16/"evaluation"
NOMINEES=R16/"checks"/"amplitude_replay.json"
T=math.log(10)
MONTHS=tuple(f"2025-{n:02d}" for n in range(1,13))
DAYS=("weekday","saturday","sunday")
DELAY={"delayed":2,"prompt":1}


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream,"sha256").hexdigest()


def load():
    source=json.loads(NOMINEES.read_bytes())
    receipt=json.loads((DATA/"execution_receipt.json").read_bytes())
    hashes={path:sha(DATA/path) for path in ("panels.csv.gz","issues.jsonl.gz")}
    assert all(val==receipt["sha256"][key]==source["sha256"][key] for key,val in hashes.items())
    releases=defaultdict(dict)
    with gzip.open(DATA/"issues.jsonl.gz","rt") as stream:
        for row in map(json.loads,stream):
            due=row["due"]
            if due is None or due<96:
                continue
            clock=row["clock"]
            assert due not in releases[clock] and row["kind"] in ("issue","terminal")
            before=None if row["kind"]=="terminal" else row["month"]
            if before:
                assert before==MONTHS[due-96+DELAY[clock]]
            releases[clock][due]=before
    grid=defaultdict(Counter)
    with gzip.open(DATA/"panels.csv.gz","rt",newline="") as stream:
        for row in csv.DictReader(stream):
            if row["phase"]!="scored":
                continue
            q=float(row["p_base"])
            assert 0<q<1 and float(row["p_flat"])==q and row["month"] in MONTHS
            t=datetime.fromisoformat(row["timestamp"])
            day=DAYS[max(0,t.weekday()-4)]
            direction={"north":1,"south":-1}[row["direction"]]
            y=None if row["y"]=="" else int(row["y"])
            assert y in (None,0,1)
            grid[row["clock"],row["month"]][(t.hour,day,direction,q,y)]+=1
    for c in DELAY:
        assert sorted(releases[c])==list(range(96,108))
        assert sum(v.total() for (clock,m),v in grid.items() if clock==c)==17516
    return source,releases,grid,dict(**hashes,nominees=sha(NOMINEES),execution_receipt=sha(DATA/"execution_receipt.json"))


def gain_block(counts,trip,beta):
    cut,target,north=trip
    assert north=="north" and cut in range(1,24) and target in DAYS and 0<abs(beta)<=1
    observed,missing_min=[],[]
    unknown=0
    for (h,day,direction,q,y),n in counts.items():
        x=(1 if h>=cut else -1)*(1 if day==target else -1)*direction
        shift=x*beta
        g0=-math.log1p(q*math.expm1(shift))
        if y is None:
            unknown+=n
            missing_min.append(n*(g0+min(0.,shift)))
        else:
            observed.append(n*(g0+y*shift))
    low=math.fsum(missing_min)
    return dict(known_gain=math.fsum(observed),missing_min_gain=low,missing_count=unknown,
                missing_max_gain=low+unknown*abs(beta),known_count=counts.total()-unknown)


def observed(blocks,horizon,delay):
    cumulative=[]
    for b in blocks[:horizon]:
        cumulative.append(b["known_gain"])
        g=math.fsum(cumulative)
        # Every study month has valid rows, including those released at the end.
        assert b["known_count"]>0
        if g>=T or g<=-T:
            status="upper" if g>=T else "lower"
            break
    else:
        status="hold" if len(blocks)>=horizon else "censored"
    end=blocks[len(cumulative)-1]
    before=end["released_before_issue"]
    shadow_panels=min(horizon,len(blocks),len(cumulative)+delay-1)
    return dict(status=status,evidence_panels=len(cumulative),confirmation_month=end["evidence_month"],
                cumulative_known_gain=math.fsum(cumulative),released_before_issue=before,
                terminal_release=(before is None),future_issues_from_receipt=(13-int(before[-2:]) if before else 0),
                shadow_panels_if_started_alone=shadow_panels,pipelined_unused=shadow_panels-len(cumulative),
                could_serve=(status=="upper" and before is not None))


def completion(rows, horizon, blocks):
    at=rows[:horizon]
    outcomes=[]
    for label in ("upper","lower"):
        if any(r[label] for r in at):
            outcomes.append(label)
    if at[-1]["alive"]:
        outcomes.append("hold" if len(blocks)>=horizon else "censored")
    assert outcomes
    return dict(possible=outcomes,robust=outcomes[0] if len(outcomes)==1 else None,
                guaranteed_no_acceptance="upper" not in outcomes,
                possible_service=any(r["upper"] and blocks[i]["released_before_issue"] is not None for i,r in enumerate(at)),
                guaranteed_service=(outcomes==["upper"] and all(blocks[i]["released_before_issue"] is not None
                                    for i,r in enumerate(at) if r["upper"])),
                first_upper_releases=[r["release"] for r in at if r["upper"]],
                first_lower_releases=[r["release"] for r in at if r["lower"]],
                survives_available_releases=bool(at[-1]["alive"]))


def summarize(events,h):
    known=[r["known"][h] for r in events]
    full=[r["completion"][h] for r in events]
    return dict(starts=len(events),full_horizon_confirmations_available=sum(len(r["blocks"])>=h for r in events),
        full_horizon_released_before_another_issue=sum(len(r["blocks"])>=h and r["blocks"][h-1]["released_before_issue"] is not None for r in events),
        known_evidence_panels_across_overlapping_starts=sum(r["evidence_panels"] for r in known),
        shadow_panels_across_overlapping_starts=sum(r["shadow_panels_if_started_alone"] for r in known),
        pipelined_unused_across_overlapping_starts=sum(r["pipelined_unused"] for r in known),
        known_first_dispositions=dict(Counter(r["status"] for r in known)),
        known_upper_before_future_issue=sum(r["could_serve"] for r in known),
        known_terminal_dispositions=dict(Counter(r["status"] for r in known if r["terminal_release"])),
        known_first_upper_releases=dict(Counter(r["evidence_panels"] for r in known if r["status"]=="upper")),
        known_first_lower_releases=dict(Counter(r["evidence_panels"] for r in known if r["status"]=="lower")),
        completion_robust_dispositions=dict(Counter(r["robust"] or "ambiguous" for r in full)),
        under_some_completion_can_accept=sum("upper" in r["possible"] for r in full),
        under_some_completion_can_reject=sum("lower" in r["possible"] for r in full),
        under_some_completion_can_survive=sum(r["survives_available_releases"] for r in full),
        all_completions_preclude_acceptance=sum(r["guaranteed_no_acceptance"] for r in full),
        all_completions_can_serve=sum(r["guaranteed_service"] for r in full),
        some_completion_can_serve=sum(r["possible_service"] for r in full))


def main(known_only):
    source,releases,grid,hashes=load()
    if not known_only:
        from first_crossing import reachable
        hashes["first_crossing_solver"]=sha(HERE/"first_crossing.py")
    clocks={}
    for c,delay in DELAY.items():
        events=[]
        for s,r in enumerate(source["clocks"][c]["months"]):
            assert MONTHS[s]==r["month"] and r["block"]==96+s
            beta=r["coefficient"]
            events.append(event:=dict(start=MONTHS[s],triple=r["nominated_triple"],coefficient=beta))
            blocks=[]
            for i in range(s,min(s+8,len(MONTHS))):
                m=MONTHS[i]
                b=gain_block(grid[c,m],r["nominated_triple"],beta)
                blocks.append(dict(evidence_month=m,released_before_issue=releases[c][96+i],**b))
            first=blocks[0]
            old=r["scored"]
            assert abs(first["known_gain"]+old["nominated_minus_empty"])<1e-9
            assert abs(first["known_gain"]+first["missing_min_gain"]+old["upper_nats"])<1e-9
            assert abs(first["known_gain"]+first["missing_max_gain"]+old["lower_nats"])<1e-9
            event.update(blocks=blocks,known={h:observed(blocks,h,delay) for h in (1,8)})
            if not known_only:
                tuples=[(b["known_gain"],b["missing_min_gain"],b["missing_count"]) for b in blocks]
                path=reachable(tuples,abs(beta),horizon=8)
                assert 0<len(path)<=len(blocks) and [z["release"] for z in path]==list(range(1,len(path)+1))
                if len(path)<len(blocks):
                    assert not path[-1]["alive"]
                    path.extend(dict(release=i+1,upper=False,lower=False,alive=False) for i in range(len(path),len(blocks)))
                # Extremal and middle-lattice completions must have their first passage in the reachable set.
                for pick in (lambda m:0,lambda m:m//2,lambda m:m):
                    gains=[]
                    for i,(g,low,m) in enumerate(tuples):
                        gains.append(g+low+abs(beta)*pick(m))
                        total=math.fsum(gains)
                        outcome="upper" if total>=T else "lower" if total<=-T else "alive"
                        assert path[i][outcome]
                        if outcome!="alive":
                            break
                event["first_crossing_reachability"]=path
                event["completion"]={h:completion(path,h,blocks) for h in (1,8)}
        if known_only:
            print(c,[(r["start"],r["known"][1]["status"],r["known"][8]["status"],r["known"][8]["evidence_panels"],
                      r["known"][8]["released_before_issue"]) for r in events])
        else:
            clocks[c]=dict(starts=events,summary={h:summarize(events,h) for h in (1,8)})
            print(c,clocks[c]["summary"])
    if not known_only:
        result=dict(scope="Original R16 Burke nominees replayed separately; cumulative gain is empty loss minus nominee loss.",
                    threshold_nats=T,sha256=hashes,clocks=clocks)
        (HERE/"extended_burke.json").write_text(json.dumps(result,indent=1,allow_nan=False)+"\n")


if __name__=="__main__":
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument("--known-only",action="store_true",help="report settled-label paths without the completion solver")
    main(arg.parse_args().known_only)
