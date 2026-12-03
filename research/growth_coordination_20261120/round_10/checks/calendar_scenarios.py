"""Replay fixed monthly-issue KT panels on the pinned 2017–2020 Fremont data."""
import csv
from collections import defaultdict
from datetime import datetime, timedelta, timezone
import gzip
import hashlib
import io
import json
import math
from pathlib import Path
import struct
import sys
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[1] / "round_09/evaluation/new_source"
sys.path.insert(0, str(SOURCE))
from source import iter_stream

UTC = timezone.utc
SEATTLE = ZoneInfo("America/Los_Angeles")
SCENARIOS = ("prompt", "delayed", "frozen_delayed", "frozen_prompt")
PAIRS = (("delayed","prompt"), ("frozen_delayed","delayed"), ("frozen_prompt","prompt"),
         ("frozen_delayed","frozen_prompt"), ("frozen_delayed","prompt"), ("frozen_prompt","delayed"))
FIRST = 2019 * 12


def sha(data):
    return hashlib.sha256(data).hexdigest()


def start(index):
    year, month = divmod(index, 12)
    return datetime(year, month+1, 1)


def month_index(stamp):
    return stamp.year * 12 + stamp.month - 1


def cell(stamp):
    return 3*stamp.hour + max(0, stamp.weekday()-4)


def calendar_hours(index):
    """Use only the calendar to determine the issue panel."""
    wall = start(index)
    intended = []
    ambiguous = nonexistent = 0
    while wall < start(index+1):
        choices = {wall.replace(tzinfo=SEATTLE,fold=f).astimezone(UTC) for f in (0,1)}
        candidates = [v for v in choices if v.astimezone(SEATTLE).replace(tzinfo=None)==wall]
        if len(candidates)==1:
            intended.append(candidates[0].astimezone(SEATTLE))
        elif candidates:
            ambiguous += 1
        else:
            nonexistent += 1
        wall += timedelta(hours=1)
    return intended, ambiguous, nonexistent


def loss(p,y):
    return -math.log(p) if y else -math.log1p(-p)


def summarize(records):
    settled = [(p,y) for _,p,y in records if y is not None]
    summaries, comparisons = {}, {}
    for arm in SCENARIOS:
        losses = [loss(p[arm],y) for p,y in settled]
        alerts = [p[arm] >= .5 for p,_ in settled]
        summaries[arm] = {"n":len(settled),"loss_nats":math.fsum(losses),
                          "nats_per_1000":1000*math.fsum(losses)/len(settled),
                          "alerts":sum(alerts),"false_alarms":sum(a and not y for a,(_,y) in zip(alerts,settled)),
                          "misses":sum(not a and y for a,(_,y) in zip(alerts,settled)),
                          "exact_half":sum(p[arm]==.5 for p,_ in settled)}
    for first, second in PAIRS:
        switch = {k:0 for k in ("on_y0","on_y1","off_y0","off_y1")}
        differences = []
        altered = 0
        for p,y in settled:
            differences.append(loss(p[first],y)-loss(p[second],y))
            a, b = p[first]>=.5, p[second]>=.5
            altered += p[first]!=p[second]
            if a!=b:
                switch[("on_y" if a else "off_y")+str(y)] += 1
        delta = math.fsum(differences)
        flips = sum(switch.values())
        comparisons[first+"_minus_"+second] = {"paired_nats":delta,"nats_per_1000":1000*delta/len(settled),
            "changed_probabilities":altered,"action_flips":flips,"flip_rate":flips/len(settled), **switch}
    return {"intended":len(records),"scored":len(settled),"positives":sum(y for _,y in settled),
            "missing_or_invalid_settlement":len(records)-len(settled),"scenarios":summaries,"comparisons":comparisons}


def freeze_through(index,arm):
    delayed = arm in ("delayed","frozen_delayed")
    boundary = FIRST if arm.startswith("frozen_") else index
    return boundary-1-int(delayed)


def write_repeatably(path, data):
    if path.exists():
        if path.read_bytes()!=data:
            raise ValueError("different rerun at "+path.name)
    else:
        path.write_bytes(data)


def main():
    lock = json.loads((HERE/"calendar_lock.json").read_bytes())
    assert sha((HERE/"calendar_protocol.md").read_bytes())==lock["protocol_sha256"]
    for file,digest in lock["round9_pinned_input_sha256"].items():
        assert sha((SOURCE/file).read_bytes())==digest, file
    observations = {}
    labels_by_month = defaultdict(list)
    for stamp,_,_,target,_ in iter_stream():
        assert 2017 <= stamp.year <= 2020
        stamp_id = stamp.isoformat()
        assert stamp_id not in observations
        observations[stamp_id] = int(target)
        labels_by_month[month_index(stamp)].append((cell(stamp),int(target)))
    rows_by_arm = {k:[[0,0] for _ in range(72)] for k in SCENARIOS}
    latest = dict.fromkeys(SCENARIOS,2017*12-1)
    months, by_year, all_rows = {}, defaultdict(list), []
    csv_buffer=io.StringIO(newline="")
    writer=csv.writer(csv_buffer,lineterminator="\n")
    writer.writerow(("simulated_issue_utc","target_local","settled_y",*SCENARIOS))
    for index in range(FIRST,2021*12):
        month = start(index).strftime("%Y-%m")
        issued = start(index).replace(tzinfo=SEATTLE).astimezone(UTC).isoformat()
        intended,ambiguous,nonexistent = calendar_hours(index)
        history,panels = {},{}
        for arm in SCENARIOS:
            cutoff = freeze_through(index,arm)
            counts = rows_by_arm[arm]
            while latest[arm]<cutoff:
                latest[arm]+=1
                for c,y in labels_by_month[latest[arm]]:
                    counts[c][0]+=1
                    counts[c][1]+=y
            assert cutoff < index
            panels[arm] = [(s+.5)/(n+1) for n,s in counts]
            history[arm] = {"through":start(cutoff).strftime("%Y-%m"),"valid":sum(n for n,s in counts),
                            "positives":sum(s for n,s in counts),"covered_cells":sum(n>0 for n,s in counts),
                            "state_sha256":sha(b"".join(struct.pack(">II",n,s) for n,s in counts))}
        # Materialize all issued probabilities before retrieving any target label.
        predictions=[(stamp.isoformat(),{k:panels[k][cell(stamp)] for k in SCENARIOS}) for stamp in intended]
        digest=hashlib.sha256()
        for stamp,p in predictions:
            digest.update(stamp.encode()+b"\x00"+struct.pack(">4d",*(p[k] for k in SCENARIOS)))
        records=[(stamp,p,observations.get(stamp)) for stamp,p in predictions]
        for stamp,p,y in records:
            writer.writerow((issued,stamp,"" if y is None else y,*(p[k] for k in SCENARIOS)))
        months[month]={"simulated_issue_utc":issued,"ambiguous_wall_hours_excluded":ambiguous,
                       "nonexistent_wall_hours_excluded":nonexistent,"history":history,
                       "issued_forecast_sha256":digest.hexdigest(),**summarize(records)}
        by_year[month[:4]].extend(records)
        all_rows.extend(records)
    ledger=gzip.compress(csv_buffer.getvalue().encode(),mtime=0)
    write_repeatably(HERE/"calendar_panels.csv.gz",ledger)
    report={"protocol_sha256":lock["protocol_sha256"],"model_scoring_code_sha256":sha(Path(__file__).read_bytes()),
            "input_scope":"Round 9 pinned Fremont edition, 2017–2020 only",
            "assumptions":"Simulated whole-month releases; no historical issue or submission receipts",
            "issued_ledger_sha256":sha(ledger),"months":months,
            "years":{k:summarize(v) for k,v in by_year.items()},"all":summarize(all_rows)}
    write_repeatably(HERE/"calendar_results.json",(json.dumps(report,indent=2,allow_nan=False)+"\n").encode())
    print(json.dumps(report["all"],indent=2))


if __name__=="__main__":
    main()
