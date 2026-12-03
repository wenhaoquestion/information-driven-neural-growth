"""Chronological pair-search reconciliation from pre-label numerical tickets."""
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from hashlib import sha256
from itertools import combinations
import json
import math
from operator import index


def check(ok, message):
    if not ok:
        raise ValueError(message)


def loss(eta, y):
    """Bernoulli negative log likelihood, including probabilities rounded to 0/1."""
    a = -eta if y else eta
    return max(a, 0.) + math.log1p(math.exp(-abs(a)))


def sigmoid(x):
    v = math.exp(-abs(x))
    return 1/(1+v) if x>=0 else v/(1+v)


def stamp_of(timestamp):
    return timestamp if isinstance(timestamp,str) else timestamp.isoformat()


def nullable(v):
    return "" if v is None else v


def location(stamp, visit, case):
    return dict(timestamp=stamp,local_visit=visit,case=case)


class WarmScreenAccount:
    """Digest issued warm-main predictions and their subsequently realized residuals."""
    def __init__(self,j=45):
        self.pairs = math.comb(j,2)
        self.by_route = defaultdict(list)
        self.digest = sha256()

    def observe(self,timestamp,route,p,y,eta=None):
        check(y in (0,1) and 0<=p<=1 and (eta is None or math.isfinite(eta)), "invalid warm frame")
        if eta is not None:
            check(abs(sigmoid(eta)-p)<=2e-15, "warm probability/logit disagree")
        stamp, r, p, y = stamp_of(timestamp), index(route), float(p), int(y)
        residual = y-p
        self.by_route[r].append(residual)
        self.digest.update((json.dumps([stamp,r,y,p.hex(),residual.hex(),
                                        None if eta is None else float(eta).hex()],
                                      ensure_ascii=True,separators=(",",":"))+"\n").encode())
        return dict(timestamp=stamp,route=r,y=y,p_preupdate=p,residual=residual)

    def finish(self):
        routes = {str(r):dict(n=len(rr),residual_sum=math.fsum(rr),residual_square_sum=math.fsum(x*x for x in rr),
                              logical_pair_cases=len(rr)*self.pairs,logical_offset_evidence_updates=5*len(rr)*self.pairs)
                  for r,rr in sorted(self.by_route.items())}
        n = sum(v["n"] for v in routes.values())
        return dict(n=n,pair_count=self.pairs,logical_pair_cases=n*self.pairs,
                    logical_offset_evidence_updates=5*n*self.pairs,per_route=routes,
                    residual_ledger_sha256=self.digest.hexdigest(),
                    digest_encoding="JSON lines [timestamp,route,y,p.hex(),(y-p).hex(),eta.hex() or null].")


@dataclass
class Period:
    n:int=0
    positives:int=0
    losses:dict=field(default_factory=lambda:defaultdict(list))
    work:Counter=field(default_factory=Counter)
    occupancy:Counter=field(default_factory=Counter)
    observed:set=field(default_factory=set)
    reviewed:set=field(default_factory=set)
    rounded_zero:Counter=field(default_factory=Counter)
    rounded_one:Counter=field(default_factory=Counter)
    same_state_deltas:list=field(default_factory=list)
    marginal_deltas:dict=field(default_factory=lambda:defaultdict(list))

    def add(self,y,losses,work,k,probe,review,probabilities,joint_ablation,marginals):
        self.n+=1
        self.positives+=int(y)
        self.work.update(work)
        self.occupancy[k]+=1
        if probe is not None:
            self.observed.add(probe)
            if review:
                self.reviewed.add(probe)
        self.same_state_deltas.append(joint_ablation)
        for pair_id,delta in marginals:
            self.marginal_deltas[pair_id].append(delta)
        for name,value in losses.items():
            self.losses[name].append(value)
            self.rounded_zero[name]+=int(probabilities[name]==0)
            self.rounded_one[name]+=int(probabilities[name]==1)

    def report(self,grow):
        result={}
        for other,trajectory in self.losses.items():
            if other!=grow:
                delta=math.fsum(x-y for x,y in zip(self.losses[grow],trajectory,strict=True))
                result[other]=dict(growing_minus_comparator_nats=delta,nats_per_1000=1000*delta/self.n)
        return dict(n=self.n,positive=self.positives,loss_nats={a:math.fsum(v) for a,v in self.losses.items()},
                    contrasts=result,work=dict(self.work),occupancy={str(i):v for i,v in sorted(self.occupancy.items())},
                    unique_pairs_probed=len(self.observed),unique_pairs_reviewed=len(self.reviewed),
                    rounded_to_zero=dict(self.rounded_zero),rounded_to_one=dict(self.rounded_one),
                    growing_minus_same_state_all_pairs_ablated_nats=math.fsum(self.same_state_deltas),
                    growing_minus_same_state_one_pair_ablated_nats={str(k):math.fsum(v) for k,v in self.marginal_deltas.items()})


@dataclass
class RouteState:
    n:int=0
    ids:tuple=()
    coefficients:tuple=()
    scores:list=field(default_factory=lambda:[0.]*5)
    block_start:dict|None=None
    block_visits:int=0
    last_probe:int|None=None
    events:dict=field(default_factory=dict)
    path:dict=field(default_factory=dict)


class GrowthAccount:
    """One stream; frame roster/weights and whole-policy logits are pre-label."""
    def __init__(self,j=45,block=64,capacity=4,grow_key="grow",main_key="main"):
        check(j>=2 and block>=1 and capacity>=1,"invalid dimensions")
        self.j,self.block=j,block
        self.pairs=list(combinations(range(j),2))
        self.pair_id={pair:i for i,pair in enumerate(self.pairs)}
        self.capacity=min(capacity,len(self.pairs))
        self.grow,self.main=grow_key,main_key
        self.stream=Period()
        self.months=defaultdict(Period)
        self.route_period=defaultdict(Period)
        self.states=defaultdict(RouteState)
        self.events,self.reviews=[],[]
        self.path={}
        self.first=self.last=None
        self.names=None
        self.max_bf_difference=0.

    def ordinal(self,pair):
        if pair is None:
            return None
        try:
            i=index(pair)
        except TypeError:
            i=self.pair_id[tuple(pair)]
        check(0<=i<len(self.pairs),"pair outside dictionary")
        return i

    def observe(self,timestamp,y,route,local_visit,bits,probabilities,frame,logits):
        stamp,route=stamp_of(timestamp),index(route)
        check(y in (0,1) and len(bits)==self.j, "invalid label or input width")
        check(probabilities.keys()==logits.keys(),"probability and logit rosters disagree")
        if self.names is None:
            self.names=tuple(logits)
            if self.grow=="grow" and self.grow not in logits:
                self.grow="growing"
            if self.main=="main" and self.main not in logits:
                self.main="linear"
        check(set(self.names)==set(logits) and self.grow in logits and self.main in logits,"policy list changed")
        check(all(math.isfinite(v) and abs(sigmoid(v)-probabilities[a])<=2e-15 for a,v in logits.items()),
              "probability does not match its retained pre-label logit")
        y=int(y)
        state=self.states[route]
        check(local_visit==state.n+1, "route visit sequence mismatch")
        cur=location(stamp,local_visit,self.stream.n+1)
        ids=tuple(map(self.ordinal,frame["served"]))
        coefs=tuple(map(float,frame["coefficients"]))
        check(ids==state.ids and coefs==state.coefficients,"growth roster or coefficients changed between route visits")
        eta=float(frame["eta"])
        check(eta==logits[self.grow],"ticket and served growth logit disagree")
        eligible=len(ids)<self.capacity
        slot=((local_visit-1)//self.block)%len(self.pairs)
        expected=slot if eligible and slot not in ids else None
        probe=self.ordinal(frame["probe"])
        check(expected==probe,"actual challenger disagrees with route clock or roster")
        review=bool(frame["review"])
        check(review==(probe is not None and local_visit%self.block==0),"unexpected/missing closing review")
        incoming=self.ordinal(frame["admission"])
        new_ids=tuple(map(self.ordinal,frame["after_ids"]))
        updated=tuple(map(float,frame["after_coefficients"]))
        check(new_ids==(ids if incoming is None else ids+(incoming,)) and len(updated)==len(new_ids)
              and all(math.isfinite(v) for v in updated),"post-label roster or coefficient shape disagrees")
        check(incoming is None or (review and probe==incoming and updated[-1]==0.),"addition must insert exactly zero")
        def sign(pair_id):
            i,j=self.pairs[pair_id]
            a,b=bits[i],bits[j]
            check(a in (0,1) and b in (0,1),"product requires binary bits")
            return (2*int(a)-1)*(2*int(b)-1)
        probability=float(probabilities[self.grow])
        main_p=float(probabilities[self.main])
        all_losses={a:loss(v,y) for a,v in logits.items()}
        path_delta=probability-main_p
        if path_delta!=0:
            for effect in (self.path,state.path):
                effect.setdefault("first_exact_probability_divergence",dict(**cur,route=route,difference=path_delta))
        if abs(path_delta)>1e-12:
            for effect in (self.path,state.path):
                effect.setdefault("first_probability_divergence_over_1e_12",dict(**cur,route=route,difference=path_delta))
        if eta!=logits[self.main]:
            for effect in (self.path,state.path):
                effect.setdefault("first_logit_divergence",dict(**cur,route=route,difference=eta-logits[self.main]))
        signs=[sign(pair_id) for pair_id in ids]
        contributions=[weight*s for weight,s in zip(coefs,signs,strict=True)]
        main_eta=None if frame.get("main_eta") is None else float(frame["main_eta"])
        def fold_terms(omit=None):
            # Match the served kernel's left-to-right pair sum, followed by
            # exactly one addition to the fitted main backbone.
            total=0.
            for pos,term in enumerate(contributions):
                total+=0. if pos==omit else term
            return main_eta+total
        if main_eta is not None:
            check(fold_terms()==eta,"retained main backbone and interactions do not reproduce the issued logit")

        marginal_effects=[]
        marginal_losses=[]
        for n,(pair_id,coef) in enumerate(zip(ids,coefs,strict=True)):
            s=signs[n]
            term=contributions[n]
            without=eta-term if main_eta is None else fold_terms(omit=n)
            effect=sigmoid(eta)-sigmoid(without)
            marginal_effects.append(effect)
            delta_loss=all_losses[self.grow]-loss(without,y)
            marginal_losses.append((pair_id,delta_loss))
            event=state.events[pair_id]
            event["served_forecasts_after_admission"]+=1
            event["_marginals"].append(delta_loss)
            event["observed_ablation_effect_rows"]+=int(effect!=0)
            event["observed_ablation_effect_rows_over_1e_12"]+=int(abs(effect)>1e-12)
            if event["first_served_forecast"] is None:
                check(coef==0 and effect==0,"first subsequent forecast failed zero preservation")
                event["first_served_forecast"]=dict(**cur,coefficient=coef,probability_effect=effect)
            if event["first_label_update_opportunity"] is None:
                event["first_label_update_opportunity"]=dict(**cur,before=coef,after=updated[n],residual=y-probability)
            if updated[n]!=coef and event["first_training_update"] is None:
                event["first_training_update"]=dict(**cur,before=coef,after=updated[n],residual=y-probability)
            for key,detected in (("first_nonzero_logit_term",term!=0),
                                  ("first_exact_ablation_effect",effect!=0),
                                  ("first_ablation_effect_over_1e_12",abs(effect)>1e-12),
                                  ("first_ablation_effect_at_least_1e_12",abs(effect)>=1e-12)):
                if detected and event[key] is None:
                    event[key]=dict(**cur,coefficient=coef,product=s,logit_term=term,
                                    probability_effect=effect,growing_minus_ablated_loss_nats=delta_loss)
        started=probe is not None and (local_visit-1)%self.block==0
        bf=None if frame["log_bf"] is None else float(frame["log_bf"])
        check((bf is not None)==review,"missing or stale closing evidence")
        if probe is not None:
            if started:
                state.scores=[0.]*5
                state.block_start=cur
                state.block_visits=0
            s=sign(probe)
            state.block_visits+=1
            state.last_probe=probe
            for i,d in enumerate((-2,-1,0,1,2)):
                state.scores[i]+=all_losses[self.grow]-loss(eta+d*s,y)
            if review:
                m=max(state.scores)
                independent=m+math.log(math.fsum(math.exp(v-m) for v in state.scores)/5)
                self.max_bf_difference=max(self.max_bf_difference,abs(bf-independent))
                check(abs(bf-independent)<=2e-9 and state.block_visits==self.block,
                      "block evidence disagrees with independent pre-label logit calculation")
                check((incoming is not None)==(bf>=math.log(10)),"threshold/admission disagree")
                self.reviews.append(dict(**cur,route=route,pair_id=probe,pair=list(self.pairs[probe]),
                    opening=state.block_start,log_bf=bf,independent_log_bf=independent,admitted=incoming is not None))
                state.block_visits=0
                state.last_probe=None
        if incoming is not None:
            event=dict(**cur,route=route,pair_id=incoming,pair=list(self.pairs[incoming]),inserted_coefficient=updated[-1],
                       served_forecasts_after_admission=0,observed_ablation_effect_rows=0,
                       observed_ablation_effect_rows_over_1e_12=0,first_served_forecast=None,first_label_update_opportunity=None,first_training_update=None,
                       first_nonzero_logit_term=None,first_exact_ablation_effect=None,first_ablation_effect_over_1e_12=None,first_ablation_effect_at_least_1e_12=None,
                       log_bf=bf,_marginals=[])
            self.events.append(event)
            state.events[incoming]=event
        k=len(ids)
        tested=int(probe is not None)
        # _prepare allocates the next eligible block after a closing label. Initial
        # preparation occurs at commission, even on subsequently unreached routes.
        next_slot=(slot+1)%len(self.pairs)
        next_prepare=eligible and local_visit%self.block==0 and len(new_ids)<self.capacity
        if next_prepare:
            comparisons=new_ids.index(next_slot)+1 if next_slot in new_ids else len(new_ids)
        else:
            comparisons=0
        next_reset=int(next_prepare and next_slot not in new_ids)
        work=dict(forecast_calls=1,update_calls=1,served_pair_products=k,served_pair_coefficient_updates=k,
                 shadow_pair_products=tested,shadow_component_forecasts=5*tested,shadow_evidence_updates=5*tested,
                 shadow_pair_operand_reads=2*tested,served_pair_operand_reads=2*k,main_coefficient_updates=self.j,
                 intercept_updates=1,accumulator_updates=1,reviews=int(review),admissions=int(incoming is not None),
                 eligible_probe_windows_started=int(started),resident_pair_skip_visits=int(eligible and slot in ids),
                 stopped_full_visits=int(not eligible),idle_capacity_slots=self.capacity-k,
                 eligible_windows_completed=int(review),eligible_visits=int(eligible),
                 resident_windows_skipped=int(eligible and slot in ids and (local_visit-1)%self.block==0),
                 joint_trained_parameter_updates=1+self.j+k,
                 visits_after_first_admission=int(k>0),
                 evidence_resets_after_closings=next_reset,evidence_reset_writes_after_closings=5*next_reset,
                 schedule_membership_comparisons=comparisons,shadow_mixture_terms=5*tested,
                 review_logsumexp_terms=5*int(review),admission_old_coefficient_copies=k*int(incoming is not None),
                 admission_old_index_copies=2*k*int(incoming is not None),
                 validation_bit_reads=self.j,forecast_bit_reads=self.j)
        self.first=self.first or stamp
        self.last=stamp
        no_pairs_eta=eta-math.fsum(contributions) if main_eta is None else main_eta
        joint_ablation=all_losses[self.grow]-loss(no_pairs_eta,y)
        for period in (self.stream,self.months[stamp[:7]],self.route_period[route]):
            period.add(y,all_losses,work,k,probe,review,probabilities,joint_ablation,marginal_losses)
        state.ids,state.coefficients,state.n=new_ids,updated,local_visit
        row=dict(timestamp=stamp,y=y,route=route,local_visit=local_visit,
                 served=",".join(map(str,ids)),coefficients=",".join(map(repr,coefs)),
                 products=",".join(map(str,signs)),terms=",".join(map(repr,contributions)),
                 ablation_probability_effects=",".join(map(repr,marginal_effects)),
                 scheduled=slot,probe=nullable(probe),review=int(review),log_bf=nullable(bf),admit=nullable(incoming),
                 after_served=",".join(map(str,new_ids)),after_coefficients=",".join(map(repr,updated)),
                 grow_minus_main_probability=path_delta,growing_main_backbone_eta=nullable(main_eta),same_state_all_pairs_ablated_eta=no_pairs_eta,
                 same_state_all_pairs_ablated_p=sigmoid(no_pairs_eta))
        for a in self.names:
            row["p_"+a]=float(probabilities[a])
            row["eta_"+a]=float(logits[a])
        return row

    def finish(self,warm_work=None,reported_work=None):
        root=self.stream.report(self.grow)
        routes={}
        for r,state in sorted(self.states.items()):
            rp=self.route_period[r].report(self.grow)
            check(rp["work"]["shadow_pair_products"]==self.block*rp["work"]["reviews"]+state.block_visits,
                  "partial and complete windows do not cover realized shadow work")
            rp.update(final_roster=list(state.ids),unused_slots=self.capacity-len(state.ids),
                      incomplete_probe=state.last_probe,incomplete_probe_visits=state.block_visits,
                      path_divergence=state.path)
            routes[str(r)]=rp
        if reported_work is not None:
            numerical=reported_work.get(self.grow,reported_work.get("growing",reported_work))
            for key in ("forecast_calls","update_calls","served_pair_products","served_pair_coefficient_updates",
                        "shadow_pair_products","shadow_component_forecasts","shadow_evidence_updates","reviews","admissions",
                        "shadow_mixture_terms","review_logsumexp_terms","admission_old_coefficient_copies",
                        "admission_old_index_copies","forecast_bit_reads","validation_bit_reads",
                        "schedule_membership_comparisons","intercept_updates","accumulator_updates"):
                if key in numerical:
                    check(numerical[key]==root["work"].get(key,0),"reported work mismatch: "+key)
            nw=root["work"]
            for model_field,ledger_field in (
                    ("served_product_operand_reads","served_pair_operand_reads"),
                    ("shadow_product_operand_reads","shadow_pair_operand_reads"),
                    ("main_slope_updates","main_coefficient_updates"),
                    ("probe_blocks_started","eligible_probe_windows_started"),
                    ("skipped_resident_blocks","resident_windows_skipped"),
                    ("skipped_resident_visits","resident_pair_skip_visits"),
                    ("stopped_capacity_visits","stopped_full_visits")):
                if model_field in numerical:
                    check(numerical[model_field]==nw.get(ledger_field,0),"reported work mismatch: "+model_field)
            if "route_visits" in numerical and "evidence_resets" in numerical:
                commissioned=len(numerical["route_visits"])
                resets=commissioned+nw.get("evidence_resets_after_closings",0)
                check(numerical["evidence_resets"]==resets and numerical["evidence_reset_writes"]==5*resets,
                      "initial and closing shadow workspace resets disagree")
                root["workspace_preparations"]=dict(commissioned=commissioned,after_closings=resets-commissioned,
                                                   all_preparations=resets,evidence_writes=5*resets)
            for r,v in numerical.get("route_visits",{}).items():
                check(v==self.route_period[int(r)].n,"reported route visits disagree")
            for r,roster in numerical.get("selected",{}).items():
                check(tuple(map(self.ordinal,roster))==self.states[int(r)].ids,"reported final roster disagrees")
        if reported_work and "fixed4" in reported_work and isinstance(warm_work,dict) and "logical_pair_cases" in warm_work:
            selection=reported_work["fixed4"].get("warm",{})
            if "selection_pair_products" in selection:
                check(selection["selection_pair_products"]==warm_work["logical_pair_cases"] and
                      selection["selection_pair_offset_evidence_additions"]==warm_work["logical_offset_evidence_updates"],
                      "warm logical screening opportunities disagree with fixed-four selection")
        events=[{**{k:v for k,v in e.items() if k!="_marginals"},
                 "sum_growing_minus_same_state_ablated_loss_nats":math.fsum(e["_marginals"])} for e in self.events]
        return dict(deployment={**root,"first":self.first,"last":self.last},monthly={
                        m:p.report(self.grow) for m,p in sorted(self.months.items())},routes=routes,
                    admissions=events,reviews=self.reviews,first_growth_vs_main_divergence=self.path,
                    max_abs_review_log_bf_error=self.max_bf_difference,warm_work=warm_work,reported_work=reported_work,
                    definitions=dict(ablation="Zero just this coefficient and repeat the historical sum when the fitted main backbone is supplied; otherwise subtract its signed product from the same forecast logit. Future states and other coefficients stay as actually trained. Effects do not decompose total policy loss.",
                        path="Compare with the separately trained main-only arm on identical inputs. Exact and absolute probability differences over 1e-12 are stored separately.",
                        evidence="Independent sum of five offset log likelihood ratios on actual eligible rows, using the retained growth logit and the same parent for each closing label.",
                        loss="Stable Bernoulli softplus of each retained pre-label logit, including rounded probabilities at zero or one.",
                        false_fills="No observed real-trial label identifies the true active pair or latent change point."))
