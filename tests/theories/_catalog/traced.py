"""Named traced-monoidal theorems. Sources:
`[joyal-street-verity-1996]` (traced monoidal categories: yanking + vanishing).
Constructed via ``discopy.symmetric``'s ``.trace``.
"""
from __future__ import annotations

import discopy.symmetric as sym

from ehyp.core import SYMMETRIC
from ehyp.theories.traced import axioms
from tests._theorem import Theorem
from tests.theories._catalog import SWEEP_FUEL

U = sym.Ty("U")
_f = sym.Box("f", U, U)


def _t(name, lhs, rhs, ref):
    return Theorem(exprs=[lhs, rhs], theory=axioms, home=SYMMETRIC, holds=True,
                   name=f"traced/{name}", ref=ref, fuel=SWEEP_FUEL)


NAMED = [
    _t("yanking", sym.Swap(U, U).trace(n=1, left=False), sym.Id(U),
       "[joyal-street-verity-1996] (yanking)"),
    _t("vanishing", (_f @ sym.Id(U)).trace(n=1, left=False), _f,
       "[joyal-street-verity-1996] (vanishing)"),
]
