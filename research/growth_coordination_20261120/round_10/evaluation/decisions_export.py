"""Reconcile archived threshold decisions and export paired action switches."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime
import gzip
import hashlib
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
REGISTERED_LEDGER_SHA256 = "c4aadcb629d2a8928a005483fec9a365461c0de18ac99334bebd37a200ae98bd"
LEVELS = (20, 50, 80)
PRIMARY = "compressed"
LEX = "lex64"
LABEL = {
    PRIMARY: "Compressed residual", LEX: "Lexicographic 64", "early": "Lexicographic early",
    "permutation": "Fixed permutation", "exact": "Exact residual", "main": "Main effects",
    "fixed4": "Warm-selected four pairs", "full": "Full 990 pairs", "fm": "Rank-one factorization machine",
    "prior_ftrl": "FTRL", "prior_table": "Fixed calendar/lag table",
    "prior_full_share": "Full one-feature bank with sharing", "prior_additive4": "Fixed four-bit additive",
    "prior_dense_common_clock": "Dense one-feature search",
}


def threshold_label(level):
    return f"{level/100:.2f}"


def cost_hundredths(t, fp, fn):
    return t*fp + (100-t)*fn


def collect(directory):
    published = json.loads((directory / "results.json").read_bytes())
    path = directory / "ledgers/seattle.csv.gz"
    if published["ledger_sha256"] != REGISTERED_LEDGER_SHA256:
        raise ValueError("decision interpretation is tied to the published Seattle forecast edition")
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != published["ledger_sha256"]:
            raise ValueError("published forecast ledger checksum differs")
    if set(published["actions"]) != set(LABEL):
        raise ValueError("reported decision roster differs from the registration")
    total = Counter()
    actions = defaultdict(Counter)
    by_route = defaultdict(Counter)
    by_month = defaultdict(Counter)
    first = {}
    previous = None
    with gzip.open(path,"rt",newline="") as f:
        for i, row in enumerate(csv.DictReader(f), 1):
            local = datetime.fromisoformat(row["timestamp"])
            if local.utcoffset() is None or (previous is not None and local<=previous):
                raise ValueError("ledger must have ordered, offset-aware timestamps")
            previous=local
            observed = int(row["y"])
            route = row["route"]
            month = row["timestamp"][:7]
            if observed not in (0,1):
                raise ValueError("invalid observed label")
            for group in (total,by_route[route],by_month[month]):
                group["n"] += 1
                group["positive"] += observed
            probabilities = {a:float(row["p_"+a]) for a in LABEL}
            if not all(0 <= p <= 1 for p in probabilities.values()):
                raise ValueError("invalid forecast probability")
            for level in LEVELS:
                t = level/100
                primary = probabilities[PRIMARY] >= t
                for a, probability in probabilities.items():
                    reference = probability >= t
                    stat = actions[a,level]
                    stat["alerts"] += reference
                    stat["tp"] += reference and observed==1
                    stat["fp"] += reference and observed==0
                    stat["fn"] += not reference and observed==1
                    stat["tn"] += not reference and observed==0
                    if primary==reference:
                        continue
                    key = ("add_" if primary else "remove_")+("event" if observed else "nonevent")
                    stat[key] += 1
                    if a==LEX:
                        for g in (by_month[month],by_route[route]):
                            g[level,key] += 1
                        if level not in first:
                            first[level] = {"timestamp":row["timestamp"], "route":route, "visit":int(row["local_visit"]),
                                            "row":i, "comp_p":probabilities[PRIMARY], "lex_p":probability,
                                            "y":observed, "added":primary}
    schedule = ("add_event","add_nonevent","remove_event","remove_nonevent")
    if total["n"]!=published["n"] or total["positive"]!=published["positive"]:
        raise ValueError("action population mismatch")
    for a in LABEL:
        for level in LEVELS:
            s = actions[a,level]
            p = actions[PRIMARY,level]
            s["switches"] = sum(s[k] for k in schedule)
            s["compressed_correct"] = s["add_event"]+s["remove_nonevent"]
            s["comparator_correct"] = s["add_nonevent"]+s["remove_event"]
            s["cost_cents"] = cost_hundredths(level,s["fp"],s["fn"])
            s["delta_cost_cents"] = cost_hundredths(level,p["fp"]-s["fp"],p["fn"]-s["fn"])
            expected = published["actions"][a][threshold_label(level)]
            checks = {
                "alerts":s["alerts"], "false_alarms":s["fp"], "misses":s["fn"],
                "switches_vs_compressed":s["switches"], "correct_on_switch_vs_compressed":s["comparator_correct"],
                "added_alerts_vs_compressed":s["remove_event"]+s["remove_nonevent"],
                "removed_alerts_vs_compressed":s["add_event"]+s["add_nonevent"],
            }
            if any(expected[k]!=v for k,v in checks.items()) or abs(expected["weighted_cost"]-s["cost_cents"]/100)>1e-8:
                raise ValueError(f"decision totals differ from registered results for {a} at {level}%")
            if (p["fp"]-s["fp"] != s["add_nonevent"]-s["remove_nonevent"] or
                    p["fn"]-s["fn"] != s["remove_event"]-s["add_event"]):
                raise ValueError("paired switches fail to reconcile the error counts")
    for groups,key in ((by_route,"routes"),(by_month,"months")):
        if groups.keys()!=published[key].keys():
            raise ValueError("action group roster differs from published group roster")
        for name,c in groups.items():
            stats=published[key][name]
            if c["n"]!=stats["n"] or c["positive"]!=stats["positive"]:
                raise ValueError("action group denominator differs")
            for level in LEVELS:
                n=sum(c[level,k] for k in schedule)
                if n!=stats["actions"][LEX][threshold_label(level)]["switches_vs_compressed"]:
                    raise ValueError("lexicographic decision disagreement differs within group")
    return published,total,actions,by_route,by_month,first


def observed_passages(first):
    source = HERE / "source"
    receipt = json.loads((source/"source_receipt.json").read_bytes())
    path = source/receipt["preserved_file"]
    raw = gzip.decompress(path.read_bytes())
    if hashlib.sha256(raw).hexdigest() != receipt["raw_response_sha256"]:
        raise ValueError("pinned hourly passage source differs")
    needed = {datetime.fromisoformat(e["timestamp"]).replace(tzinfo=None) for e in first.values()}
    counts = defaultdict(set)
    for r in csv.DictReader(raw.decode("utf-8-sig").splitlines()):
        wall = datetime.fromisoformat(r["date"])
        if wall in needed:
            counts[wall].add(int(r["fremont_bridge"]))
    for e in first.values():
        wall = datetime.fromisoformat(e["timestamp"]).replace(tzinfo=None)
        if len(counts[wall])!=1:
            raise ValueError("first switch has no unique city count")
        count, = counts[wall]
        if (count>=100)!=e["y"]:
            raise ValueError("first switch label and city count disagree")
        e["passages"] = count


def export(directory):
    pub,total,actions,routes,months,first=collect(directory)
    observed_passages(first)
    n,pos = total["n"],total["positive"]
    fields=("threshold","model","hours","events","non_events","alerts","tp","fp","fn","tn","weighted_cost",
            "switches_vs_compressed","alerts_added_by_compressed_true","alerts_added_by_compressed_false",
            "alerts_removed_by_compressed_true","alerts_removed_by_compressed_false","compressed_correct_on_switch",
            "comparator_correct_on_switch","weighted_cost_compressed_minus_model")
    with (directory/"decisions.csv").open("w",newline="") as f:
        writer=csv.writer(f,lineterminator="\n")
        writer.writerow(fields)
        for level in LEVELS:
            for a in LABEL:
                s=actions[a,level]
                writer.writerow([threshold_label(level),a,n,pos,n-pos,s["alerts"],s["tp"],s["fp"],s["fn"],s["tn"],
                                 f"{s['cost_cents']/100:.2f}",s["switches"],s["add_event"],s["add_nonevent"],
                                 s["remove_event"],s["remove_nonevent"],s["compressed_correct"],s["comparator_correct"],
                                 f"{s['delta_cost_cents']/100:.2f}"])
    def table(header, rows):
        return "\n".join(["| "+" | ".join(header)+" |","|"+"|".join(["---"]+["---:"]*(len(header)-1))+"|",
                          *("| "+" | ".join(map(str,r))+" |" for r in rows)])
    def unit(cents):
        return f"{cents/100:+.2f}"
    root=[f"# Which Seattle high-volume alerts changed?",
          f"An alert predicts at least 100 crossings in the coming Fremont Bridge hour. The same {n:,} issued hours in 2021–2022 included **{pos:,} events** and **{n-pos:,} non-events**. The alert fires when the issued probability equals or exceeds the stated threshold. [Registered decisions](PROTOCOL.md) · [Source coverage](source/coverage.json)",
          "## Compressed nomination against the 64-visit lexicographic rule"]
    lines=[]
    for t in LEVELS:
        s=actions[LEX,t]
        lines.append(f"{s['switches']:,} hours at {threshold_label(t)}")
    root.append(f"Compressed nomination saved {abs(pub['primary_compressed_minus_lex64_nats']):.3f} cumulative nats against lex64. The two policies disagreed on "+", ".join(lines[:-1])+" and "+lines[-1]+
                ". The four direction columns count all changed hours, separating the crossings actually observed from the hours below 100. An added true alert recovers a miss. A removed false alert avoids a false alarm.")
    root.append(table(["Threshold","Changed / all hours","Added true alerts","Added false alerts","Removed true alerts","Removed false alerts","Corrected / introduced errors","Cost Δ"],
                      [[threshold_label(t),f"{s['switches']:,} / {n:,}",s["add_event"],s["add_nonevent"],s["remove_event"],s["remove_nonevent"],
                        f"{s['compressed_correct']} / {s['comparator_correct']}",unit(s["delta_cost_cents"])]
                       for t in LEVELS for s in [actions[LEX,t]]]))
    root.append("At 0.20, compressed issued one fewer false alarm and missed two fewer events. At 0.50, two fewer misses offset two more false alarms. At 0.80, it added one false alarm and avoided one miss. The 0.80 cost penalizes a false alarm four times as heavily as a miss.")
    root.append("Cost Δ is compressed minus the comparator under the registered illustrative cost t × false alarms + (1−t) × misses. Negative values favor compressed nomination. A wrong decision at 0.50 costs 0.50 unit under this convention. The costs are dimensionless. [Recorded operating points](results.json)")
    root.append("### First changed decision at each threshold")
    first_rows=[]
    for t in LEVELS:
        e=first.get(t)
        if e is None:
            first_rows.append([threshold_label(t),"No disagreement","—","—","—","—","—","—"])
        else:
            first_rows.append([threshold_label(t),e["timestamp"].replace("T"," "),f"{e['row']:,}",
                               f"{e['route']} / {e['visit']:,}",f"{e['lex_p']:.9f}",f"{e['comp_p']:.9f}",
                               "Added alert" if e["added"] else "Removed alert",
                               f"{e['passages']} passages"])
    root.append(table(["Threshold","Seattle local timestamp","Deployment hour","Warm route / local visit","Lex64 p","Compressed p","Change","Observed total"],first_rows))
    root.append("On July 12, 2021, the first changed 0.20 alert was a false alarm that compressed removed. At the first 0.50 disagreement the City counted 101 passages, so the new alert was correct. At the first 0.80 disagreement the City counted 60 passages, so the new alert was false. [Recorded City counts](source/fremont_2021_2022.csv.gz) · [Issued probabilities](ledgers/seattle.csv.gz)")
    root.append("## All registered predictors")
    root.append("Each cell gives **alerts / false alarms / misses / illustrative cost**, in that order. True positives equal total alerts minus false alarms. An hour at or above 100 without an alert is a miss. The CSV gives the full confusion tables, true negatives and all paired switch directions. [Complete 42 operating points](decisions.csv)")
    rows=[]
    for a in LABEL:
        row=[LABEL[a]]
        for t in LEVELS:
            s=actions[a,t]
            row.append(f"{s['alerts']:,} / {s['fp']:,} / {s['fn']:,} / {s['cost_cents']/100:,.2f}")
        rows.append(row)
    root.append(table(["Model",*("Threshold "+threshold_label(t) for t in LEVELS)],rows))
    root.append("For each comparator, the next table gives **errors corrected by compressed / errors introduced by compressed / change in illustrative cost**. A decision can change with either the observed event or its absence. Their sum in the first two positions is the number of differing hours.")
    rows=[]
    for a in LABEL:
        if a==PRIMARY:
            continue
        row=[LABEL[a]]
        for t in LEVELS:
            s=actions[a,t]
            row.append(f"{s['compressed_correct']:,} / {s['comparator_correct']:,} / {unit(s['delta_cost_cents'])}")
        rows.append(row)
    root.append(table(["Comparator",*(threshold_label(t) for t in LEVELS)],rows))
    root.append("Against exact residual nomination, compressed had the same cost at 0.20 despite two opposing decisions, saved 2.00 units at 0.50 and cost 0.20 more at 0.80. Against the blind permutation, it saved 2.20 units at 0.20, then cost 0.50 and 0.40 more. The rank-one factorization machine had lower cost at 0.20, while compressed had lower cost at 0.50 and 0.80. The calendar/lag table had more cost at 0.20 and 0.50 and less at 0.80. FTRL alone had lower cost than compressed at all three operating points.")
    root.append("## Where the primary decision changes occurred")
    root.append("Each threshold cell gives **corrected / introduced errors** when using compressed nomination in place of lex64. Denominators count all hours assigned to each frozen warm route or Seattle calendar month.")
    def group_table(title,groups,keys):
        rows=[]
        for k in keys:
            g=groups[k]
            row=[k,f"{g['n']:,}",f"{g['positive']:,}"]
            for t in LEVELS:
                row.append(f"{g[t,'add_event']+g[t,'remove_nonevent']} / {g[t,'add_nonevent']+g[t,'remove_event']}")
            rows.append(row)
        return table([title,"Hours","Events",*(threshold_label(t) for t in LEVELS)],rows)
    root.append("Of the 19 changes at 0.20, 13 were on warm route 18 and six were on route 8. Route 18 accounted for ten corrected and three introduced errors at this operating point. There was one changed decision at any of the three thresholds in all of 2021, on route 8 in July. All six 0.50 and all four 0.80 changes occurred during 2022.")
    root.append(group_table("Warm route",routes,sorted(routes,key=int)))
    root.append(group_table("Calendar month",months,sorted(months)))
    root.append("The export checked the ledger hash and independently counted every threshold decision, all directional switches, and monthly and route denominators against the released results. The forecasts are pre-label and the recorded crossings supply the outcome. [Decision export](decisions_export.py) · [Chronological forecast ledger](ledgers/seattle.csv.gz)")
    (directory/"DECISIONS.md").write_text("\n\n".join(root)+"\n")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory",type=Path,default=HERE)
    export(parser.parse_args().directory)
