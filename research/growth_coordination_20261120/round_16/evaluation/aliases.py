"""Count distinct candidate functions on the complete, issued and subsequently settled public support."""
from collections import defaultdict
import csv
import gzip
from itertools import groupby
import json
from pathlib import Path


def cell_signs(cell):
    hour, lower=divmod(cell,6)
    day, direction=divmod(lower,2)
    positive=[hour>=h for h in range(1,24)]+[day==k for k in range(3)]+[direction==0]
    return tuple(1 if bit else -1 for bit in positive)


def signature_table(entries):
    rows=[cell_signs(c) for c in range(144)]
    table=[bytes([2]*144)]
    for *key,step in entries[1:]:
        values=[]
        for z in rows:
            value=int(2*step)
            for i in key:
                value*=z[i]
            values.append(value+2)
        table.append(bytes(values))
    return table


def equivalence_groups(table,ids,support):
    by_value=defaultdict(list)
    for identifier in ids:
        by_value[bytes(table[identifier][i] for i in support)].append(identifier)
    return list(by_value.values())


def export_aliases(directory):
    directory=Path(directory)
    domain=json.loads((directory/"domain.json").read_bytes())
    cuts=json.loads((directory/"commission.json").read_bytes())
    table=signature_table(domain["entries"])
    groups={}
    index={}
    with gzip.open(directory/"panels.csv.gz","rt",newline="") as inp, (directory/"alias_counts.csv").open("w",newline="") as out:
        counts=csv.writer(out,lineterminator="\n")
        counts.writerow(("clock","block","month","arm","support","intended_cases","support_cells","eligible_entries",
                         "distinct_functions","duplicate_entries","group_key"))
        scored=(r for r in csv.DictReader(inp) if r["phase"]=="scored")
        for (clock,block,month),chunk in groupby(scored,lambda r:(r["clock"],r["block"],r["month"])):
            rows=list(chunk)
            issued=[int(r["cell"]) for r in rows]
            valid=[int(r["cell"]) for r in rows if r["y"]!=""]
            for arm in domain["policies"]:
                rec=cuts[clock].get(arm) or {}
                ids=tuple(rec.get("eligible_residual_ids") or [0])
                for name,cells in (("full",range(144)),("issued",issued),("valid",valid)):
                    support=tuple(sorted(set(cells)))
                    key=(ids,support)
                    if key not in index:
                        label=str(len(index))
                        index[key]=label
                        groups[label]=dict(support=list(support),residual_ids=ids,
                                           classes=equivalence_groups(table,ids,support))
                    label=index[key]
                    n=len(groups[label]["classes"])
                    counts.writerow((clock,block,month,arm,name,len(cells),len(support),len(ids),n,len(ids)-n,label))
    encoded=(json.dumps(groups,separators=(",",":"))+"\n").encode()
    with (directory/"alias_groups.json.gz").open("wb") as stream:
        with gzip.GzipFile(filename="",fileobj=stream,mode="wb",mtime=0) as packed:
            packed.write(encoded)
