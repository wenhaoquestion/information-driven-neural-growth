"""Auditable before/after records for a route's first qualifying birth."""
from collections import Counter
import math

import numpy as np


GATED=("selected","blind","explicit")
SEARCH=(*GATED,"exact")


def loss(eta,y):
    x=(1-2*y)*eta
    return max(0.,x)+math.log1p(math.exp(-abs(x)))


def sigmoid(eta):
    e=math.exp(-abs(eta))
    return 1/(1+e) if eta>=0 else e/(1+e)


def pid(pair):
    if pair is None:
        return None
    i,j=map(int,pair)
    return i*(89-i)//2+j-i-1


def state_values(s,a):
    if a=="explicit":
        return list(map(float,s.explicit))
    return {"coordinates":s.second_factors.tolist(),"accumulators":s.second_factor_accumulator.tolist()}


class Trace:
    def __init__(self,models,routes,allowed):
        self.births={str(r):{"route":r,"status":"censored","eligible_pairs":len(allowed[r]),"scored_visits":0,
                            "common_prefix_rows":0,"qualifying":None,"arms":{}} for r in routes}
        self.tests={a:[] for a in SEARCH}
        self.nominations={a:[] for a in SEARCH}
        for a in SEARCH:
            for r in routes:
                pair=models[a].window(r)["candidate_pair"]
                if pair is not None:
                    self.nominations[a].append(dict(route=r,step=0,route_visit=0,pair=list(pair),score=None,
                                                    eligible_count=len(allowed[r]),first_possible_local_visit=1))

    def observe_issue(self,models,tickets,probabilities,r,q,stamp,local,step,y):
        ts=stamp.isoformat()
        route=self.births[str(r)]
        route["scored_visits"]+=1
        route["last_observed_timestamp"]=ts
        birth=route["qualifying"]
        prefix=birth is None or local==birth["local_visit"]+1
        if prefix:
            assert all(probabilities[a]==probabilities["rank1"] and tickets[a].eta==tickets["rank1"].eta for a in GATED),(r,local)
            route["common_prefix_rows"]+=1
        if birth is None:
            assert all(tickets[a].candidate_pair==tickets["selected"].candidate_pair for a in GATED)
        record={}
        loc=dict(timestamp=ts,case=step,local_visit=local)
        for a in GATED:
            st=models[a].states[r]
            ticket=tickets[a]
            z=ticket.signs
            first=ticket.projection
            without=float(math.log(q)-math.log1p(-q)+st.main[0]+float(st.main[1:]@z)
                          +.5*(first*first-float(st.factors@st.factors)))
            effect=ticket.probability-sigmoid(without)
            record[a+"_rank1_component_eta"]=without
            record[a+"_new_structure_probability_effect"]=effect
            if birth is None:
                assert ticket.eta==without and effect==0
                continue
            item=route["arms"][a]
            item["later_visits"]+=1
            delta=loss(ticket.eta,y)-loss(without,y)
            item["same_state_extra_structure_loss_nats"]+=delta
            item["trajectory_minus_rank1_nats"]+=loss(ticket.eta,y)-loss(tickets["rank1"].eta,y)
            if local==birth["local_visit"]+1:
                assert effect==0 and ticket.eta==without
                item["first_subsequent_issue"]={**loc,"p":ticket.probability,"extra_logit":ticket.eta-without}
            if effect!=0 and item["first_exact_influence"] is None:
                item["first_exact_influence"]={**loc,"probability_effect":effect}
            if abs(effect)>=1e-12 and item["first_material_influence"] is None:
                item["first_material_influence"]={**loc,"probability_effect":effect,"new_logit_term":ticket.eta-without}
            if abs(ticket.probability-probabilities["rank1"])>=1e-12 and item["first_path_divergence"] is None:
                item["first_path_divergence"]={**loc,"probability_effect":ticket.probability-probabilities["rank1"]}
        for a in SEARCH:
            record[a+"_candidate"]=pid(tickets[a].candidate_pair)
        return record

    def observe_update(self,models,tickets,r,stamp,local,step,y):
        ts=stamp.isoformat()
        route=self.births[str(r)]
        born=route["qualifying"]
        record={}
        for a in SEARCH:
            model=models[a]
            test=model.last_test
            closed=test and test["step"]==step
            record[a+"_exit"]=test["status"] if closed else ""
            record[a+"_log_e5"]=test["log_e5"] if closed else ""
            if closed:
                assert test["age"]==64 and tuple(test["pair"])==tuple(tickets[a].candidate_pair)
                assert (test["log_e5"]>=math.log(10))==test["admitted"]
                self.tests[a].append({**test,"timestamp":ts})
                nom=model.last_nomination
                if nom and nom["step"]==step:
                    self.nominations[a].append({**nom,"first_possible_local_visit":local+1})
        triggered=[a for a in GATED if models[a].last_birth and models[a].last_birth["step"]==step]
        if triggered:
            assert tuple(triggered)==GATED and born is None
            ref=models["selected"].last_test
            assert all(models[a].last_test==ref for a in GATED)
            route.update(status="opened",qualifying=dict(timestamp=ts,local_visit=local,case=step,pair=list(ref["pair"]),
                pair_id=pid(ref["pair"]),confirmation_start=ref["start_route_visit"],log_e5=ref["log_e5"]))
            for a in GATED:
                st=models[a].states[r]
                coord=models[a].last_birth["coordinate"]
                for name in ("main","accumulator","factors","factor_accumulator"):
                    assert np.array_equal(getattr(st,name),getattr(models["rank1"].states[r],name))
                if a=="explicit":
                    assert list(st.explicit)==[0.,1.]
                else:
                    assert np.count_nonzero(st.second_factors)==1 and st.second_factors[coord]==1/math.sqrt(44)
                    assert np.all(st.second_factor_accumulator==1.)
                route["arms"][a]={"coordinate":coord,"initial_new_parameters":state_values(st,a),
                    "later_visits":0,"first_subsequent_issue":None,"first_training":None,"first_exact_influence":None,
                    "first_material_influence":None,"first_path_divergence":None,
                    "same_state_extra_structure_loss_nats":0.,"trajectory_minus_rank1_nats":0.}
            record["confirmed_pair"]=pid(ref["pair"])
            record["selected_anchor"]=models["selected"].last_birth["coordinate"]
            record["blind_anchor"]=models["blind"].last_birth["coordinate"]
        else:
            record.update(confirmed_pair="",selected_anchor="",blind_anchor="")
        if born and local==born["local_visit"]+1:
            for a in GATED:
                st=models[a].states[r]
                route["arms"][a]["first_training"]={"timestamp":ts,"case":step,"local_visit":local,
                    "residual":y-tickets[a].probability,"after":state_values(st,a)}
        return record

    def finish(self,models,final):
        result={}
        for a in SEARCH:
            assert len(self.tests[a])==final[a]["closed_tests"] and len(self.nominations[a])==final[a]["nominations"]
            result[a]={"tests":self.tests[a],"nominations":self.nominations[a],
                       "eligible_pool_histogram":dict(Counter(n["eligible_count"] for n in self.nominations[a])),
                       "terminal_windows":{r:models[a].window(int(r)) for r in self.births}}
        assert self.tests["selected"]==self.tests["blind"]==self.tests["explicit"]
        assert self.nominations["selected"]==self.nominations["blind"]==self.nominations["explicit"]
        return self.births,result
