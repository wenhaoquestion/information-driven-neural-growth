"""Synthetic and read-only checks of the December prospective capacity cut."""
import copy
import importlib.util
import json
import math
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("live_cut_driver", HERE / "run.py")
live = importlib.util.module_from_spec(spec)
spec.loader.exec_module(live)
sys.path.insert(0, str(HERE.parents[1] / "round_04/prototype"))
from bank_growth import BankGrowth, CalibratedGrowth
from test_bank_growth import fixture
from public_model import fit_history


def synthetic_growth():
    rows = list(fixture())
    grow = BankGrowth(CalibratedGrowth(2, cap=4))
    for b, bits, y in rows[:40]:
        _, v = grow.forecast(b, bits)
        grow.update(b, bits, y, v)
    frozen = copy.deepcopy(grow)
    live.cap_current_routing(frozen)
    assert frozen.tree.cap == 2 and len(frozen.gate_odds) == 1
    parent_before = {i: bank.incumbent.copy() for i, bank in frozen.banks.items()}
    gate_before = dict(frozen.gate_odds)
    search_at_cut = frozen.candidate_side_updates
    for b, bits, y in rows[40:]:
        for model in (grow, frozen):
            _, ticket = model.forecast(b, bits)
            model.update(b, bits, y, ticket)
    assert frozen.tree.cap == len(frozen.tree.events) + 1 == 2
    assert len(grow.tree.events) + 1 > 2
    assert frozen.candidate_side_updates == search_at_cut < grow.candidate_side_updates
    assert frozen.gate_odds != gate_before
    assert all(not np.array_equal(bank.incumbent, parent_before[i]) for i, bank in frozen.banks.items())
    return {"cut_width": 2, "capped_end_width": 2, "uncapped_end_width": 1 + len(grow.tree.events),
            "retained_gate_odds_changed": True, "all_three_existing_banks_updated": True}


def real_issue_and_synthetic_update():
    pp = live.PRIMARY / "issues/2026-12.json"
    primary = live.sealed_record(live.PRIMARY, pp)
    import datetime
    hist = live.load_hours(live.PRIMARY, primary["panel"]["sources"],
                           datetime.datetime.fromisoformat(primary["issued_at_utc"]))
    model = fit_history(hist)
    live.cap_current_routing(model.growth)
    p = live.sealed_record(HERE / "state", HERE / "state/issues/2026-12.json")
    probs = [r["p_live_cut"] for r in p["rows"]]
    assert probs == [r["p_local"] for r in primary["panel"]["rows"]]
    assert probs == [r["local"] for r in model.forecast_month(2026, 12)]
    before = copy.deepcopy(model.base.state)
    width = model.training_info()["current_width"]
    odds = model.growth.gate_odds.copy()
    new_hours = [(h, int(h.hour % 3 == 0) * 40) for h in live.eligible_hours("2026-11")]
    model.update_settled(new_hours)
    assert model.training_info()["current_width"] == width
    assert model.growth.gate_odds != odds and model.base.state != before
    return {"issued_hours": len(probs), "exact_matches_with_primary_local": len(probs),
            "different_from_historical_fixed_bank_above_1e-12":
                sum(abs(q - r["p_fixed"]) > 1e-12 for q, r in zip(probs, primary["panel"]["rows"])),
            "synthetic_november_updates": len(new_hours), "ftrl_changed_after_synthetic_updates": True,
            "gate_odds_changed_after_synthetic_updates": True, "width_after_synthetic_updates": width}


if __name__ == "__main__":
    print(json.dumps({"synthetic_routing": synthetic_growth(),
                      "december_and_in_memory_fixture": real_issue_and_synthetic_update()}, indent=2))
