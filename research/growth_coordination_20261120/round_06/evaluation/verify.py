"""Reconstruct chronological deployments and audit prospective loss and work ledgers."""
from collections import Counter, defaultdict
import csv
from datetime import datetime, timedelta, timezone
from decimal import Decimal
import gzip
import hashlib
import importlib.util
import io
import json
import math
from pathlib import Path
import statistics
import sys
from zipfile import ZipFile
from zoneinfo import ZoneInfo

import numpy as np


HERE = Path(__file__).resolve().parent
COORD = HERE.parents[1]
ROOT = COORD.parents[1]
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("jc_bank_audit", COORD/"round_04/evaluation/verify.py")
old = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = old
spec.loader.exec_module(old)
jc, maths = old.jc, old.maths
from replay_traffic import stream as traffic_stream


def air_archive():
    """Read the original CO independently, or the hash-pinned complete hour grid."""
    source = json.loads((HERE/"fresh_provenance.json").read_text())
    archive = Path("/tmp/growth-r06-air-quality/air-quality.zip")
    bundle = HERE / source["derived_bundle"]
    assert digest(bundle) == source["derived_gzip_sha256"]
    with gzip.open(bundle,"rb") as fp:
        bundled = fp.read()
    assert hashlib.sha256(bundled).hexdigest() == source["derived_csv_sha256"]
    walls = list(csv.DictReader(io.StringIO(bundled.decode())))
    values = {}
    if archive.exists():
        assert digest(archive) == source["archive_sha256"]
        with ZipFile(archive) as raw:
            csv_data = raw.read("AirQualityUCI.csv")
            assert hashlib.sha256(csv_data).hexdigest() == source["csv_sha256"]
        quality = Counter()
        for row in csv.DictReader(io.StringIO(csv_data.decode()), delimiter=";"):
            if not row["Date"].strip():
                assert not any(v.strip() for v in row.values())
                quality["structural_blank_records"] += 1
                continue
            t = datetime.strptime(row["Date"]+" "+row["Time"],"%d/%m/%Y %H.%M.%S")
            token = row["CO(GT)"].strip().replace(",",".")
            value = Decimal(token) if token else None
            if value == -200:
                value = None
            assert value is None or value.is_finite() and value >= 0
            quality["dated_records"] += 1
            if t in values:
                quality["duplicate_wall_hour_records"] += 1
                quality["duplicates_with_conflicting_co"] += int(value != values[t])
            else:
                values[t] = value
        assert all(quality[k] == v for k,v in source["source_counts"].items())
    else:
        for row in walls:
            if int(row["source_present"]):
                values[datetime.fromisoformat(row["wall_timestamp"])] = Decimal(row["co_mg_m3"]) if row["co_mg_m3"] else None
    hour, rome = timedelta(hours=1), ZoneInfo("Europe/Rome")
    unique = {}
    valid = {}
    first, last = min(values), max(values)
    assert (first.isoformat(),last.isoformat(),len(values)) == (
        source["first_dated_wall_hour"],source["last_dated_wall_hour"],source["unique_dated_wall_hours"])
    assert (last-first)//hour+1 == len(walls)
    stats = {k:Counter() for k in ["warmup","deployment"]}
    for index,row in enumerate(walls):
        t = first+index*hour
        assert t == datetime.fromisoformat(row["wall_timestamp"])
        offsets = {t.replace(tzinfo=rome,fold=fold).utcoffset() for fold in (0,1)}
        instants = [(t-off).replace(tzinfo=timezone.utc) for off in offsets]
        instants = [i for i in instants if i.astimezone(rome).replace(tzinfo=None)==t]
        cls = ["nonexistent","unique","ambiguous"][len(instants)]
        present = t in values
        value = values.get(t)
        assert (present,cls,value) == (int(row["source_present"]),row["rome_clock_class"],
                                       Decimal(row["co_mg_m3"]) if row["co_mg_m3"] else None)
        tally = stats["warmup" if t < datetime(2004,9,1) else "deployment"]
        tally["wall_hours_in_span"] += 1
        tally["absent_timestamps"] += int(not present)
        prior = None
        if cls != "unique":
            tally[cls+"_in_span"] += 1
            tally["excluded_"+cls+"_present"] += int(present)
        elif value is None:
            tally["missing_co_on_unique_hour"] += int(present)
        else:
            unique[t] = instants[0]
            valid[t] = value
            if t-hour in valid:
                assert unique[t] - unique[t-hour] == hour
                prior = valid[t-hour]
            tally["missing_lag_among_examples"] += int(prior is None)
            tally["scored_or_warmed"] += 1
            tally["positive"] += int(value>=2)
        assert prior == (Decimal(row["lag_co_mg_m3"]) if row["lag_co_mg_m3"] else None)
    assert all(all(stats[phase][k]==v for k,v in tally.items()) for phase,tally in source["coverage"].items())
    # The previous PM verifier thresholds 2*x for the lag and x>=100 for
    # the label. With x=50*CO both exactly implement the registered CO rules.
    scaled = {t:50*v for t,v in valid.items()}
    stamps = sorted(scaled)
    logits, bits, labels, _ = maths.ftrl_and_inputs(stamps, scaled)
    return stamps, bits, logits, labels, next(i for i,t in enumerate(stamps) if t >= datetime(2004,9,1))


def inputs(key):
    if key == "i94":
        stamps, bits, logits, y = traffic_stream()
        cut = next(i for i,t in enumerate(stamps) if t.year == 2016)
    elif key == "beijing":
        path = COORD/"round_02/evaluation/data/beijing.zip"
        values, _ = maths.read_source(path)
        stamps = sorted(t for t, v in values.items() if v is not None)
        logits, bits, y, _ = maths.ftrl_and_inputs(stamps, values)
        cut = next(i for i,t in enumerate(stamps) if t >= datetime(2010,4,1))
    elif key == "jc":
        grid = list(old.calendar())
        counts = old.load_source(grid, None, json.loads((old.HERE/"data/source_manifest.json").read_text()))
        bits, y, logits, _ = jc.inputs(grid,counts)
        stamps = [t for _,t in grid]
        cut = next(i for i,t in enumerate(stamps) if t.year == 2021)
    elif key == "air":
        return air_archive()
    else:
        raise ValueError(f"Unsupported archive {key!r}")
    return stamps, np.asarray(bits,dtype=bool), np.asarray(logits), np.asarray(y), cut


def digest(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file,"sha256").hexdigest()


def partition(bits, logits, labels, cut, native_bases):
    """Find the warm router by scanning all possible crossing prefixes."""
    coarse = maths.likelihoods(logits, labels, maths.OFFSETS)
    warm = jc.schedule("lifetime", cut, bits[:cut], coarse[:cut], maths.likelihoods(logits[:cut],labels[:cut],maths.FINE))
    compact = {a:(p.stop,p.feature) for a,p in warm.items()}
    ids = maths.tree_addresses(compact)
    addresses = np.asarray([maths.tree_path(b, compact, i)[0] for i,b in enumerate(bits)])
    indices = np.arange(len(bits))
    # Rank under the registered baseline-relative normalization as floating
    # point can order near-equal inactive candidates differently. The forecast
    # reconstruction still uses ordinary, absolute Bernoulli log likelihoods.
    relative = labels[:,None]*maths.OFFSETS - np.log1p(native_bases[:,None]*np.expm1(maths.OFFSETS))
    contexts = {}
    for a,node_id in ids.items():
        if a in compact:
            continue
        historical = indices[(addresses == a) & (indices < cut)]
        future = indices[(addresses == a) & (indices >= cut)]
        inherited = np.zeros(5)
        if a:
            parent = warm[a[:-1]]
            prior_rows = parent.search_rows[bits[parent.search_rows,parent.feature] == int(a[-1])]
            inherited = coarse[prior_rows].sum(axis=0)
        center = inherited + coarse[historical].sum(axis=0)
        shadows = np.zeros((bits.shape[1],2,5))
        relative_sides = np.zeros_like(shadows)
        for j in range(bits.shape[1]):
            for side in (0,1):
                active = historical[bits[historical,j] == side]
                shadows[j,side] = coarse[active].sum(axis=0)
                relative_sides[j,side] = relative[active].sum(axis=0)
        strength = np.logaddexp.reduce(relative_sides, axis=2).sum(axis=1)
        absolute = np.logaddexp.reduce(shadows,axis=2).sum(axis=1)
        assert np.allclose(strength-strength[0],absolute-absolute[0],atol=1e-9,rtol=0)
        rank = sorted(range(bits.shape[1]),key=lambda j: (-strength[j], j))
        contexts[node_id] = (a, future, center, shadows, rank, relative_sides)
    reductions = 0
    for address in ids:
        local_bits = bits[:cut][addresses[:cut]==address]
        ones = np.cumsum(local_bits,axis=0)
        zeros = np.arange(1,len(local_bits)+1)[:,None] - ones
        reductions += int(((ones>=16) & (zeros>=16)).any(axis=1).sum())
    events = [dict(sample=p.stop+1,feature=p.feature,depth=len(a),visits=len(p.search_rows),
                   log_evidence=p.evidence,threshold=p.threshold)
              for a,p in sorted(warm.items(),key=lambda item:item[1].stop)]
    warm_stats = dict(leaves=len(contexts),route_splits=events,
                      incumbent_forecasts=cut,incumbent_updates=cut,proposal_search_visits=cut,
                      candidate_side_updates=cut*45,candidate_evidence_reductions=reductions*45,
                      null_grid_point_updates=cut*33,tree_numeric_bytes_at_cut=(45+len(contexts)*578)*8,
                      ftrl_tag_predictions=cut*8,ftrl_tag_updates=cut*8)
    assert len(contexts)<32
    return coarse, contexts, warm_stats, relative


def candidate_path(j, rows, bits, coarse, prior):
    """Return this feature's row losses and its terminal two-side log weights."""
    losses = np.empty(len(rows))
    after = prior.copy()
    for side in (0,1):
        mask = bits[rows,j] == side
        observed = coarse[rows[mask]]
        losses[mask] = maths.loss_path(observed, prior[side])
        after[side] += observed.sum(axis=0)
    return losses, after


def choice_prior(n):
    return np.r_[math.log(.5), np.full(n, math.log(.5/n))]


def mixture(losses, prior):
    """Mix expert trajectories on a frozen segment. Return prefix differences."""
    log_masses = prior-np.cumsum(losses,axis=0)
    marginal = np.logaddexp.reduce(log_masses, axis=1)
    row_loss = -np.diff(marginal,prepend=np.logaddexp.reduce(prior))
    return row_loss, log_masses[-1] if len(log_masses) else prior


def fixed_path(features, center, shadows, bits, coarse, rows):
    incumbent = maths.loss_path(coarse[rows], center)
    candidates = [candidate_path(j,rows,bits,coarse,shadows[j])[0] for j in features]
    combined, _ = mixture(np.column_stack((incumbent,*candidates)),choice_prior(len(features)))
    return combined


def next_challengers(mode, served, prior_challenges, cursor, features, work):
    """Walk the round-robin search independently of the registered model."""
    def tested(j, ids):
        if j in ids:
            work["proposal_membership_comparisons"] += ids.index(j)+1
            return True
        work["proposal_membership_comparisons"] += len(ids)
        return False
    if mode == "adaptive":
        j = (prior_challenges[0]+1) % features
        while tested(j,served):
            j = (j+1) % features
        return [j], (j+1) % features
    selected = []
    for skip_previous in (True, False):
        for _ in range(features):
            j, cursor = cursor, (cursor+1) % features
            work["rotation_candidate_checks"] += 1
            if tested(j,served) or tested(j,selected) or skip_previous and tested(j,prior_challenges):
                continue
            selected.append(j)
            if len(served)+len(selected) == 4:
                return selected,cursor
    raise AssertionError("Unfilled challenger slot")


def review_path(mode, rank, center, shadows, bits, coarse, rows, cut, node_id, numeric=None):
    """Evaluate block trajectories using differences of mixture log normalizers."""
    n_served = 1 if mode == "grow" else 3
    serving, probing = rank[:n_served], rank[n_served:4]
    learned = {j:shadows[j].copy() for j in serving+probing}
    if numeric is not None:
        relative,warm_sides,bases,labels = numeric
        finite_states = {j:warm_sides[j].copy() for j in serving+probing}
    ties = []
    prior = choice_prior(n_served)
    full_inc = maths.loss_path(coarse[rows],center)
    losses = np.empty(len(rows))
    served_counts = np.empty(len(rows),int)
    events = []
    work = Counter()
    cursor = 0
    for first in range(0, len(rows), 64):
        segment = rows[first:first+64]
        served_counts[first:first+64] = len(serving)
        paths = {}
        for j in serving+probing:
            paths[j], learned[j] = candidate_path(j,segment,bits,coarse,learned[j])
        if numeric is not None:
            # Keep the exact row addition order used to score almost-equal
            # components. These side histories never use reported membership.
            active = np.zeros((len(segment),5,5))
            for col,j in enumerate(serving+probing,1):
                for side in (0,1):
                    mask = bits[segment,j]==side
                    trajectory = np.cumsum(np.vstack((finite_states[j][side],relative[segment[mask]])),axis=0)
                    active[mask,col] = trajectory[:-1]
                    finite_states[j][side] = trajectory[-1]
        components = np.column_stack((full_inc[first:first+64],*(paths[j] for j in serving)))
        losses[first:first+64], prior = mixture(components,prior)
        if len(segment)<64:
            break
        work["proposal_reviews"] += 1
        work["review_score_reads"] += 6 if mode=="grow" else 5
        work["proposal_score_reset_writes"] += 4
        sums = {j:math.fsum(path) for j,path in paths.items()}
        worst = max(serving, key=lambda j:(sums[j], -j if mode=="grow" else -serving.index(j)))
        best = min(probing, key=lambda j:(sums[j], j))
        if numeric is not None and sums[worst]-sums[best]>=math.log(10) and sum(
                sums[worst]-sums[j]<1e-8 for j in serving)>1:
            ordered=serving+probing
            score=np.zeros(4)
            for ix,i in enumerate(segment):
                b = float(bases[i])
                shifted = 1/(1+((1-b)/b)*np.exp(-maths.OFFSETS))
                post = np.exp(active[ix]-active[ix].max(axis=1,keepdims=True))
                ps = ((post @ shifted)/post.sum(axis=1))[1:]
                score += np.log(ps) if labels[i] else np.log1p(-ps)
            close(max(abs(score[k]+sums[j]) for k,j in enumerate(ordered)),0,1e-8)
            smallest=serving[int(np.argmin(score[:len(serving)]))]
            if smallest!=worst:
                ties.append(dict(case=int(segment[-1])-cut+1,route=node_id,absolute_log_outgoing=worst,
                                 ordered_floating_point_outgoing=smallest,
                                 score_gap_nats=sums[worst]-sums[smallest]))
            worst=smallest
        if sums[worst] - sums[best] >= math.log(10):
            before = serving.copy()
            expanding = mode == "grow" and len(serving)<3
            out = None if expanding else worst
            if expanding:
                serving.append(best)
            else:
                serving[serving.index(worst)] = best
            prior = choice_prior(len(serving))
            work["promotions"] += 1
            work["mixture_reset_writes"] += 2+len(serving)
            work["promotion_side_copy_writes"] += 10*int(not expanding or best!=probing[0])
            events.append(dict(step=int(segment[-1])-cut+1,route=node_id,
                               outgoing=out,incoming=best,kind="expansion" if expanding else "replacement",
                               before=before,after=serving.copy(),route_visit=first+64,
                               gain_nats=sums[worst]-sums[best]))
            if mode=="grow":
                work["mixture_prior_resets"] += 1
                work["width_increases" if expanding else "replacements"] += 1
        probing,cursor = next_challengers(mode,serving,probing,cursor,len(rank),work)
        work["proposal_side_reset_writes"] += 10*len(probing)
        if mode=="grow":
            work["shadow_prior_initializations"] += len(probing)
        learned = {**{j:learned[j] for j in serving}, **{j:np.zeros((2,5)) for j in probing}}
        if numeric is not None:
            finite_states={**{j:finite_states[j] for j in serving},**{j:np.zeros((2,5)) for j in probing}}
    return losses, served_counts, events, serving, probing, work, ties


def reconstruct(key):
    stamps,bits,logits,labels,cut = inputs(key)
    bases, warm_keys, final_keys = direct_ftrl(stamps,bits,labels,cut)
    assert max(abs(p-1/(1+math.exp(-lo))) for p,lo in zip(bases,logits))<1e-13
    coarse,contexts,warm,relative = partition(bits,logits,labels,cut,bases)
    modes = ("full","fixed","adaptive","grow")
    n = len(labels)-cut
    paths = {mode:np.empty(n) for mode in modes}
    paths["ftrl"] = -coarse[cut:,2]
    routes, depths = np.full(n,-1,int),np.full(n,-1,int)
    widths = {mode:np.zeros(n,int) for mode in modes}
    events = {mode:[] for mode in ("adaptive","grow")}
    end_served = {mode:{} for mode in modes}
    end_challengers = {mode:{} for mode in ("adaptive","grow")}
    extra_work = {mode:Counter() for mode in modes}
    ranks = {}
    tie_breaks=[]
    absolute_adaptive=np.empty(n)
    for node,(address,indices,center,shadows,rank,rel_sides) in contexts.items():
        local = indices-cut
        assert np.all(routes[local] == -1)
        routes[local], depths[local] = node,len(address)
        ranks[str(node)] = rank
        for mode in modes:
            if mode in ("full","fixed"):
                selection = list(range(len(rank))) if mode=="full" else rank[:4]
                paths[mode][local] = fixed_path(selection,center,shadows,bits,coarse,indices)
                widths[mode][local] = len(selection)
            else:
                args=mode,rank,center,shadows,bits,coarse,indices,cut,node
                numeric = (relative,rel_sides,bases,labels) if mode=="adaptive" else None
                losses,served,changes,selection,probes,work,tied = review_path(*args,numeric=numeric)
                if mode=="adaptive":
                    absolute_adaptive[local] = review_path(*args)[0] if tied else losses
                    tie_breaks.extend(tied)
                paths[mode][local],widths[mode][local] = losses,served
                events[mode].extend(changes)
                end_challengers[mode][str(node)] = probes
                extra_work[mode].update(work)
            end_served[mode][str(node)] = selection
    assert np.all(routes>=0)
    for changes in events.values():
        changes.sort(key=lambda e:e["step"])
    warm["ftrl_keys"] = warm_keys
    return dict(stamps=stamps,labels=labels,cut=cut,paths=paths,routes=routes,depths=depths,warm=warm,
                extra_work=extra_work,final_keys=final_keys,tie_breaks=tie_breaks,
                absolute_adaptive_nats=math.fsum(absolute_adaptive),
                widths=widths,events=events,ranks=ranks,selected=end_served,challengers=end_challengers)


def direct_ftrl(stamps,bits,labels,cut):
    state={}
    bases=np.empty(len(stamps))
    for i,(stamp,bit,label) in enumerate(zip(stamps,bits,labels)):
        h,m = stamp.hour,stamp.month
        group = 0 if bit[34] else stamp.weekday()-4
        lag = 8 if bit[-1] else sum(bit[37:44])
        keys=list(enumerate([(),(h,),(m,),(group,),(lag,),(h, bool(bit[34])),(h,lag),(m,lag)]))
        current=[state.get(k,(0.,0.,0.)) for k in keys]
        p=1./(1.+math.exp(-sum(c[2] for c in current)))
        bases[i]=p
        g=p-int(label)
        for key,(n,z,w) in zip(keys,current):
            after=n+g*g
            z+=g-((math.sqrt(after)-math.sqrt(n))/.2)*w
            state[key]=after,z,-z/((1+math.sqrt(after))/.2+1.)
        if i+1==cut:
            at_cut = len(state)
    return bases,at_cut,len(state)


def close(actual, expected, tolerance=2e-8):
    assert math.isfinite(actual) and abs(actual-expected) <= tolerance,(actual,expected,tolerance)


def check_fields(actual, expected):
    for key,v in expected.items():
        assert actual[key] == v,(key,actual[key],v)


def read_ledger(result, replay, ledger):
    stamps,labels,cut = replay["stamps"],replay["labels"],replay["cut"]
    n = len(stamps)-cut
    paths = replay["paths"]
    losses = {mode:np.empty(n) for mode in paths}
    max_errors = dict.fromkeys(paths,0.)
    assert digest(ledger) == result["ledger_sha256"]
    with gzip.open(ledger,"rt",newline="") as fp:
        records = csv.DictReader(fp)
        for i,row in zip(range(n),records,strict=True):
            y = int(labels[cut+i])
            assert int(row["sample"]) == cut+i+1 and row["timestamp"]==stamps[cut+i].isoformat()
            assert y==int(row["y"]) and replay["routes"][i]==int(row["route"])
            for mode in ("adaptive","grow"):
                assert int(row[mode+"_served"])==replay["widths"][mode][i]
            for mode,path in paths.items():
                p = float(row["p_"+mode])
                assert 0 < p < 1
                expected = math.exp(-path[i]) if y else -math.expm1(-path[i])
                error = abs(expected-p)
                assert error < 1e-9,(mode,i+cut+1,p,expected,error)
                max_errors[mode] = max(max_errors[mode],error)
                losses[mode][i] = -math.log(p) if y else -math.log1p(-p)
    return losses,max_errors


def check_scores(report,replay,losses):
    stamps,cut,y = replay["stamps"],replay["cut"],replay["labels"]
    n = len(y)-cut
    totals = {a:math.fsum(v) for a,v in losses.items()}
    for a,xs in losses.items():
        close(totals[a],report["loss_nats"][a])
        close(math.fsum(replay["paths"][a]),totals[a],2e-7)
        close(totals[a]/n,report["mean_loss_nats"][a],1e-13)
        for b in ("fixed","full"):
            delta = math.fsum(xs-losses[b])
            close(delta,report["contrasts"][a][b]["nats"])
            close(1000*delta/n,report["contrasts"][a][b]["nats_per_1000"],1e-10)
        assert report["within_full_tolerance"][a] == ((totals[a]-totals["full"])/n<=.001)
    months = defaultdict(list)
    for i,t in enumerate(stamps[cut:]):
        months[t.strftime("%Y-%m")].append(i)
    assert months.keys()==report["months"].keys()
    for month,idx in months.items():
        observed = report["months"][month]
        check_fields(observed,dict(n=len(idx),positive=int(y[cut:][idx].sum())))
        for a,xs in losses.items():
            close(math.fsum(xs[idx]),observed["loss_nats"][a])
    return totals


def memory(mode,membership):
    n = len(membership)
    if mode=="full":
        return 8*(5+45+n*(5+45*10+46))
    scores = 4 if mode in ("adaptive","grow") else 0
    # Global offsets and positions plus per-route IDs, incumbent, sides,
    # incumbent+served mixture weights, and block scoring registers.
    return 8*(5+4 + sum(4+5+40+1+len(served)+scores for served in membership.values()))


def check_accounting(result,replay,mode):
    first = result["accounting_initial"][mode]
    last = result["accounting_final"][mode]
    ranks = replay["ranks"]
    width = {"full":45,"fixed":4,"adaptive":3,"grow":1}[mode]
    selection = {k:list(range(45)) if mode=="full" else rank[:width] for k,rank in ranks.items()}
    final = replay["selected"][mode]
    assert first["selected"]==selection and last["selected"]==final,(mode,selection,first["selected"],final,last["selected"])
    assert first["state_array_bytes"]==memory(mode,selection)
    assert last["state_array_bytes"]==result["peak_state_array_bytes"][mode]==memory(mode,final)
    probe = mode in ("adaptive","grow")
    for k,rank in ranks.items():
        if mode=="adaptive":
            initial,after = rank[3],replay["challengers"][mode][k][0]
        elif mode=="grow":
            initial,after = rank[1:4],replay["challengers"][mode][k]
        else:
            initial=after=None
        assert (first["challengers"][k],last["challengers"][k])==(initial,after)
    n = len(replay["routes"])
    served = int(replay["widths"][mode].sum())
    slots = 45 if mode=="full" else 4
    visits = Counter(replay["routes"].tolist())
    reviews = sum(v//64 for v in visits.values()) if probe else 0
    work = dict(forecast_calls=n,update_calls=n,incumbent_forecasts=n,incumbent_updates=n,
                served_candidate_forecasts=served,served_candidate_updates=served,
                proposal_forecasts=n*slots-served,proposal_updates=n*slots-served,
                candidate_forecasts=n*slots,candidate_updates=n*slots,
                forecast_route_decisions=int(replay["depths"].sum()),
                update_route_decisions=int(replay["depths"].sum()) if mode!="full" else 0,
                forecast_candidate_bit_reads=n*slots,update_candidate_bit_reads=n*slots,
                offset_weight_updates=5*(slots+1)*n,
                proposal_score_additions=n*slots if probe else 0,
                mixture_forecast_terms=n+served,mixture_score_updates=n+served)
    # Unsuccessful block reviews also pay the complete boundary work.
    for k in ("proposal_reviews","review_score_reads","promotions","proposal_membership_comparisons",
              "proposal_score_reset_writes","proposal_side_reset_writes","promotion_side_copy_writes",
              "mixture_reset_writes"):
        work[k]=0
    if mode=="grow":
        work.update(width_increases=0,replacements=0,rotation_candidate_checks=0,
                    shadow_prior_initializations=0,mixture_prior_resets=0)
    work.update(replay["extra_work"][mode])
    assert reviews==work["proposal_reviews"]
    check_fields(last,work)
    check_fields(first,{k:0 for k in work})
    n_routes=len(ranks)
    ranked=0 if mode=="full" else 45*n_routes
    commission = dict(ranked_candidates=ranked, ranking_offset_entries=10*ranked,
                      selection_scan_entries=ranked*slots, side_weights_copied=slots*10*n_routes,
                      incumbent_weights_copied=5*n_routes, mixture_weights_initialized=(
                          6 if mode=="grow" else width+1)*n_routes)
    assert first["commission"]==last["commission"]==commission
    return {k:work[k] for k in ("candidate_forecasts","candidate_updates","served_candidate_updates",
                                "proposal_updates","proposal_reviews","promotions")}


def check_warm(result,replay):
    warm = result["warmup"]
    expected = replay["warm"].copy()
    split = expected.pop("route_splits")
    reported = warm["route_splits"]
    for e,r in zip(split,reported,strict=True):
        check_fields(r,{k:v for k,v in e.items() if k not in ("log_evidence","threshold")})
        for k in ("log_evidence","threshold"):
            close(e[k],r[k])
    check_fields(warm,expected)
    assert result["warm_rankings"]==replay["ranks"],[
        (k, r, result["warm_rankings"][k]) for k,r in replay["ranks"].items() if r!=result["warm_rankings"][k]]
    t,labels,cut = replay["stamps"],replay["labels"],replay["cut"]
    assert all(first<second for first,second in zip(t,t[1:]))
    for group,times,y in [(warm,t[:cut],labels[:cut]),(result["deployment"],t[cut:],labels[cut:])]:
        check_fields(group,dict(n=len(times),first=times[0].isoformat(),last=times[-1].isoformat(),positive=int(y.sum())))
    n = len(t)-cut
    check_fields(result["deployment"],dict(visits_by_route={str(k):v for k,v in Counter(replay["routes"]).items()},
                ftrl_tag_forecasts=8*n,ftrl_tag_updates=8*n,ftrl_final_keys=replay["final_keys"]))


def check_events(result,replay):
    cut = replay["cut"]
    for a,events in replay["events"].items():
        stored = [e for e in result["events"] if e["arm"]==a]
        for e,r in zip(events,stored,strict=True):
            case = e["step"]
            check_fields(r,dict(case=case,sample=case+cut,timestamp=replay["stamps"][case+cut-1].isoformat(),
                                **{k:e[k] for k in ("kind","route","route_visit","before","after")}))
        if a=="grow":
            for e,r in zip(events,result["accounting_final"][a]["events"],strict=True):
                check_fields(r,{k:e[k] for k in ("step","route","route_visit","incoming","outgoing")})
                check_fields(r,dict(width_before=len(e["before"]),width_after=len(e["after"])))
                close(r["gain_nats"],e["gain_nats"])
    assert len(result["events"])==sum(map(len,replay["events"].values()))


def check_timing(timing,n):
    modes = ("full","fixed","adaptive","grow","full_native")
    passes = timing["passes"]
    assert len(passes)>=3
    for i,p in enumerate(passes):
        assert tuple(p["arm_order"])==modes[i%len(modes):]+modes[:i%len(modes)]
        assert all(p["commission_ns"][a]>0 for a in modes)
    assert all(v>0 for v in timing["warm_ns"].values())
    for a in (*modes,"ftrl"):
        for op in ("forecast","update"):
            values = [p["deploy_ns"][a][op]/(n*1000) for p in passes]
            assert min(values)>0
            summary = timing["microseconds_per_case"][a][op]
            close(statistics.median(values),summary["median"],1e-12)
            assert summary["range"]==[min(values),max(values)]


def main():
    results = json.loads((HERE/"results.json").read_text())
    timing = json.loads((HERE/"timing.json").read_text())["streams"]
    for filename,base in (("protocol_lock",HERE),("implementation_lock",ROOT)):
        p = HERE/(filename+".json")
        assert digest(p)==results[filename+"_sha256"]
        for path,h in json.loads(p.read_text())["sha256"].items():
            assert digest(base/path)==h,path
    source = json.loads((HERE/"source_validation.json").read_text())
    assert source["adapter_sha256"] == digest(HERE/"data_adapter.py")
    for k,path in {"i94":COORD/"evaluation/data/metro.zip","beijing":COORD/"round_02/evaluation/data/beijing.zip",
                   "jc":old.HERE/"data/hourly_counts.csv.gz"}.items():
        assert digest(path)==source["streams"][k]["input_sha256"]
        assert digest(path.parent.parent/"predictions.csv.gz")==source["streams"][k]["ledger_sha256"]
    names=("i94","beijing","jc","air")
    assert set(results["streams"])==set(timing)==set(names)
    audit = {}
    for key in names:
        result=results["streams"][key]
        assert result["status"]==("fresh retrospective" if key=="air" else "reused")
        replay = reconstruct(key)
        check_warm(result,replay)
        check_events(result,replay)
        ledger = HERE/"ledgers"/(key+".csv.gz")
        losses,errors = read_ledger(result,replay,ledger)
        totals=check_scores(result,replay,losses)
        check_timing(timing[key],len(replay["routes"]))
        costs={a:check_accounting(result,replay,a) for a in ("full","fixed","adaptive","grow")}
        audit[key] = dict(eligible_warm=replay["cut"],eligible_deployment=len(replay["routes"]),
                          ledger_sha256=digest(ledger),warm_routes=len(replay["ranks"]),
                          months=len(result["months"]),max_abs_probability_error=errors,
                          ledger_log_loss_nats=totals,verified_work=costs,
                          adaptive_absolute_evidence_reduction_nats=replay["absolute_adaptive_nats"],
                          adaptive_numerical_ties=replay["tie_breaks"])
    print(json.dumps(dict(status="passed",implementation="Independent raw-source and per-route batch likelihood replay",
                          air_raw_zip_checked=Path("/tmp/growth-r06-air-quality/air-quality.zip").is_file(),
                          timing_scope="Verified order, units, medians and ranges of archived measurements",
                          results_sha256=digest(HERE/"results.json"),timing_sha256=digest(HERE/"timing.json"),
                          verifier_sha256=digest(Path(__file__)),streams=audit),indent=2,allow_nan=False))


if __name__=="__main__":
    main()
