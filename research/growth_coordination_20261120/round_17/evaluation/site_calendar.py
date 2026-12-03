"""Reuse the pinned 144-cell Seattle calendar with the Thomas Street direction labels."""
from dataclasses import replace
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parents[2]/"round_15/evaluation"))
from calendar_base import CalendarBase, PREDICATES, calendar_panel as prior_panel, month_index

DIRECTIONS=("northbound","southbound")


def calendar_panel(index):
    original=prior_panel(index)
    return replace(original,directions=DIRECTIONS*(len(original.stamps)//2))
