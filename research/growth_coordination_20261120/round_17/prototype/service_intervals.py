"""Paired service and amplitude uncertainty with all 24 paths in each law."""
import csv
from collections import defaultdict
from itertools import combinations

from scores import OUT,LAWS,PRIORITY,WINDOWS,estimate,write

FIELDS=("named_case_fraction","false_physical_fraction","missed_active_fraction_of_window",
        "mean_abs_ABC_error","mean_squared_ABC_error","mean_squared_full_cube_logit_error","ever_served_ABC")


def main():
    with (OUT/"seed_service.csv").open() as f:
        src={}
        for r in csv.DictReader(f):
            if r["policy"]=="bank":continue
            n=int(r["denominator"])
            vals=[int(r["named_cases"])/n,int(r["false_physical_cases"])/n,int(r["missed_active_cases"])/n,
                  float(r["mean_abs_ABC_error"]),float(r["mean_squared_ABC_error"]),
                  float(r["mean_squared_full_cube_logit_error"]),1-int(r["censored"])]
            src[(r["law"],r["delay"],r["window"],r["policy"],int(r["seed"]))]=vals
    groups=[]
    for law in LAWS:
        for d in ("2","1"):
            for w in WINDOWS:
                for a,b in combinations([m for m in PRIORITY if m!="bank"],2):
                    for j,k in enumerate(FIELDS):
                        dif=[src[law,d,w,a,s][j]-src[law,d,w,b,s][j] for s in range(91700,91724)]
                        groups.append(dict(law=law,delay=d,window=w,left=a,right=b,metric=k,**estimate(dif,1e-12)))
    write("paired_service_intervals.csv",groups)
    print(len(groups),"24-seed intervals for physical service, misses and amplitude error")


if __name__=="__main__":main()
