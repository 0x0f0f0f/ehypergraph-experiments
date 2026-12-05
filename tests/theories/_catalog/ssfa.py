"""Named special-symmetric-Frobenius-algebra theorems. Source:
`[carboni-walters-1987]`, `[coecke-kissinger]` §8. Constructed from spiders.
"""
from __future__ import annotations

import discopy.frobenius as fr

from ehyp.theories.ssfa import axioms
from tests._theorem import Theorem
from tests.theories._catalog import SWEEP_FUEL

A = fr.Ty("A")


def _t(name, lhs, rhs, ref):
    # home derived (ssfa has no dedicated enrichment constant).
    return Theorem(exprs=[lhs, rhs], theory=axioms, home=None, holds=True,
                   name=f"ssfa/{name}", ref=ref, fuel=SWEEP_FUEL)


NAMED = [
    _t("special", fr.Spider(1, 2, A) >> fr.Spider(2, 1, A), fr.Id(A),
       "[carboni-walters-1987] (special)"),
    _t("symm_cup", fr.Spider(0, 2, A) >> fr.Swap(A, A), fr.Spider(0, 2, A),
       "[coecke-kissinger] §8 (cocommutative cup)"),
]
