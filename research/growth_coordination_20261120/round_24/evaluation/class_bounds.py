"""Sharp gain bounds for each class contribution when some A readings are missing."""
import csv
import gzip
import hashlib
import math
from collections import defaultdict
from pathlib import Path


def missing_rows(source,site,months):
    with gzip.open(source,"rt",newline="") as f:
        return {z["timestamp"] for z in csv.DictReader(f) if z["timestamp"][:7] in months and z[site["field_ids"][0]]==""}


def unknown_prices(path,times,arms):
    if not times:return {}
    result={}
    with gzip.open(path,"rt",newline="") as f:
        for z in csv.DictReader(f):
            if z["phase"]=="scored" and z["timestamp"] in times:
                key=z["clock"],z["timestamp"]
                if key in result:raise ValueError("Duplicate original probability on missing source hour")
                result[key]={a:float(z["m_"+a]) for a in arms if "m_"+a in z}
    return result


def limits(known_gain,new_values):
    return (known_gain+math.fsum(min(0,d) for d in new_values),
            known_gain+math.fsum(max(0,d) for d in new_values))


def export(directory,historical,source,r):
    clocks=r["scenarios"]["permanent"]["clocks"]
    missing=missing_rows(source/"assessment.csv.gz",r,set(clocks["delayed"]["months"]))
    new=unknown_prices(directory/"panels.csv.gz",missing,r["arms"])
    old=unknown_prices(historical/"panels.csv.gz",missing,r["arms"])
    assert new.keys()==old.keys()=={(c,t) for c in clocks for t in missing}
    eligible=defaultdict(list)
    for (c,t),m in new.items():
        native={**old[c,t],**m}
        audit=hashlib.sha256(f"R23-A|{r['resource_id']}|{t[:10]}".encode()).digest()[0]<64
        for level,k in (("all","full"),("year",t[:4]),("month",t[:7])):
            for sample in ("all","withheld" if audit else "nonwithheld"):
                eligible[c,level,k,sample].append(native)
    fields=("site","clock","level","period","candidate","comparator","sample","a_class","measured_class_count",
            "unobserved_a","measured_gain_nats","additive_gain_nats","class_gain_lower_nats","class_gain_upper_nats")
    with (directory/"class_gain_bounds.csv").open("w",newline="") as f:
        w=csv.writer(f,lineterminator="\n");w.writerow(fields)
        for c,cl in clocks.items():
            for level,k,g in (("all","full",cl["all"]),*(("year",v,u) for v,u in cl["years"].items()),*(("month",v,u) for v,u in cl["months"].items())):
                for pair,contrast in g["comparisons"].items():
                    a,b=pair.split("_vs_")
                    for sample,z in contrast["a"].items():
                        unknown=eligible[c,level,k,sample];assert len(unknown)==z["missing"]
                        for cls,values in z["by_class"].items():
                            if cls=="busy":diff=[math.log(x[a])-math.log(x[b]) for x in unknown]
                            else:diff=[math.log1p(-x[a])-math.log1p(-x[b]) for x in unknown]
                            lo,hi=limits(values["additive_nats"],diff)
                            w.writerow((r["site"],c,level,k,a,b,sample,cls,values["n"],len(unknown),values["nats"],values["additive_nats"],lo,hi))
