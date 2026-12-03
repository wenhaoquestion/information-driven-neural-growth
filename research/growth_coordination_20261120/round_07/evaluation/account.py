"""Reconcile registered search windows with observed forecast-before-label tickets.

The accounting owns no model and consumes no future observations. One instance
tracks all six policies on one chronological stream; no counters span streams.
"""
from collections import Counter, defaultdict
from dataclasses import dataclass, field
import math
from operator import index


POLICIES = ("dense_share", "square_share", "dense_reset", "square_reset",
            "dense_append", "square_append")
PAIRS = ("share", "reset", "append")
FIELDS = ("p", "served", "slot", "scheduled", "probe", "review", "admit", "evict")


def calendar_slot(visit, j, block, schedule):
    """Return (feature, sweep ID), both None while the square schedule is idle."""
    cycle, offset = divmod(visit - 1, j * block)
    if schedule == "square":
        root = math.isqrt(cycle)
        if root * root != cycle:
            return None, None
        cycle = root
    return offset // block, cycle


def check(condition, message):
    if not condition:
        raise ValueError(message)


@dataclass
class RouteState:
    ids: tuple
    warm: tuple
    stopped: bool = False
    prior_admissions: set = field(default_factory=set)
    evicted: dict = field(default_factory=dict)
    absent_probe_visits: Counter = field(default_factory=Counter)
    absent_reviews: Counter = field(default_factory=Counter)
    first_probe: dict = field(default_factory=dict)
    milestones: dict = field(default_factory=dict)
    open_probe: int | None = None


@dataclass
class Period:
    losses: dict = field(default_factory=lambda: defaultdict(list))
    counts: dict = field(default_factory=lambda: defaultdict(Counter))
    n: int = 0
    positives: int = 0

    def record(self, policy, loss, work):
        self.losses[policy].append(loss)
        self.counts[policy].update(work)

    def contrasts(self, policies):
        contrasts = {}
        for kind in PAIRS:
            dense, square = f"dense_{kind}", f"square_{kind}"
            if dense not in policies or square not in policies:
                continue
            delta = math.fsum(s-d for s,d in zip(self.losses[square], self.losses[dense], strict=True))
            d, s = self.counts[dense], self.counts[square]
            saved = d["proposal_forecasts"] - s["proposal_forecasts"]
            total_saved = d["candidate_forecasts"] - s["candidate_forecasts"]
            if total_saved == 0 and delta == 0:
                dominance = "tie"
            elif total_saved >= 0 and delta <= 0:
                dominance = "square_dominates"
            elif total_saved <= 0 and delta >= 0:
                dominance = "dense_dominates"
            else:
                dominance = "tradeoff"
            contrasts[kind] = dict(square_minus_dense_loss_nats=delta,
                square_minus_dense_nats_per_1000=1000*delta/self.n if self.n else None,
                loss_total_work_comparison=dominance,
                dense_minus_square_probe_pairs=saved, dense_minus_square_candidate_pairs=total_saved,
                nats_per_avoided_probe_pair=delta/saved if saved > 0 else None,
                nats_per_avoided_candidate_pair=delta/total_saved if total_saved > 0 else None)
        return contrasts

    def report(self, policies):
        return dict(n=self.n, positive=self.positives,
                    loss_nats={a:math.fsum(self.losses[a]) for a in policies},
                    work={a:dict(self.counts[a]) for a in policies},
                    contrasts=self.contrasts(policies))


class StudyAccount:
    def __init__(self, policies=POLICIES, j=45, block=64):
        self.policies = tuple(policies)
        check(j >= 4 and block > 0, "invalid block or dictionary size")
        check(self.policies and len(self.policies) == len(set(self.policies))
              and set(self.policies) <= set(POLICIES), "invalid policies")
        self.j, self.block = j, block
        self.columns = ("timestamp", "y", "route", "local_visit",
                        *(f"{a}_{f}" for a in self.policies for f in FIELDS))
        self.stream = Period()
        self.months, self.routes = defaultdict(Period), defaultdict(Period)
        self.states, self.events = {}, []
        self.first = self.last = None
        self.paired_prefix = Counter()
        self.roster_strings = {}

    def observe(self, timestamp, y, route, local_visit, frames):
        """Frames have p, served, scheduled, probe, review, admission and eviction."""
        check(set(frames) == set(self.policies), "missing or unexpected policy frame")
        check(y in (0,1), "label must be binary")
        stamp = timestamp if isinstance(timestamp,str) else timestamp.isoformat()
        month = stamp[:7]
        check(len(month)==7 and month[4]=="-", "invalid timestamp")
        # Lexicographic timestamp order is unreliable across UTC offset changes;
        # the model runner checks physical chronology with source datetime values.
        route = int(route)
        regional = self.routes[route]
        check(local_visit==regional.n+1, f"unexpected visit on route {route}")
        self.first = self.first or stamp
        self.last = stamp
        periods = self.stream, self.months[month], regional
        for period in periods:
            period.n += 1
            period.positives += int(y)
        row = dict(timestamp=stamp,y=int(y),route=route,local_visit=local_visit)
        cycle = self.j*self.block
        at_start = (local_visit-1) % self.block == 0
        at_end = local_visit % self.block == 0
        for a in self.policies:
            f = frames[a]
            sched, kind = a.split("_")
            slot, _ = calendar_slot(local_visit, self.j, self.block, sched)
            roster = tuple(map(index,f["served"]))
            state_key = a, route
            if state_key not in self.states:
                check(len(roster)==3 and len(set(roster))==3 and all(0<=j<self.j for j in roster),
                      f"{a}: expected three distinct commissioned residents")
                self.states[state_key] = RouteState(roster,roster)
            state = self.states[state_key]
            check(roster==state.ids, f"{a}: pre-label residents disagree at {stamp}")
            stopped = state.stopped
            scheduled = None if stopped else slot
            checked = f["scheduled"]
            check(checked==scheduled or (stopped and checked==slot),
                  f"{a}: schedule mismatch at {stamp}")
            probe, review = f["probe"], bool(f["review"])
            expected_probe = scheduled if scheduled not in roster else None
            check(probe == expected_probe and review == (probe is not None and at_end),
                  f"{a}: numerical probe/review disagrees at {stamp}")
            incoming, outgoing = (None if f[key] is None else index(f[key]) for key in ("admission","eviction"))
            won = incoming is not None
            check((not won and outgoing is None) or
                  (won and review and incoming==probe and
                   ((kind=="append" and outgoing is None) or (kind!="append" and outgoing in roster))),
                  f"{a}: invalid promotion or eviction at {stamp}")
            p = float(f["p"])
            check(0 < p < 1, f"{a}: probability outside (0,1)")
            loss = -math.log(p) if y else -math.log1p(-p)
            probing = int(probe is not None)
            prior = len(roster)
            ever = incoming in state.prior_admissions if won else False
            return_warm = won and incoming in state.warm
            reacquired = won and incoming in state.evicted
            work = dict(
                forecast_calls=1, update_calls=1, served_candidate_forecasts=prior,
                served_candidate_updates=prior, proposal_forecasts=probing,
                proposal_updates=probing, candidate_forecasts=prior+probing,
                candidate_updates=prior+probing, proposal_reviews=int(review), promotions=int(won),
                share_transitions=int(review and kind!="reset"),
                prior_resets=int(won and kind=="reset"), resident_opportunity_skips=int(
                    not stopped and slot is not None and slot in roster),
                idle_between_sweeps=int(not stopped and slot is None), stopped_search_visits=int(stopped),
                nominal_sweep_starts=int(slot==0 and at_start),
                nominal_sweep_completions=int(slot==self.j-1 and at_end),
                seeking_sweep_starts=int(not stopped and slot==0 and at_start),
                seeking_sweep_completions=int(not stopped and slot==self.j-1 and at_end),
                probe_windows_started=int(probing and at_start), first_explicit_admissions=int(won and not ever),
                repeat_explicit_admissions=int(ever), warm_feature_readmissions=int(return_warm),
                readmissions_after_eviction=int(reacquired),
                cold_first_service=int(won and not reacquired), visits_with_four_residents=int(prior==4))
            work.update(
                suppressed_resident_windows_started=int(not stopped and slot in roster and at_start),
                suppressed_resident_windows_completed=int(not stopped and slot in roster and at_end),
                incumbent_forecasts=1,incumbent_updates=1,
                forecast_candidate_bit_reads=prior+probing,update_candidate_bit_reads=prior+probing,
                offset_weight_updates=5*(prior+probing+1),mixture_forecast_terms=prior+1,
                mixture_score_updates=prior+1,proposal_score_additions=(prior+1)*probing,
                review_score_reads=(2*prior+2)*int(review),
                mixture_transition_entries=(prior+1+int(kind=="append" and won))*int(review and kind!="reset"))
            if probing:
                state.open_probe = None if review else int(probe)
                if at_start:
                    state.milestones.setdefault("first_actual_probe", (local_visit, stamp, int(probe)))
                if review:
                    state.milestones.setdefault("first_actual_review", (local_visit, stamp, int(probe)))
                state.absent_probe_visits[probe] += 1
                state.first_probe.setdefault(probe,(local_visit,stamp))
                if review:
                    state.absent_reviews[probe] += 1
            if won:
                state.milestones.setdefault("first_admission",(local_visit,stamp,incoming))
                if reacquired:
                    state.milestones.setdefault("first_readmission_after_eviction",(local_visit,stamp,incoming))
                absent_since, last_eviction = state.evicted.get(incoming,(0,None))
                first_probe_visit, first_probe_time = state.first_probe.pop(incoming)
                after = list(roster)
                if kind=="append":
                    after.append(incoming)
                    state.stopped = True
                else:
                    after[after.index(outgoing)] = incoming
                    state.evicted[outgoing] = (local_visit,stamp)
                self.events.append(dict(arm=a,case=self.stream.n,timestamp=stamp,route=route,
                    local_visit=local_visit,incoming=incoming,outgoing=outgoing,before=list(roster),after=after,
                    first_explicit_admission=not ever,returning_warm_feature=bool(return_warm),
                    readmission_after_eviction=bool(reacquired),last_eviction_timestamp=last_eviction,
                    earliest_eligible_local_visit=absent_since+1,
                    local_visits_since_eviction_or_deployment=local_visit-absent_since,
                    first_probe_visit_since_absence=first_probe_visit,first_probe_timestamp_since_absence=first_probe_time,
                    probe_visits_since_absence=state.absent_probe_visits.pop(incoming),
                    complete_reviews_since_absence=state.absent_reviews.pop(incoming),
                    first_possible_served_local_visit=local_visit+1))
                state.prior_admissions.add(incoming)
                state.ids=tuple(after)
            for period in periods:
                period.record(a,loss,work)
            if roster not in self.roster_strings:
                self.roster_strings[roster] = ",".join(map(str,roster))
            for k,v in zip(FIELDS,(p,self.roster_strings[roster],slot,scheduled,probe,int(review),incoming,outgoing)):
                row[f"{a}_{k}"] = "" if v is None else v
        if local_visit<=2*cycle:
            for kind in PAIRS:
                dense, square = f"dense_{kind}", f"square_{kind}"
                if dense in frames and square in frames:
                    check(all(row[f"{dense}_{f}"]==row[f"{square}_{f}"] for f in FIELDS),
                          f"{kind}: dense/square differ within shared clock prefix at {stamp}")
                    self.paired_prefix[kind] += 1
        return row

    def finish(self, final_state_work=None, timing_ns=None):
        report = self.stream.report(self.policies)
        relevant = ("forecast_calls","update_calls","served_candidate_forecasts","served_candidate_updates",
                    "proposal_forecasts","proposal_updates","candidate_forecasts","candidate_updates",
                    "proposal_reviews","promotions","share_transitions","prior_resets","incumbent_forecasts",
                    "incumbent_updates","forecast_candidate_bit_reads","update_candidate_bit_reads",
                    "offset_weight_updates","mixture_forecast_terms","mixture_score_updates","proposal_score_additions",
                    "review_score_reads","mixture_transition_entries")
        for a in self.policies:
            counts = self.stream.counts[a]
            check(counts["proposal_forecasts"] + counts["resident_opportunity_skips"] +
                  counts["idle_between_sweeps"] + counts["stopped_search_visits"] == self.stream.n,
                  f"{a}: search states do not partition deployment")
            if final_state_work is None:
                continue
            actual = final_state_work[a]
            for key in relevant:
                if key in actual:
                    check(actual[key]==counts[key],f"{a}: observed {key}={counts[key]}, model {actual[key]}")
            if "route_visits" in actual:
                observed = {str(r):v.n for r,v in self.routes.items()}
                check({r:n for r,n in actual["route_visits"].items() if n}==observed,
                      f"{a}: final route visit totals disagree")
            if "selected" in actual:
                for route in self.routes:
                    check(tuple(actual["selected"][str(route)])==self.states[a,route].ids,
                          f"{a}: final resident IDs disagree on route {route}")
        routes = {str(r):period.report(self.policies) for r,period in sorted(self.routes.items())}
        for route,period in self.routes.items():
            states = {}
            for a in self.policies:
                state = self.states[a,route]
                meters = period.counts[a]
                open_visits = period.n % self.block if state.open_probe is not None else 0
                check(meters["proposal_forecasts"] == self.block*meters["proposal_reviews"]+open_visits,
                      f"{a}: full and partial probe windows disagree on route {route}")
                check(meters["probe_windows_started"]==meters["proposal_reviews"]+int(open_visits>0),
                      f"{a}: probe window count mismatch on route {route}")
                states[a] = dict(initial_roster=list(state.warm), final_roster=list(state.ids),
                    final_probe_feature_if_incomplete=state.open_probe, final_partial_probe_visits=open_visits,
                    milestones={k:{"local_visit":v[0],"timestamp":v[1],"feature":v[2]}
                                for k,v in state.milestones.items()})
            routes[str(route)]["policy_states"] = states
        for e in self.events:
            e["subsequent_served_forecast_observed"] = self.routes[e["route"]].n > e["local_visit"]
        return dict(
            deployment=dict(n=self.stream.n,positive=self.stream.positives,first=self.first,last=self.last,
                visits_by_route={k:v["n"] for k,v in routes.items()},loss_nats=report["loss_nats"],
                local_shared_prefix=2*self.j*self.block,
                exact_dense_square_shared_prefix_rows=dict(self.paired_prefix),
                routes_wholly_in_common_prefix=[k for k,v in routes.items() if v["n"]<=2*self.j*self.block]),
            work=report["work"],monthly={m:p.report(self.policies) for m,p in sorted(self.months.items())},
            routes=routes,admissions=self.events,contrasts=report["contrasts"],
            reported_work=final_state_work,timing_ns=timing_ns,
            definitions=dict(
                probe_pair="One actual shadow forecast and its matching label update.",
                timing="Native per-operation timing records are supplied by the runner, outside this reconciliation.",
                observable_wait="Local route visits from deployment start or last eviction through admission label, inclusive. True regime onset and detection delay are unknown on these historical streams.",
                returned="A warm feature is readmitted on its first or later explicit admission. Explicit repeats require a prior admission during deployment.",
                ratio="Square minus dense paired log loss divided by dense minus square realized work. Undefined when the work saving is zero or negative.",
                acquisition="The admission affects the next forecast on that route, if observed. A closing review never benefits its own forecast.",
                schedule="The slot column follows the nominal schedule. Scheduled suppresses the slot after an append-once policy stopped. A resident scheduled slot performs no probe."))
