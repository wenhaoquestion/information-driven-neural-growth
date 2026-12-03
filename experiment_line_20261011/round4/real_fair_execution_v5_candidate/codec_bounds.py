"""Finite per-process codec/member events, checked before helper work.

This is a source-derived operational ceiling, not a time or RSS guarantee.
Nested helper work is charged at each entry; no cache or alias credit is taken.
"""
from bounded_events import EventBudget
LIMITS = {'codec':274877906944, 'array_hash':1073741824, 'member_read':268435456}
_EVENTS = EventBudget(LIMITS)

def take(family):
    _EVENTS.take(family)

def snapshot():
    return _EVENTS.snapshot()
