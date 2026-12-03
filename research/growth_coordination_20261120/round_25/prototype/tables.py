"""Tabulate log loss on identical held dates for every certified and original policy."""
from collections import defaultdict
import json
import numpy as np
from scores import OUT, STRATA, SEEDS, LABELS, ORDER, rows, write


def table(cols, data):
    return ["| " + " | ".join(cols) + " |", "| " + " | ".join(["---"] * len(cols)) + " |",
            *["| " + " | ".join(map(str, r)) + " |" for r in data], ""]


def interval(r):
    return f"{float(r['mean']):+.2f} [{float(r['low']):+.2f}, {float(r['high']):+.2f}]"


def main():
    scores = defaultdict(dict)
    for r in rows(OUT / "seed_scores.csv"):
        scores[r["law"], int(r["delay"]), r["window"], r["frame"], r["policy"]][int(r["seed"])] = r
    pairs = {}
    for r in rows(OUT / "paired_intervals.csv"):
        if r["frame"] == "held" and r["metric"] in ("a_loss", "zero_loss", "one_loss", "expected_a_loss"):
            key = (r["law"], int(r["delay"]), r["window"], r["policy"], r["reference"], r["metric"])
            pairs[key] = r
    def gain(l, d, w, m, ref, metric="a_loss"):
        values = pairs.get((l, d, w, m, ref, metric))
        if values is not None:
            return values
        r = pairs[l, d, w, ref, m, metric]
        return {**r, "policy": m, "reference": ref, "mean": -float(r["mean"]), "low": -float(r["high"]),
                "high": -float(r["low"]), "wins": r["losses"], "losses": r["wins"]}
    out = ["# Certified-domain forecasting results", "",
           "Each paired gain is the named comparator’s held-out loss minus the evaluated policy’s held-out loss. Each interval is the mean ±1.96 sample standard errors across all 24 seeds. Gain per reading divides the pooled gain by the number of physical withheld A readings. All windows use original issues.", "",
           "## Original direct versus certified direct", ""]
    mains, seeds, primary = [], [], {}
    for l, d in STRATA:
        certified = scores[l, d, "full", "held", "domain_direct"]
        original = scores[l, d, "full", "held", "direct"]
        detail = {}
        for metric, den in (("a_loss","n"),("one_loss","busy"),("zero_loss","quiet"),("expected_a_loss","n")):
            c = sum(float(certified[s][metric]) for s in SEEDS)
            o = sum(float(original[s][metric]) for s in SEEDS)
            n = sum(int(original[s][den]) for s in SEEDS)
            detail[metric] = dict(held=n, original_loss=o, certified_loss=c, gain=o-c,
                                  gain_per_reading=(o-c)/n, estimate=gain(l,d,"full","domain_direct","direct",metric))
        primary[f"{l}_d{d}"] = detail
        a, e = detail["a_loss"], detail["expected_a_loss"]
        est = a["estimate"]
        mains.append((l,d,f"{a['held']:,}",f"{a['original_loss']:,.2f}",f"{a['certified_loss']:,.2f}",interval(est),
                      f"{a['gain_per_reading']:+.6f}",f"{est['wins']} / {est['ties']} / {est['losses']}",interval(e["estimate"])))
        for seed in SEEDS:
            v, w = certified[seed], original[seed]
            assert all(v[k] == w[k] for k in ("n","busy","quiet"))
            row = dict(law=l, delay=d, seed=seed, held=v["n"], busy=v["busy"], quiet=v["quiet"])
            for metric in detail:
                row["original_"+metric] = w[metric]
                row["certified_"+metric] = v[metric]
                row["gain_"+metric] = float(w[metric])-float(v[metric])
            row["gain_per_reading"] = row["gain_a_loss"]/int(v["n"])
            seeds.append(row)
    out += table(["Law","Delay","Held","Original loss","Certified loss","Gain/seed [95% interval]","Gain/reading",
                  "Wins / ties / losses","Expected gain/seed"],mains)
    out += ["## Every comparator", "",
            "Ranks use pooled full-window loss. The known-law forecast uses the generating probabilities. The informed band comparator knows which two synthetic inputs are the ordered thresholds. Other deployable pair searches receive the full feature set.", ""]
    bins = defaultdict(lambda: np.zeros((10,4)))
    for r in rows(OUT/"calibration_bins.csv.gz"):
        if r["window"]=="full":
            bins[r["law"],int(r["delay"]),r["policy"]][int(r["bin"])] += [float(r[k]) for k in ("n","ones","predicted_sum","generating_sum")]
    for l, d in STRATA:
        report = []
        losses = {m:sum(float(r["a_loss"]) for r in scores[l,d,"full","held",m].values()) for m in ORDER}
        for m in ORDER:
            r = scores[l,d,"full","held",m].values()
            n, obs, pred, true = bins[l,d,m].T
            count = int(n.sum())
            ll = losses[m]
            report.append((LABELS[m],1+sum(a<ll for a in losses.values()),f"{ll/24:,.2f}",f"{ll/count:.6f}",
                "—" if m=="domain_direct" else interval(gain(l,d,"full","domain_direct",m)),
                f"{sum(float(q['brier_sum']) for q in r)/count:.5f}",f"{np.abs(obs-pred).sum()/count:.5f}",
                f"{np.abs(true-pred).sum()/count:.5f}"))
        out += [f"### {l.replace('_',' ').capitalize()} law, {d}-block feedback", ""] + table(
            ["Policy","Rank","Nats/seed","Nats/reading","Certified direct gain/seed","Brier","Absolute bin error","Expected bin error"],report)
    out += ["## Matched changes to the candidate catalogue", ""]
    report = []
    for l,d in STRATA:
        for m, orig in (("domain_direct","direct"),("domain_staged","staged"),("domain_pair","fixed_pair")):
            r = gain(l,d,"full",m,orig)
            report.append((l,d,LABELS[m],interval(r),interval(gain(l,d,"full",m,orig,"expected_a_loss")),
                           f"{r['wins']} / {r['ties']} / {r['losses']}"))
    out += table(["Law","Delay","Certified policy","Gain over original counterpart","Expected gain","Wins / ties / losses"],report)
    out += ["## When the primary gain accrued", ""]
    report = []
    for win in ("stable","early_changed","post_early","late","changed","full"):
        for ref in ("direct","domain_staged","fixed_pair","domain_pair","band","bank","global"):
            report.append((win,LABELS[ref],*[interval(gain("band",2,win,"domain_direct",ref,k)) for k in
                         ("a_loss","zero_loss","one_loss","expected_a_loss")]))
    out += table(["Window","Comparator","Gain/seed","Quiet contribution","Busy contribution","Expected gain"],report)
    out += ["## Probability across the three physical bands", "",
            "Pooled means on delayed band-law held readings after the shift use the three physically possible threshold patterns.", ""]
    cells = defaultdict(lambda: np.zeros(4))
    for r in rows(OUT/"cell_calibration.csv"):
        if (r["law"],r["delay"],r["window"]) == ("band","2","changed"):
            cells[int(r["x"]),int(r["z"]),r["policy"]] += [float(r[k]) for k in ("n","busy","true_sum","predicted_sum")]
    report = []
    for x,z in ((0,0),(1,0),(1,1)):
        n,b,t,p = cells[x,z,"bank"]
        report.append((f"{x}{z}",f"{int(n):,}",f"{b/n:.4f}",f"{t/n:.4f}",f"{p/n:.4f}",
                       *[f"{cells[x,z,m][3]/n:.4f}" for m in ("direct","domain_direct","fixed_pair","domain_pair","band")]))
    out += table(["Thresholds","Held","Observed A","Generating A","Bank","Original direct","Certified direct",
                  "Original immediate pair","Certified immediate pair","Informed immediate band"],report)
    out += ["[Each primary seed](primary_seeds.csv) · [All seed scores](seed_scores.csv) · [All paired estimates](paired_intervals.csv) · [Original block scores](block_scores.csv.gz) · [Signal-cell scores](cell_calibration.csv)"]
    (OUT/"tables.md").write_text("\n".join(out)+"\n")
    (OUT/"primary.json").write_text(json.dumps(primary, indent=2)+"\n")
    write(OUT/"primary_seeds.csv", seeds)


if __name__ == "__main__":
    main()
