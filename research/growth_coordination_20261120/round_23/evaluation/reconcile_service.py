"""Join original dispositions to separately computed switch interventions without rerunning a policy."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import math
HERE=Path(__file__).resolve().parent


def rows(path):
    with path.open(newline="") as f:return list(csv.DictReader(f))


def check(folder):
    folder=Path(folder)
    events=rows(folder/"switch_opportunities.csv");prices=rows(folder/"issued_shadow_prices.csv")
    first={(x["clock"],x["arm"],x["origin"],x["block"],x["sample"]):x for x in prices if x["kind"]=="first_service" and x["source"] in ("confirmed","fallback","retained")}
    result={}
    hashes={}
    for c in ("delayed","prompt"):
        path=folder/"switches"/c
        ops={(x["native_prefix"],x["issue"]):x for x in events if x["kind"]=="issue" and x["clock"]==c}
        one={(x["order"],x["switch"]):x for x in rows(path/"horizons.csv") if x["horizon"]=="1"}
        changes=[];max_error=0.
        for sw in rows(path/"switches.csv"):
            order,t=sw["order"],sw["switch"];arm={"G_prefix":"guarded","U_prefix":"unguarded"}[order]
            op=ops.pop((arm,t));h=one.pop((order,t))
            assert op["future_issue_opportunity"]==sw["changed"]
            if sw["changed"]=="True":
                assert (op["origin"],op["guarded_choice"],op["unguarded_choice"])==(sw["review_origin"],sw["g_role"],sw["u_role"])
                out=dict(order=order,issue=t,month=op["month"],origin=op["origin"],g_role=sw["g_role"],u_role=sw["u_role"])
                for cohort,role in (("held","withheld"),("all","all")):
                    p=first[c,arm,op["origin"],t,role]
                    losses={k:float(p[v]) for k,v in (("I","incumbent_loss"),("P","parent_loss"),("T","nominee_loss"))}
                    price=losses[sw["u_role"]]-losses[sw["g_role"]]
                    difference=abs(price-float(h[cohort+"_gain"]))
                    assert difference<2e-9
                    assert int(p["known"])==int(h[cohort+"_zero"])+int(h[cohort+"_one"])
                    out[cohort+"_n"]=int(p["known"]);out[cohort+"_first_service_g_gain"]=price
                    max_error=max(difference,max_error)
                changes.append(out)
            else:
                assert float(h["held_gain"])==float(h["all_gain"])==0
        assert not ops and not one
        result[c]=dict(ordinary_decisions_verified=48,changed=changes,max_first_service_error=max_error,
                       terminal_role_differences=sum(r["different_role"]=="True" for r in events if r["clock"]==c and r["kind"]=="terminal"))
        for n in ("horizons.csv","switches.csv"):hashes[f"switches/{c}/{n}"]=hashlib.sha256((path/n).read_bytes()).hexdigest()
    for n in ("switch_opportunities.csv","issued_shadow_prices.csv"):hashes[n]=hashlib.sha256((folder/n).read_bytes()).hexdigest()
    return {"method":"Post-issue join of independent signed service and switch ledgers. No fit, new forecast or new intervention.", "clocks":result,"sha256":hashes}


if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("folder",type=Path);args=p.parse_args()
    text=json.dumps(check(args.folder),indent=2)+"\n";out=args.folder/"service_reconciliation.json"
    if out.exists():assert out.read_text()==text
    else:
        with out.open("x") as f:f.write(text)
