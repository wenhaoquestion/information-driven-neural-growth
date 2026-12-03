"""Human-readable operating, fitted-strength and review outcomes from all paired seed exports."""
import csv
from collections import Counter,defaultdict
from statistics import mean,median

from scores import ARMS,GATED,LAWS,OUT

LABELS={"base":"Base q","warm_anchor":"Fixed warm pair","warm_fitted":"Fixed warm fitted triple",
 "immediate_fitted":"Immediate fitted","bank":"Fixed structural bank","coarse_h1":"Coarse H=1",
 "coarse_h8":"Coarse H=8","fitted_h1":"Fitted H=1","fitted_h8":"Fitted H=8",
 "fine_h8":"Fine grid H=8","pair_fitted_h8":"Fitted pair H=8","named_h1":"Named H=1",
 "named_h8":"Named H=8","bayes":"Bayes"}
TITLES=("Weak −0.25","Medium −0.625","Strong −1","16-block pulse","Stationary")


def index(name,fields):
    src=defaultdict(list)
    with (OUT/name).open() as f:
        for row in csv.DictReader(f):src[tuple(row[k] for k in fields)].append(row)
    return src


def avg(rows,f):
    return mean(float(r[f]) for r in rows)


def total(rows,f):
    return sum(float(r[f]) for r in rows)


def formatted(r):
    return f"{float(r['mean']):+.2f} [{float(r['lo']):+.2f}, {float(r['hi']):+.2f}]"


def main():
    sc=index("seed_scores.csv",("law","delay","window","policy"))
    sr=index("seed_service.csv",("law","delay","window","policy"))
    rev=index("seed_reviews.csv",("law","delay","window","policy"))
    pair=index("paired_intervals.csv",("law","delay","window","left","right","metric"))
    lines=["# Controlled scores, service and reviews","",
           "Every scored path supplies 12,288 original case forecasts per seed. Full losses below are cumulative natural-log losses averaged over 24 paired seeds. All five laws share the same inputs, uniforms and stable prefix. In the pulse law the −0.625 signal applies to the first 16 changed blocks, followed by 144 blocks at coefficient zero.",""]
    for d in ("2","1"):
        lines += [f"## {d}-block release","","| Policy | "+" | ".join(TITLES)+" |","| --- |"+" ---: |"*5]
        for m in ARMS:
            x=[avg(sc[l,d,"full",m],"observed_nats") for l in LAWS]
            lines.append("| "+LABELS[m]+" | "+" | ".join(f"{v:,.2f}" for v in x)+" |")
        lines += ["","| Fitted H=8 minus coarse H=8 | Realized nats [95%] | Expected nats [95%] | Lower / tied / higher |",
                  "| --- | ---: | ---: | ---: |"]
        for l,title in zip(LAWS,TITLES):
            x,y=[pair[l,d,"full","fitted_h8","coarse_h8",k][0] for k in ("observed","expected")]
            lines += [f"| {title} | {formatted(x)} | {formatted(y)} | {x['lower']} / {x['tied']} / {x['higher']} |"]
        lines += ["","| Horizon H=8 minus H=1, realized nats | Fitted [95%] | Coarse [95%] |","| --- | ---: | ---: |"]
        for l,title in zip(LAWS,TITLES):
            x,y=[pair[l,d,"full",m+"_h8",m+"_h1","observed"][0] for m in ("fitted","coarse")]
            lines.append(f"| {title} | {formatted(x)} | {formatted(y)} |")
        lines += ["","| Weak law, 160 changed blocks | ABC served | Reached ABC / 24 | First lag, median among hits | Mean absolute ABC coefficient error | Mean expected regret per seed, nats |",
                  "| --- | ---: | ---: | ---: | ---: | ---: |"]
        for m in ARMS:
            s=sr["weak",d,"changed",m];q=avg(sc["weak",d,"changed",m],"expected_regret")
            if m=="bank":
                mass=avg(s,"mean_bank_weight_ABC")
                lines.append(f"| {LABELS[m]} | {mass:.2%} weight | — | — | — | {q:,.2f} |");continue
            hits=[int(r["first_named_lag"]) for r in s if r["first_named_lag"]!=""]
            lag=f"{median(hits):g}" if hits else "—"
            lines.append(f"| {LABELS[m]} | {total(s,'named_cases')/total(s,'denominator'):.2%} | {len(hits)} | {lag} | {avg(s,'mean_abs_ABC_error'):.4f} | {q:,.2f} |")
        lines+=["","| Weak law, full window, all 24 seeds | Reviews | Used / discarded panels | Upper / lower / H limit / end censor | Entered service | Historical gain per row | Fresh gain per used row |",
                "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
        for m in GATED:
            s=rev["weak",d,"full",m];ct=lambda k:int(total(s,k))
            h=total(s,"historical_gain")/ct("history_valid_rows") if ct("history_valid_rows") else 0
            f=total(s,"fresh_gain")/ct("valid_used") if ct("valid_used") else 0
            branches=" / ".join(str(ct(k)) for k in ("upper","lower","horizon","terminal_censored"))
            lines.append(f"| {LABELS[m]} | {ct('reviews')} | {ct('used_shadows')} / {ct('discarded_shadows')} | {branches} | {ct('installed')} | {h:+.5f} | {f:+.5f} |")
        lines+=[""]
    lines+=["The 95% intervals use the paired seed mean ± 1.96 sample standard errors. Lower/tied/higher uses an absolute tolerance of 10⁻⁸ nats. ABC service identifies the physical triple regardless of coefficient. The coefficient-error denominator includes every issued case, with zero ABC coefficient whenever another tuple or empty serves. A bank cell reports its mass on ABC experts. Used-stage gains come from each policy's own chosen reviews. A positive terminal crossing has no opportunity to enter service.","",
            "[All absolute scores and regret](seed_scores.csv) · [All paired seed and clock differences](seed_contrasts.csv) · [Monte Carlo intervals](paired_intervals.csv) · [Coefficient error and service](seed_service.csv) · [Stage ledger](stages.csv) · [Review ledger](reviews.csv) · [Work by review origin](seed_reviews.csv)"]
    (OUT/"tables.md").write_text("\n".join(lines)+"\n")


if __name__=="__main__":main()
