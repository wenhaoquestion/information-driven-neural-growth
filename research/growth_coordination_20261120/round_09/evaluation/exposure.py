"""Route-local exposure, post-admission influence and descriptive decisions."""
from collections import Counter, defaultdict
from itertools import combinations
import math

PAIRS = list(combinations(range(45), 2))
IDS = {p:i for i,p in enumerate(PAIRS)}
STATUS = {"abandoned":"early", "rejected":"reject", "admitted":"admit"}


def sigmoid(x):
    return 1/(1+math.exp(-x)) if x>=0 else math.exp(x)/(1+math.exp(x))


def loss(eta, y):
    x = eta if not y else -eta
    return max(0., x) + math.log1p(math.exp(-abs(x)))


class Exposure:
    def __init__(self, routes):
        self.routes = {r:Counter() for r in routes}
        self.started = defaultdict(set)
        self.completed = defaultdict(set)
        self.exits = []
        self.events = {}
        self.age = Counter()
        self.work = Counter()

    def track(self, model, ticket, before, stamp, route, local, step, y, base, early):
        state = model.states[route]
        ids, weights, main_eta = before
        new_weights = state.pair_weights.tolist()
        probe = ticket.candidate_pair
        candidate = None if probe is None else IDS[tuple(probe)]
        route_work = self.routes[route]
        route_work["visits"] += 1
        self.age[route] = 0 if candidate is None else self.age[route] + 1
        age = self.age[route]
        if candidate is not None:
            self.started[route].add(candidate)
            route_work["probe_visits"] += 1
            route_work["started_tests"] += int(age == 1)
            route_work["stop_checks"] += int(early and 8 <= age <= 63)
        route_work["served_products"] += len(ids)
        route_work["visits_with_served_pairs"] += bool(ids)
        location = dict(timestamp=stamp, route=route, local_visit=local, case=step)
        for pos,(pid,w) in enumerate(zip(ids,weights,strict=True)):
            event = self.events[(route,pid)]
            # The served kernel accumulates terms left-to-right before a single addition to main_eta.
            term_sum = 0.
            for j,wi in enumerate(weights):
                if pos!=j:
                    term_sum += wi*int(ticket.products[j])
            ablated_eta = main_eta + term_sum
            delta = ticket.probability - sigmoid(ablated_eta)
            event["subsequent_visits"] += 1
            event["same_state_ablated_loss_difference_nats"] += loss(ticket.eta,y)-loss(ablated_eta,y)
            if event["first_served"] is None:
                assert w==0. and delta==0.
                event["first_served"] = location
            if new_weights[pos]!=w and event["first_update"] is None:
                event["first_update"] = {**location,"before":w,"after":new_weights[pos]}
            for name,condition in (("first_exact_influence",delta!=0),("first_material_influence",abs(delta)>=1e-12)):
                if condition and event[name] is None:
                    event[name] = {**location,"delta_probability":delta,"coefficient":w}
        test = model.last_test
        status = ""
        evidence = ""
        if test and test["step"]==step:
            status = STATUS[test["status"]]
            assert test["age"]==age and IDS[tuple(test["pair"])]==candidate
            evidence = test["log_e4"] if status=="early" else test["log_e5"]
            if status=="early":
                assert early and 8<=age<64 and evidence<=-math.log(16)
            else:
                assert age==64 and (evidence>=math.log(10))==(status=="admit")
            route_work[status] += 1
            self.exits.append({**location,"start_local_visit":local-age+1,"pair_id":candidate,"age":age,
                               "status":status,"log_e4":test["log_e4"],"log_e5":test["log_e5"]})
            self.completed[route].add(candidate)
            self.age[route] = 0
        if status=="admit":
            assert new_weights[-1]==0 and len(new_weights)==len(weights)+1
            self.events[(route,candidate)] = {**location,"pair_id":candidate,"pair":list(PAIRS[candidate]),
                "log_e5":evidence,"subsequent_visits":0,"first_served":None,"first_update":None,
                "first_exact_influence":None,"first_material_influence":None,"same_state_ablated_loss_difference_nats":0.}
        return {"candidate":candidate if candidate is not None else "", "served":",".join(map(str,ids)),
                "weights":",".join(map(repr,weights)),"after_weights":",".join(map(repr,new_weights)),
                "exit":status,"age":age,"exit_log_evidence":evidence}

    def finish(self, model, final):
        routes={}
        for r,w in self.routes.items():
            done=sum(w[k] for k in ("early","admit","reject"))
            opened=w["started_tests"]-done
            assert opened==int(self.age[r]>0)
            routes[str(r)]={**w,"completed_tests":done,"distinct_started":len(self.started[r]),
                "distinct_completed":len(self.completed[r]),"open_probes":opened,
                "unfinished_observed_visits":self.age[r],"terminal_window":model.window(r)}
            self.work.update(w)
        w=self.work
        for own,kernel in (("early","abandoned"),("admit","admissions"),("probe_visits","shadow_pair_products"),
                           ("stop_checks","stop_checks"),("served_products","served_pair_products")):
            assert w[own]==final[kernel],(own,w[own],final[kernel])
        done = w["early"]+w["reject"]+w["admit"]
        assert done==final["closed_tests"]
        return dict(routes=routes,work=dict(w),distinct_started_anywhere=len(set().union(*self.started.values())),
                    distinct_completed_anywhere=len(set().union(*self.completed.values())),
                    completed_tests=done,early_abandon_fraction=w["early"]/done if done else None,
                    admissions=list(self.events.values()),tests=self.exits,
                    unused_slots=sum(4-len(ids) for ids in final["selected"].values()),
                    no_later_material_influence=sum(e["first_material_influence"] is None for e in self.events.values()),
                    positive_ablation_loss=sum(e["same_state_ablated_loss_difference_nats"]>0 for e in self.events.values()))
