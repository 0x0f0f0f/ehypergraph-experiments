"""Named pivotal-category theorems. Source: `[selinger]` §4.6
(pivotal categories: A^l ≅ A^r). The snake yanks straight in a pivotal category.
"""
from __future__ import annotations

import discopy.pivotal as pv

from ehyp.core import PIVOTAL
from ehyp.theories.pivotal import axioms
from tests._theorem import Theorem
from tests.theories._catalog import SWEEP_FUEL

A = pv.Ty("A")


def _t(name, lhs, rhs, ref):
    return Theorem(exprs=[lhs, rhs], theory=axioms, home=PIVOTAL, holds=True,
                   name=f"pivotal/{name}", ref=ref, fuel=SWEEP_FUEL)


NAMED = [
    _t("snake_yank", (pv.Id(A) @ pv.Cap(A.r, A)) >> (pv.Cup(A, A.r) @ pv.Id(A)),
       pv.Id(A), "[selinger] §4.6"),
]
