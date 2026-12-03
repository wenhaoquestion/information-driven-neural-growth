"""Check route geometry without consuming any deployment labels or predictions."""
import hashlib
from itertools import combinations, product
import json
from pathlib import Path
import sys
import unittest

import numpy as np

from pair_dictionary import build_dictionary, independent_cube, incremental_rank


HERE = Path(__file__).resolve().parent
R8 = HERE.parents[1] / "round_08/evaluation"
RECEIPT = {}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_certificates(x, rows):
    """Integer arithmetic directly in the supplied grid's original columns."""
    x = np.asarray(x, dtype=np.int64)
    design = np.column_stack((np.ones(len(x), dtype=np.int64), x))
    for row in rows:
        i, j = row["pair"]
        use = row["identity"]
        # Arbitrary-precision arithmetic is also correct for large certificates.
        actual = np.zeros(len(x), dtype=object)
        for col, multiplier in use["numerators"]:
            actual += design[:, col].astype(object) * multiplier
        np.testing.assert_array_equal(actual, (x[:, i]*x[:, j]).astype(object)*use["denominator"])


class GridChecks(unittest.TestCase):
    def test_independent_cube(self):
        x = np.array(list(product([0,1],repeat=12)), dtype=np.int8)
        expected, analytic = independent_cube(12, [0])
        allowed, checked = build_dictionary(12, {0:x})
        self.assertEqual(expected, allowed)
        r = checked["routes"]["0"]
        self.assertEqual(r["main_rank"], 13)
        self.assertEqual(len(allowed[0]), 66)
        self.assertEqual(r["ambiguous_count"], 0)
        self.assertAlmostEqual(r["minimum_novel_residual"], 1.)
        self.assertEqual(analytic["routes"]["0"]["construction_pair_products"], 0)
        RECEIPT["full_cube"] = {"rows":len(x),"width":12,"main_rank":r["main_rank"],
                                "enumerated_novel_pairs":len(allowed[0]),
                                "min_normalized_residual":r["minimum_novel_residual"],
                                "analytic_equals_enumerated":True}

    def test_static_vs_incremental_rank(self):
        signs = np.array([[a,b,b,1] for a,b in product([-1,1], repeat=2)])
        allowed,r = build_dictionary(4, {3:signs})
        self.assertEqual(allowed[3], ((0,1),(0,2)))
        self.assertEqual(r["routes"]["3"]["redundant_count"],4)
        verify_certificates(signs,r["routes"]["3"]["redundant"])
        ranks = incremental_rank(signs, allowed[3])
        self.assertEqual([z["rank_increase"] for z in ranks["terms"]], [1,0])
        # A duplicate of the first pair is an exact multiple of a preceding
        # admitted term; column numbers follow requested admission order.
        y = np.c_[np.ones(len(signs)),signs,signs[:,0]*signs[:,1]]
        cert = ranks["terms"][1]["identity"]
        expected = sum(n*y[:,k] for k,n in cert["numerators"])
        np.testing.assert_array_equal(expected,cert["denominator"]*signs[:,0]*signs[:,2])
        RECEIPT["dependent_admissions"] = ranks

    def test_small_empty_and_invariance(self):
        signed = np.array([[a,b,a*b] for a,b in product([-1,1],repeat=2)])
        first, report = build_dictionary(3, {7:signed})
        self.assertEqual(first, {7:()})
        verify_certificates(signed,report["routes"]["7"]["redundant"])
        repeated = np.tile((signed+1)//2,(3,1))[::-1]
        self.assertEqual(build_dictionary(3,{7:repeated})[0],first)
        const = np.ones((1,5))
        self.assertFalse(build_dictionary(5,{0:const})[0][0])
        for grid in (np.empty((0,3)),np.array([[0,-1,1]]),np.full((2,3),np.nan)):
            with self.assertRaises(ValueError):
                build_dictionary(3,{7:grid})
        RECEIPT["empty_dictionary"] = {"routes":1,"initial_pairs":3,"allowed_pairs":0,
                                      "every_exclusion_has_checked_integer_identity":True}

    def test_calendar_and_lag_grid(self):
        # Unsplit warm route. These independent categorical axes generate the
        # complete feasible grid used in the previous public experiments.
        sys.path.insert(0,str(R8))
        from rank_verification import grid_by_leaf
        grid = grid_by_leaf({})
        signs = grid[0]
        allowed, receipt = build_dictionary(45, grid,profile=True)
        r = receipt["routes"]["0"]
        # Same-axis products of ordinal threshold bits, one-hot day bits,
        # or lag thresholds/missingness have affine representations. On a full
        # Cartesian product, cross-axis pairs are nonadditive (mixed finite
        # difference) since every candidate bit varies on its axis.
        axes = [0]*23+[1]*11+[2]*3+[3]*8
        groups = {}
        for i, j in combinations(range(45),2):
            groups[i,j] = axes[i] != axes[j]
        self.assertEqual(allowed[0],tuple(p for p,outside in groups.items() if outside))
        self.assertEqual(r["ambiguous_count"],0)
        verify_certificates(signs,r["redundant"])
        RECEIPT["public_root_grid"] = {k:v for k,v in r.items()
                                      if k not in ("redundant","basis_columns","certificate_rows")}
        RECEIPT["public_root_grid"].update(checked_all_990_by_separate_axis_rule=True,
                                          verified_identity_count=len(r["redundant"]),
                                          packed_candidate_id_bytes=receipt["packed_candidate_id_bytes"],
                                          returned_candidate_graph_bytes=receipt["returned_candidate_graph_bytes"],
                                          profile=receipt["profile"])


if __name__ == "__main__":
    record = "--receipt" in sys.argv
    if record:
        sys.argv.remove("--receipt")
    suite = unittest.main(exit=False).result
    if record and suite.wasSuccessful():
        files = [Path(__file__), HERE/"pair_dictionary.py", R8/"rank_verification.py"]
        RECEIPT.update(status="PASS", tests=suite.testsRun,
                       sha256={f.relative_to(HERE.parents[3]).as_posix():digest(f) for f in files})
        (HERE/"dictionary_verification.json").write_text(json.dumps(RECEIPT,indent=2,allow_nan=False)+"\n")
    sys.exit(int(not suite.wasSuccessful()))
