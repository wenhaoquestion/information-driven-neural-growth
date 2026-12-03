"""Render the site-specific original decision, support and first-service tables."""
import argparse
from collections import Counter
import csv
import json
from pathlib import Path

def rows(p):
    with p.open() as f:return list(csv.DictReader(f))

def val(v):
    if v is None or v=="":return "—"
    return f"{float(v):+.2f}"

def name(state):
    if not state:return "—"
    axes,offsets=json.loads(state)
    if not axes:return "global"
    return " × ".join(f"hour≥{j+1}" if j<23 else ("weekday","Saturday","Sunday")[j-23] for j in axes)

def write(folder):
    d=Path(folder);j=json.loads((d/'mechanism.json').read_text());o=rows(d/'review_openings.csv');e=rows(d/'review_decisions.csv');s=rows(d/'state_service.csv')
    title={'fremont':'Fremont Bridge','thomas':'Thomas Street Overpass'}[j['site']]
    lines=[f"# {title} residual admissions and service",""]
    for clock in ("delayed","prompt"):
        di=[r for r in e if r["arm"]=="direct" and r["clock"]==clock]
        acts=[r for r in di if r["installed"]=="True" and r["decision"]=="T"];ds=j['clocks'][clock]
        direct=ds['direct']['native_vs_bank_gain']['held'];glob=ds['global']['native_vs_bank_gain']['held'];staged=ds['staged']['native_vs_bank_gain']['held']
        a=[f"{name(r['nominee_state'])} from {next(v['first_month'] for v in s if v['clock']==clock and v['arm']=='direct' and v['first_issue']==r['installed_issue'])}" for r in acts]
        lines.append(f"With {clock} feedback, the direct policy installed "+(", then ".join(a) if a else "no structural expansion")+f". Its held-out gain was {val(direct-glob)} nats against the global correction, {val(direct-staged)} against staged growth and {val(direct)} against the original bank.")
        lines.append("")
    examples={
        "fremont":"The delayed January nominee beat the incumbent by 16.48 nats and the two component stumps by 7.77 and 6.60 on 2,156 released A readings. It entered in June and lost 17.51 nats to the previous state on the first 216 withheld readings. The admitted topology served the remaining 19 issues. One later refit changed its offsets.",
        "thomas":"On delayed feedback the pair exceeded its Sunday-only comparison by 2.355 nats against a ln(10) hurdle of 2.303. It lost 6.08 nats to the previous state on the first 215 withheld readings and served the remaining 14 issues. Under prompt feedback, the May 2024 proposal gained 12.11 nats against both the incumbent and its refit. Its 1.73-nat gain over the hour-only stump fell below the component hurdle, so it stayed out of service."}
    lines.extend([examples[j['site']]+" [Original four-stage evidence and held service](review_decisions.csv)",""])
    lines.extend(["Each policy saw the original evolving bank, 26 calendar predicates and available A on the same first-due clock. All residuals started at zero. These comparisons use the original published field windows. [Site scores and controls](RESULTS.md) · [Frozen input definitions and source counts](../source/README.md)","",
       "## Decisions that reached a later issue","",
       "| Clock | Policy | Openings | Completed / censored | T growth installs | R refit installs | Full terminal qualifications | Global / stump / pair months |",
       "|---|---|---:|---:|---:|---:|---:|---:|"])
    for c,arms in j['clocks'].items():
        for arm,u in arms.items():
            rev=[r for r in e if r['clock']==c and r['arm']==arm]
            num=lambda condition:sum(condition(r) for r in rev)
            h=u['service_topologies']
            fixed=arm.startswith('fixed')
            lines.append('| '+' | '.join([c,arm,str(u['verified_openings']),"—" if fixed else f"{num(lambda r:r['reason']=='four_releases')} / {num(lambda r:r['reason']=='terminal_censored')}",
                "—" if fixed else str(num(lambda r:r['decision']=='T' and r['installed']=='True')),
                "—" if fixed else str(num(lambda r:r['decision']=='R' and r['installed']=='True')),
                "—" if fixed else str(num(lambda r:r['terminal']=='True' and r['decision'] in ('T','R'))),
                ' / '.join(str(h.get(str(k),0)) for k in (0,1,2))])+' |')
    lines+=["","The immediate stump and pair controls can choose a new eligible fixed-size topology at every opening. Their month counts show the topology actually served. Completed terminal reviews record a decision and zero later service. The stage ledger preserves each opening's forward probabilities and available A denominator. [Review stages](review_stages.csv) · [All served states, offsets and intervals](state_service.csv)","",
    "## Every direct admission opportunity","",
    "The table gives the proposed features, the min-to-max counts of eligible fitted leaf support and unpenalized confirmation gains. A positive gain favors the challenger named first. Structural admission requires T over incumbent I by at least ln(20), T over current-topology refit R by ln(10), and, for a global-to-pair proposal, T over each component stump S₀ and S₁ by ln(10). A refit can enter when R beats I by ln(20). The last column compares the newly served state with the previous one on the next issue's held readings. Blank entries have no applicable challenger or future service. Every failed hurdle is stored by name. [Exact gains, hurdle outcomes, roles and service denominators](review_decisions.csv)","",
    "| Clock | Opened | T features | Fitted leaf counts | Known A | T vs I | T vs R | T vs S₀ | T vs S₁ | R vs I | Decision | First held N | First held gain |",
    "|---|---|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|"]
    for r in e:
        if r['arm']!='direct':continue
        op=next(x for x in o if x['arm']=='direct' and x['clock']==r['clock'] and x['origin']==r['origin'])
        support=','.join(map(str,json.loads(op['nominee_support']))) if op['nominee_support'] else '—'
        decision=r['decision']+(" (terminal)" if r['terminal']=='True' else '')
        lines.append('| '+' | '.join([r['clock'],r['origin_month'],name(r['nominee_state']),support,r['known'],*[val(r['gain_'+k]) for k in ('ti','tr','ts0','ts1','ri')],decision,r['first_held_n'],val(r['first_held_gain'])])+' |')
    lines+=["","At nomination each role fixed its topology and offsets. Each of the four review issues applied that state to its contemporaneous bank. Only released A values contributed to the decisions. The reader checked every original stage against its signed role probabilities and recomputed the total, quiet and busy gains on released A. Each opening checked historical counts for every candidate topology, including rejected low-support candidates, and checked the fitted objective for the selected nominee, nested components and refit. [All opening histories, candidate counts and support](review_openings.csv) · [Model and threshold registration](../CONTRACT.md)","",
     "## What happened after installation","",
     "| Clock | Policy | Installed at | Role | Served features | Served months | First held N | First held gain | Held gain over this interval |",
     "|---|---|---|---|---|---:|---:|---:|---:|"]
    installed=[v for v in s if v['source'] in ('T','R')]
    for r in installed:
        lines.append('| '+' | '.join([r['clock'],r['arm'],r['first_month'],r['source'],name(r['served_state']),r['service_months'],r['first_held_n'],val(r['first_held_gain']),val(r['service_held_gain'])])+' |')
    if not installed:lines+=["","Across both clocks none of the gated arms installed a new state."]
    lines+=["","Each interval compares two fixed states, the selected state and its predecessor, on the original evolving bank until the next actual edit. The full-suffix column of the underlying ledger extends each comparison over the same remaining terminal horizon. Summing these full-suffix differences reproduces each native arm’s gain over the original bank separately on released, held and all-valid A. The gate’s four forward releases, a subsequent first issue and a full adaptive deployment have different time spans and denominators. [Native service totals and original hashes](mechanism.json) · [Reader implementation](../mechanism.py) · [Pre-read fixture seal](../service_analysis_lock.json)",""]
    text="\n".join(lines).replace("min-to-max counts of eligible fitted leaf support","original support count of each fitted leaf")
    out=d/"MECHANISM.md"
    if out.exists():assert out.read_text()==text
    else:out.write_text(text)

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("directory",type=Path);write(p.parse_args().directory)
