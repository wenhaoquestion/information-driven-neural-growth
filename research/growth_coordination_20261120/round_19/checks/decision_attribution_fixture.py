"""Verify the formula against hybrid schedules and all label completions of a small panel."""
import itertools
import json
from pathlib import Path

from decision_attribution import sharp_bounds


def scores(plan_g, plan_r, y, exclusive):
    def evaluate(hours, choices):
        return sum(y[i][choices[i]] * (1-y[i][1-choices[i]] if exclusive else 1) for i in hours)
    hg, dg = plan_g
    hr, dr = plan_r
    gg, rr = evaluate(hg,dg), evaluate(hr,dr)
    gr, rg = evaluate(hg,dr), evaluate(hr,dg)
    return ((gr-rr+gg-rg)/2, (rg-rr+gg-gr)/2, gg-rr)


def main():
    checked = 0
    readouts = 0
    for exclusive in (False, True):
        for gs,rs in itertools.product(range(2), repeat=2):
            for directions in itertools.product((0,1), repeat=4):
                gd,rd = directions[:2], directions[2:]
                for partial in itertools.product((0,1,None), repeat=4):
                    rows = [(i==gs, i==rs, gd[i], rd[i], *partial[2*i:2*i+2]) for i in range(2)]
                    got = sharp_bounds(rows, exclusive)
                    possible = []
                    for flat in itertools.product(*[(0,1) if v is None else (v,) for v in partial]):
                        possible.append(scores(((gs,),gd), ((rs,),rd), (flat[:2],flat[2:]), exclusive))
                    for k,field in enumerate(("timing","direction","total")):
                        vals = [x[k] for x in possible]
                        assert got["lower"][field] == min(vals) and got["upper"][field] == max(vals)
                    checked += 1
                    readouts += len(possible)
    out = {"panels_and_schedules": checked, "explicit_realizations": readouts,
           "checked": "timing, direction and total sharp intervals against explicit four-plan attribution"}
    Path(__file__).with_suffix(".json").write_text(json.dumps(out,indent=2)+"\n")
    print(out)


if __name__ == "__main__":
    main()
