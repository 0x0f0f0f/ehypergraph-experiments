"""Named ribbon-category theorems — pivotal + balanced. Source:
`[selinger]` §4.7 (ribbon/tortile categories). The snake still yanks straight.
"""
from __future__ import annotations

import discopy.ribbon as rb

from ehyp.core import RIBBON
from ehyp.theories.ribbon import axioms
from tests._theorem import Theorem
from tests.theories._catalog import SWEEP_FUEL

A = rb.Ty("A")


def _t(name, lhs, rhs, ref):
    return Theorem(exprs=[lhs, rhs], theory=axioms, home=RIBBON, holds=True,
                   name=f"ribbon/{name}", ref=ref, fuel=SWEEP_FUEL)


NAMED = [
    _t("snake_yank", (rb.Id(A) @ rb.Cap(A.r, A)) >> (rb.Cup(A, A.r) @ rb.Id(A)),
       rb.Id(A), "[selinger] §4.7"),
]
