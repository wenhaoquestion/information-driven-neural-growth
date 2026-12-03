"""Fake retained-record builders for software-only scientific validator tests.

No learner, engine, data loader, optimizer or forward is imported.
NumPy is used only for the prescribed fake-record permutation witnesses.
These deliberately synthetic values do not assert numerical training correctness.
The fixture cannot issue admission, certificate, execution capability or result grant.
"""
from __future__ import annotations

from copy import deepcopy
import hashlib
import json
import struct
import numpy as np
from pathlib import Path

# Shared grammar constructs fake call receipts, never numerical outputs. Tests
# independently assert inventory cardinalities and adversarial omissions.
from scientific_validator import CONFIG, SHAPE, PROTOCOL, SCHEMA, digest, derive_fit_calls, derive_utility_calls, derive_metric_bindings


SEEDS = (20114300, 20114301, 20114302, 20114303)
ARMS = ("candidate", "screened", "scratch")
GROUPS = ("p", "m", "v", "age")
KEYS = ("w", "b", "v", "c")


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def product(shape):
    n = 1
    for dimension in shape:
        n *= dimension
    return n


class Fixture:
    def __init__(self):
        self.bundle = {}
        self.admission = {}
        self.members = {}
        self._stream_refs = {}
        self._model_marker = 0.0

    def clone(self):
        """Copy JSON values in C and share only immutable raw byte objects.

        Python object aliases are not part of the serialized evidence contract.
        A separate members mapping permits adversarial byte replacement without
        changing the original fixture. No cached validation decision is reused.
        """
        result = Fixture()
        result.bundle = json.loads(json.dumps(self.bundle, allow_nan=False))
        result.admission = json.loads(json.dumps(self.admission, allow_nan=False))
        result.members = self.members.copy()
        return result

    def put(self, values, shape=None, dtype="<f8"):
        values = list(values)
        shape = list(shape if shape is not None else [len(values)])
        if product(shape) != len(values):
            raise ValueError("fixture shape does not match flat values")
        fmt = {"<f8": "d", "<i8": "q", "|u1": "B"}[dtype]
        raw = struct.pack("<" + str(len(values)) + fmt, *values)
        header = {"dtype": dtype, "shape": shape, "order": "C", "nbytes": len(raw)}
        encoded=canonical(header)
        identity = hashlib.sha256(b"R04-E04-TYPED-ARRAY-v2\0" + struct.pack(">Q", len(encoded)) + encoded + raw).hexdigest()
        self.members[identity] = raw
        return {"id": identity, "dtype": dtype, "shape": shape, "nbytes":len(raw)}

    def read_member(self, reference):
        return self.members[reference["id"]]

    def values(self, reference):
        raw = self.read_member(reference)
        fmt = {"<f8": "d", "<i8": "q", "|u1": "B"}[reference["dtype"]]
        return list(struct.unpack("<" + str(product(reference["shape"])) + fmt, raw))

    def state(self, width=8, *, step=0, ids=None, born=None, next_id=None):
        ids = list(range(width)) if ids is None else list(ids)
        born = [0] * width if born is None else list(born)
        shapes = {"w": [36,width], "b": [width], "v": [width,6], "c": [6]}
        state = {"step": step, "next_id": max(ids)+1 if next_id is None else next_id,
                 "ids": self.put(ids,[width],"<i8"), "born":self.put(born,[width],"<i8")}
        for group in GROUPS:
            state[group] = {}
            for key in KEYS:
                shape = shapes[key]
                value = (step if group == "age" else self._model_marker
                         if group == "p" and key == "w" else 0.0)
                state[group][key] = self.put([value]*product(shape), shape,
                                            "<i8" if group == "age" else "<f8")
        return state

    def advanced(self, state, epochs=1):
        result=deepcopy(state)
        result["step"]+=25*epochs
        for key in KEYS:
            ref=state["age"][key]
            result["age"][key]=self.put([v+25*epochs for v in self.values(ref)],ref["shape"],"<i8")
        return result

    def removed(self, state, index):
        result=deepcopy(state)
        ids=self.values(state["ids"]); born=self.values(state["born"]); width=len(ids)
        keep=[j for j in range(width) if j!=index]
        for group in GROUPS:
            for key in ("w","b","v"):
                ref=state[group][key]; values=self.values(ref)
                if key=="w":
                    chosen=[values[row*width+j] for row in range(36) for j in keep]; shape=[36,width-1]
                elif key=="b":
                    chosen=[values[j] for j in keep]; shape=[width-1]
                else:
                    chosen=[values[j*6+k] for j in keep for k in range(6)]; shape=[width-1,6]
                result[group][key]=self.put(chosen,shape,ref["dtype"])
        result["ids"]=self.put([ids[j] for j in keep],[width-1],"<i8")
        result["born"]=self.put([born[j] for j in keep],[width-1],"<i8")
        return result

    def grown(self, state, amount, event):
        result=deepcopy(state)
        ids=self.values(state["ids"]); born=self.values(state["born"]); width=len(ids)
        for group in GROUPS:
            for key in ("w","b","v"):
                ref=state[group][key]; values=self.values(ref)
                zero=0 if group=="age" else 0.0
                if key=="w":
                    chosen=[value for row in range(36) for value in values[row*width:(row+1)*width]+[zero]*amount]; shape=[36,width+amount]
                elif key=="b":
                    chosen=values+[zero]*amount; shape=[width+amount]
                else:
                    chosen=values+[zero]*(6*amount); shape=[width+amount,6]
                result[group][key]=self.put(chosen,shape,ref["dtype"])
        result["ids"]=self.put(ids+list(range(state["next_id"],state["next_id"]+amount)),[width+amount],"<i8")
        result["born"]=self.put(born+[event]*amount,[width+amount],"<i8")
        result["next_id"]+=amount
        return result


    def losses(self, value, *, gate=False):
        rows=662 if gate else 671
        return self.put([float(value)]*rows,[rows],"<f8")

    def correct(self, *, gate=False):
        rows=662 if gate else 671
        return self.put([1]*(rows//2)+[0]*(rows-rows//2),[rows],"<i8")

    def streams(self, epochs, seed):
        # Source-prescribed RNG only, producing synthetic row-permutation witnesses.
        streams=[]
        for epoch in epochs:
            key=(seed,epoch)
            if key not in self._stream_refs:
                values=np.random.default_rng(np.random.SeedSequence([seed,2,epoch])).permutation(3102).tolist()
                self._stream_refs[key]=self.put(values,[3102],"<i8")
            streams.append({"epoch":epoch,"indices":self._stream_refs[key]})
        return streams

    def candidate_event(self, end):
        before=self.state(step=(end-2)*25)
        event=end//5
        slot=end//20-1
        kind="grow" if slot%2==0 else "delete"
        challenge=self.grown(before,4,event) if kind=="grow" else self.removed(before,0)
        branches=[]
        checkpoint_ce=.25 if end==5 else .30+end/10000
        for branch_kind,initial,value in (("continue",before,checkpoint_ce),(kind,challenge,.40)):
            branches.append({"kind":branch_kind,"initial_state":deepcopy(initial),
                             "final_state":self.advanced(initial,2),
                             "losses":self.losses(value,gate=True)})
        return {"end_epoch":end,"before_state":before,"admitted":True,
                "branches":branches,"selected_order":0,"eligible_count":8}

    def screened_event(self, end):
        before=self.state(step=(end-2)*25)
        event=end//5
        initial=[("continue",before), ("grow",self.grown(before,4,event)),
                 ("grow",self.grown(before,5,event))]
        ranked_ids=list(range(8)) if event>=2 else []
        if ranked_ids:
            initial.append(("delete",self.removed(before,0)))
            deleted=deepcopy(before)
            for unused in range(4):
                deleted=self.removed(deleted,0)
            initial.append(("delete",deleted))
        branches=[]
        for order,(kind,state) in enumerate(initial):
            survivor=order in (0,1)
            branches.append({"kind":kind,"initial_state":deepcopy(state),
                             "midpoint_state":self.advanced(state),
                             "midpoint_losses":None if order==0 else self.losses(.20 if order==1 else .40,gate=True),
                             "final_state":self.advanced(state,2) if survivor else None,
                             "losses":self.losses((.25 if end==5 else .30+end/10000) if order==0 else .40,gate=True) if survivor else None})
        return {"end_epoch":end,"before_state":before,"ranked_ids":ranked_ids,
                "fallback":False,"eligible_count":len(ranked_ids),"branches":branches,"survivor_order":1,"selected_order":0}

    def fit(self, arm, seed):
        # Separate fake parameter bytes prevent an identical full state from
        # carrying conflicting metric witnesses across arms or seed identities.
        self._model_marker=.000001*((seed-SEEDS[0])*3+ARMS.index(arm)+1)
        checkpoints=[]
        for epoch in range(0,121,5):
            # Every checkpoint is retained; earliest minimum is uniquely epoch5.
            value=.25 if epoch==5 else .30+epoch/10000
            checkpoints.append({"epoch":epoch,"state":self.state(step=epoch*25),
                                "gate_losses":self.losses(value,gate=True),
                                "gate_correct":self.correct(gate=True)})
        events=[]
        if arm=="candidate":
            events=[self.candidate_event(end) for end in (20,40,60,80,100,120)]
        elif arm=="screened":
            events=[self.screened_event(end) for end in range(5,121,5)]
        ce={"candidate":.30,"screened":.31,"scratch":.31}[arm]
        return {"arm":arm,"seed":seed,"initial_state":self.state(),
                "terminal_state":self.state(step=3000),"terminal_epoch":120,
                "checkpoints":checkpoints,"selected_epoch":5,
                "selected_state":deepcopy(checkpoints[1]["state"]),
                "development":{"losses":self.losses(ce),"correct":self.correct()},
                "events":events,"calls":[],"streams":self.streams(range(120),seed)}

    def utility(self, fit):
        selected=fit["selected_state"]
        ids=self.values(selected["ids"]); born=self.values(selected["born"])
        base=self.values(fit["development"]["losses"])[0]
        continuation={"initial_state":deepcopy(selected),
                      "states":[self.advanced(selected),self.advanced(selected,2)],
                      "losses":self.losses(base-.005)}
        units=[]
        for index,identity in enumerate(ids):
            deleted=self.removed(selected,index)
            units.append({"id":identity,"born":born[index],
                          "initial_state":deleted,
                          "states":[self.advanced(deleted),self.advanced(deleted,2)],
                          "immediate_losses":self.losses(base+.004),
                          "recovered_losses":self.losses(base-.005+(.003 if index%2 else .001))})
        return {"arm":fit["arm"],"seed":fit["seed"],"selected_state":deepcopy(selected),
                "streams":self.streams((120,121),fit["seed"]),"continuation":continuation,
                "units":units,"calls":[]}


    def rebind(self, *, metrics=True):
        """Reseal a software fixture after adversarial edits.

        This method is deliberately NOT an admission API. Its trusted-audit flags
        are fake inputs for unit tests and confer no external authority. Keeping
        those inputs coherent lets negative tests reach the semantic checks.
        """
        if metrics:
            try:
                self.bundle["metric_bindings"]=derive_metric_bindings(self.bundle)
            except (KeyError,TypeError,IndexError):
                # Malformed negative fixtures retain the previous witness list;
                # validation, not this helper, owns structural rejection.
                pass
        inventory={}
        def collect(value):
            if isinstance(value,dict):
                if set(value)=={"id","dtype","shape","nbytes"}:
                    # Preserve the first entry even for adversarial conflicting
                    # references; the validator must reject the conflicting use.
                    if value["id"] not in inventory:
                        inventory[value["id"]] = deepcopy(value)
                else:
                    for child in value.values(): collect(child)
            elif isinstance(value,list):
                for child in value: collect(child)
        collect(self.bundle)
        for key in ("root_id","source_sha256","data_sha256","protocol_sha256","costs_sha256","config_sha256"):
            self.admission[key]=self.bundle[key]
        receipts=[{"seed":f["seed"],"arm":f["arm"],"phase":"fit","calls":f["calls"]}
                  for f in self.bundle["fits"]]
        receipts += [{"seed":u["seed"],"arm":u["arm"],"phase":"utility","calls":u["calls"]}
                     for u in self.bundle["utilities"]]
        receipts += [self.bundle["cohort_receipt"]]
        self.admission["partition_row_order_sha256"]=deepcopy(self.bundle["partition_row_order_sha256"])
        self.admission.update(bundle_sha256=digest(self.bundle),
                              metric_inventory_sha256=digest(self.bundle.get("metric_bindings",[])),
                              receipt_inventory_sha256=digest(receipts),
                              prior_attempt_inventory_sha256=digest(self.bundle["prior_attempts"]),
                              member_inventory=inventory)
        return self


def make_fixture():
    """Complete four-seed fake retained-record cohort; executes no model work."""
    fixture=Fixture()
    fits=[fixture.fit(arm,seed) for seed in SEEDS for arm in ARMS]
    for fit in fits:
        fit["calls"]=derive_fit_calls(fit)
    utilities=[fixture.utility(fit) for fit in fits if fit["arm"] in ("candidate","scratch")]
    for utility in utilities:
        utility["calls"]=derive_utility_calls(utility)
    root_id="FAKE-SOFTWARE-FIXTURE-NEVER-A-RUNTIME-ATTEMPT"
    observation={"root_id":root_id,"exit_code":0,"reaped":True,"poisoned":False,
                 "open_calls":[],"failed_calls":[],"complete":True}
    folder=Path(__file__).resolve().parent
    fixture.bundle={"schema":SCHEMA,"kind":"scientific","root_id":root_id,
                    "source_sha256":hashlib.sha256((folder/"scientific_validator.py").read_bytes()).hexdigest(),
                    "data_sha256":digest({"software_fixture_only":True,"no_data_loaded":True}),
                    "protocol_sha256":PROTOCOL,
                    "costs_sha256":hashlib.sha256((folder/"frozen_costs.py").read_bytes()).hexdigest(),
                    "config_sha256":digest(CONFIG),"shape":deepcopy(SHAPE),"seeds":list(SEEDS),
                    "execution":deepcopy(observation),"fits":fits,"utilities":utilities,
                    "partition_row_order_sha256":{name:digest({"fake_partition":name,"synthetic_rows":True})
                        for name in ("fit","gate","development")},
                    "cohort_receipt":{"category":"cohort_complete","cost":0,"fit_count":12,"utility_count":8},
                    "prior_attempts":[
                        {"attempt_id":"FAKE-PRIOR-FAILED","receipts":[
                            {"receipt_id":"FAKE-FAILED-01","completed_proxy":11,"reserved_proxy":17,"status":"failed"},
                            {"receipt_id":"FAKE-COMPLETE-02","completed_proxy":5,"reserved_proxy":5,"status":"complete"}]},
                        {"attempt_id":"FAKE-PRIOR-UNKNOWN","receipts":[
                            {"receipt_id":"FAKE-UNKNOWN-01","completed_proxy":3,"reserved_proxy":7,"status":"unknown"}]}]}
    fixture.admission={"purpose":"scientific-prospective","trusted_external_audit":True,
                       "source_bound_operation_trace_audit":True,
                       "postexit_observation":deepcopy(observation),"max_raw_bytes":16*1024*1024,
                       "numpy_version":"2.3.5",
                       "software_fixture_only":True,"external_authority":False}
    return fixture.rebind()
