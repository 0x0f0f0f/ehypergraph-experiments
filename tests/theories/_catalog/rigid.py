"""Named rigid-category theorems — the two snake/zig-zag equations.
Sources: `[selinger]` §4 (rigid categories). Constructed from Cap/Cup.
"""
from __future__ import annotations

import discopy.rigid as rg

from ehyp.core import RIGID
from ehyp.theories.rigid import axioms
from tests._theorem import Theorem
from tests.theories._catalog import SWEEP_FUEL

A = rg.Ty("A")


def _t(name, lhs, rhs, ref):
    return Theorem(exprs=[lhs, rhs], theory=axioms, home=RIGID, holds=True,
                   name=f"rigid/{name}", ref=ref, fuel=SWEEP_FUEL)


NAMED = [
    _t("snake_yank_L", (rg.Id(A) @ rg.Cap(A.r, A)) >> (rg.Cup(A, A.r) @ rg.Id(A)),
       rg.Id(A), "[selinger] §4 (right zig-zag)"),
    _t("snake_yank_R", (rg.Cap(A, A.l) @ rg.Id(A)) >> (rg.Id(A) @ rg.Cup(A.l, A)),
       rg.Id(A), "[selinger] §4 (left zig-zag)"),
]
