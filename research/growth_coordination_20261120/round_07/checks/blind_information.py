"""Offline conditional-risk decomposition of square-share's blind B, D and returning-A rows.

Reads the released recurring-case ledger without fitting a predictor, querying a
new feature for an issued probability, or generating any new observations.
"""

from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path

import numpy as np


HERE = Path(__file__).resolve().parent
STUDY = HERE.parent / "prototype"
SPELLS = ("B", "D", "A_return")


def entropy(p):
    return -p*np.log(p) - (1-p)*np.log1p(-p)


def cross_entropy(q, p):
    return -q*np.log(p) - (1-q)*np.log1p(-p)


def loss(y, p):
    return -np.where(y, np.log(p), np.log1p(-p))


def digest(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def analyze():
    results_file = STUDY/"results.json"
    results = json.loads(results_file.read_text())
    published = results["conditions"]["recurring"]
    idx = published["policies"].index("square_share")
    archive = STUDY/"recurring_ledger.npz"
    archive_hash = digest(archive)
    assert archive_hash == results["ledgers"][archive.name]
    warm, n = results["warm_rows"], results["scored_rows"]
    sums = defaultdict(Counter)
    with np.load(archive, allow_pickle=False) as data:
        for row in published["seeds"]:
            key = "seed_"+str(row["seed"])+"_"
            base = data[key+"bases"][warm:]
            features = data[key+"feature_masks"][warm:]
            y = data[key+"labels"][warm:].astype(int)
            ps = data[key+"probabilities"][idx]
            assert len(ps) == len(y) == len(base) == len(features) == n
            arm = row["policies"]["square_share"]
            assert np.isclose(loss(y,ps).sum(), arm["loss_nats"], rtol=0, atol=1e-7)
            for spell in arm["episodes"]:
                if spell["name"] not in SPELLS:
                    continue
                lo, hi = spell["start"], spell["end"]
                m = slice(lo-1,hi)
                size = hi-lo+1
                target, anchor = spell["feature"], row["anchor"]
                assert target != anchor and not spell["true_feature_window_overlaps"]
                # Reconstruct the roster issuing the first forecast. These
                # three spells contain no search windows or subsequent moves.
                roster = set(arm["initial_served"])
                for event in arm["admissions"]:
                    if event["step"] < lo:
                        roster.remove(event["outgoing"])
                        roster.add(event["incoming"])
                    else:
                        assert event["step"] > hi
                stats = sums[spell["name"]]
                stats["eligible_rows"] += size
                if target in roster:
                    assert not spell["missed"] and spell["served_at_onset"]
                    continue
                assert spell["missed"] and not spell["served_at_onset"]
                stats["blind_rows"] += size
                stats["blind_rows_anchor_also_absent"] += size * (anchor not in roster)
                signed_anchor = 2*((features[m] >> anchor) & 1).astype(int)-1
                active = ((features[m] >> target) & 1).astype(bool)
                v = np.log(base[m]) - np.log1p(-base[m]) + .65*signed_anchor
                q_minus = 1/(1+np.exp(-v+1.8))
                q_plus = 1/(1+np.exp(-v-1.8))
                qbar = (q_minus+q_plus)/2
                q_given_bit = np.where(active,q_plus,q_minus)
                h_avg = (entropy(q_minus)+entropy(q_plus))/2
                mi = entropy(qbar)-h_avg
                kl = cross_entropy(qbar,ps[m])-entropy(qbar)
                assert np.all(mi > 0) and np.all(kl >= -1e-13)
                assert np.allclose(mi+kl,cross_entropy(qbar,ps[m])-h_avg,rtol=0,atol=1e-14)
                realized = loss(y[m], ps[m])-loss(y[m],q_given_bit)
                stats["conditional_information_nats"] += float(mi.sum())
                stats["residual_conditional_kl_nats"] += float(kl.sum())
                stats["observed_issued_minus_oracle_nats"] += float(realized.sum())
                if anchor not in roster:
                    # Marginalize the second unqueried fair bit too. The
                    # offline reference knows the active law in this spell.
                    logit = np.log(base[m]) - np.log1p(-base[m])
                    full = 1/(1+np.exp(-(logit[:,None,None]
                                          +np.array([-.65,.65])[None,:,None]
                                          +np.array([-1.8,1.8])[None,None,:])))
                    by_anchor = full.mean(axis=2)
                    blind = by_anchor.mean(axis=1)
                    h_given_both = entropy(full).mean(axis=(1,2))
                    h_given_anchor = entropy(by_anchor).mean(axis=1)
                    i_active = h_given_anchor-h_given_both
                    i_anchor = entropy(blind)-h_given_anchor
                    kl_blind = cross_entropy(blind,ps[m])-entropy(blind)
                    assert np.allclose(i_active+i_anchor+kl_blind,
                                       cross_entropy(blind,ps[m])-h_given_both,rtol=0,atol=1e-14)
                    stats["both_omitted_active_info_given_anchor_nats"] += float(i_active.sum())
                    stats["both_omitted_anchor_info_given_base_nats"] += float(i_anchor.sum())
                    stats["both_omitted_issued_kl_given_base_nats"] += float(kl_blind.sum())
    sums["pooled"] = sum(sums.values(),Counter())
    all_scored = n * len(published["seeds"])
    for metrics in sums.values():
        info = metrics["conditional_information_nats"]
        total = info+metrics["residual_conditional_kl_nats"]
        metrics["expected_issued_minus_oracle_nats"] = total
        metrics["information_fraction_of_expected_excess"] = info/total
        metrics["blind_fraction_within_eligible_spells"] = metrics["blind_rows"]/metrics["eligible_rows"]
        metrics["blind_fraction_of_all_scored_rows"] = metrics["blind_rows"]/all_scored
        metrics["both_omitted_expected_issued_minus_oracle_nats"] = (
            metrics["both_omitted_active_info_given_anchor_nats"]+
            metrics["both_omitted_anchor_info_given_base_nats"]+
            metrics["both_omitted_issued_kl_given_base_nats"])
    return {
        "registered_arm":"square_share", "condition":"recurring",
        "seeds":len(published["seeds"]), "all_scored_rows":all_scored,
        "ledger_sha256":archive_hash, "results_sha256":digest(results_file),
        "conditioning":"Given pre-row history, the issued probability, the exogenous base and all current bits except the active omitted feature. "
                       "The anchor is included in this diagnostic reference even where it was also absent from the roster. "
                       "The residual KL can therefore include input restrictions as well as fitting or calibration error.",
        "by_spell_and_pooled":{k:dict(v) for k,v in sums.items()},
    }


if __name__ == "__main__":
    result = analyze()
    text = json.dumps(result,indent=2,allow_nan=False)
    (HERE/"blind_information.json").write_text(text+"\n")
    print(text)
