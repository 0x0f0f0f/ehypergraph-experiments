"""Named compact-closed theorems.

Sources: `[selinger]` §4 (rigid/compact categories, the yanking/snake equations),
`[bonchi-ii]` (cospan encoding). Transcribed from `tests/theories/compact_closed.py`.
"""
from __future__ import annotations

import discopy.compact as cc

from ehyp.core import COMPACT_CLOSED
from ehyp.theories.compact_closed import axioms
from tests._theorem import Theorem
from tests.theories._catalog import SWEEP_FUEL

A = cc.Ty("A")


def _t(name: str, lhs, rhs, ref: str) -> Theorem:
    return Theorem(exprs=[lhs, rhs], theory=axioms, home=COMPACT_CLOSED, holds=True,
                   name=f"compact_closed/{name}", ref=ref, fuel=SWEEP_FUEL)


NAMED = [
    _t("snake_yank",
       (cc.Id(A) @ cc.Cap(A.r, A)) >> (cc.Cup(A, A.r) @ cc.Id(A)), cc.Id(A),
       "[selinger] §4 (yanking)"),
    _t("snake_yank_mirror",
       (cc.Cap(A, A.r) @ cc.Id(A)) >> (cc.Id(A) @ cc.Cup(A.r, A)), cc.Id(A),
       "[selinger] §4 (yanking, mirror)"),
]
