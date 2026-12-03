"""Public labels and native constructors for the frozen Round 18 numerical interface."""
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"prototype"))
sys.path.append(str(HERE.parents[1]/"round_17/prototype"))
from protection_head import WarmStartHead, WrapperHead
from amplitude_head import AmplitudeHead

M=1488
ARMS=("protect05","reference","proposal","half","empty8","base","anchor","bank","quarter","cell144","protect01","protect20","no_reinvest","bayes")
NATIVE={"reference":"warm_fitted","proposal":"warm_started_fitted_h8","empty8":"fitted_h8","base":"base","anchor":"warm_anchor","bank":"bank"}
WRAPPERS={"protect05":"protected","half":"half","protect01":"protected_small","protect20":"protected_large","no_reinvest":"no_reinvest","bayes":"bayes"}
GATED=("proposal","empty8")
GUARDED=("protect05","protect01","protect20","no_reinvest")


def head_factory(arm,delay,warm,pairs,triples):
    config=dict(allowed_pairs=pairs,allowed_triples=triples)
    if arm=="proposal":
        return WarmStartHead(27,delay,warm,**config)
    return AmplitudeHead(27,NATIVE[arm],delay,warm,**config)


def wrapper_factory(arm,delay,warm):
    return WrapperHead(WRAPPERS[arm],delay,warm,M)


def wrapper_release(head,block,labels,terminal):
    return head.release(block,labels,terminal=terminal)
