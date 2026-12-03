"""Unregistered finite grids exercise lexicographic filtering and post-admission rank."""
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import numpy as np

import filtering


class Filters(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.filters,cls.receipt,cls.cost=filtering.build_filters({})
        cls.rows=cls.receipt["routes"]["0"]["classifications"]

    def test_full_grid_and_charges(self):
        kept=self.filters[0]
        self.assertEqual(kept.shape,(651,2))
        self.assertFalse(kept.flags.writeable)
        self.assertEqual([(filtering.PAIRS[v[0]]) for v in self.rows if v[1]],list(map(tuple,kept)))
        self.assertEqual(len(self.rows),990)
        self.assertEqual(self.receipt["work"]["pair_products"],7776*990)
        self.assertEqual(self.receipt["work"]["float_projection_inner_product_terms"],2*7776*45*990)
        self.assertEqual(self.receipt["work"]["exact_unary_anchor_lookups"],4*7776*990)
        self.assertEqual(self.receipt["routes"]["0"]["ambiguous"],0)
        self.assertEqual(self.cost["retained_numeric_id_bytes"],kept.nbytes)
        self.assertGreater(self.cost["traced_commissioning_peak_extra_bytes"],kept.nbytes)
        self.assertGreater(self.cost["construction_ns"],0)

    def test_integer_witnesses_and_conditional_leaf(self):
        by_pair={p:r for p,r in zip(filtering.PAIRS,self.rows)}
        self.assertEqual(by_pair[(0,1)][1:3],[False,False])
        self.assertEqual(by_pair[(0,1)][-1],0)
        self.assertEqual(by_pair[(0,23)][-1],4)
        self.assertTrue(by_pair[(0,23)][1])
        # Left child consists entirely of midnight rows. Neither operand
        # variation nor a numeric tolerance can justify retaining hour x month there.
        allowed,receipt=filtering.construct(filtering.routers_of(SimpleNamespace(nodes=[(0,1),None,None])))
        pid=filtering.PAIRS.index((1,23))
        self.assertFalse(receipt["routes"]["1"]["classifications"][pid][1])
        self.assertTrue(receipt["routes"]["2"]["classifications"][pid][1])
        self.assertEqual(receipt["work"]["grid_router_predicate_decisions"],7776)
        self.assertIn(2,allowed)

    def test_incremental_directions_conditional_on_admission_order(self):
        # The three day indicators sum to one. After two hour×day terms
        # the third is an exact linear combination of earlier terms and the hour.
        grid=filtering.incremental_ranks({},{"0":[(0,34),(0,35),filtering.PAIRS.index((0,36))]})
        row=grid["routes"]["0"]
        self.assertEqual([v["independent"] for v in row["terms"]],[True,True,False])
        self.assertEqual(row["final_rank"]-row["main_rank"],2)
        self.assertEqual(row["terms"][2]["identity"]["numerators"],
                         {"z0":-1,"z0*z34":-1,"z0*z35":-1})

    def test_ambiguity_does_not_supersede_integer_evidence(self):
        # A deliberately oversized numerical tolerance is diagnostic only.
        signs=filtering.prior.grid_by_leaf({})[0]
        with patch.object(filtering,"TOL",1.):
            _,record=filtering.route_filter(signs)
        self.assertGreater(record["ambiguous"],0)
        self.assertEqual(record["retained"],651)
        self.assertTrue(all(bool(row[4])==row[1] for row in record["classifications"]))


if __name__=="__main__":
    unittest.main()
