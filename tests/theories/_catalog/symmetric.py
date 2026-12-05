"""Named symmetric-monoidal theorems.

Sources: `[chyp/smc.chyp]` (Yang–Baxter / hexagon worked identities),
`[selinger]` §3 (symmetric monoidal coherence). Transcribed from the
engine-verified statements in `tests/theories/symmetric.py`.
"""
from __future__ import annotations

import discopy.symmetric as sym

from ehyp.core import SYMMETRIC
from ehyp.theories.symmetric import axioms
from tests._theorem import Theorem
from tests.theories._catalog import SWEEP_FUEL

A, B, Cc = sym.Ty("A"), sym.Ty("B"), sym.Ty("C")


def _t(name: str, lhs, rhs, ref: str) -> Theorem:
    return Theorem(exprs=[lhs, rhs], theory=axioms, home=SYMMETRIC, holds=True,
                   name=f"symmetric/{name}", ref=ref, fuel=SWEEP_FUEL)


_f, _g = sym.Box("f", A, A), sym.Box("g", B, B)

NAMED = [
    _t("swap_involution", sym.Swap(A, B) >> sym.Swap(B, A), sym.Id(A @ B),
       "[selinger] §3 (σ²=id)"),
    _t("swap_naturality", (_f @ _g) >> sym.Swap(A, B),
       sym.Swap(A, B) >> (_g @ _f), "[selinger] §3 (naturality)"),
    _t("yang_baxter",
       (sym.Swap(A, B) @ sym.Id(Cc)) >> (sym.Id(B) @ sym.Swap(A, Cc))
       >> (sym.Swap(B, Cc) @ sym.Id(A)),
       (sym.Id(A) @ sym.Swap(B, Cc)) >> (sym.Swap(A, Cc) @ sym.Id(B))
       >> (sym.Id(Cc) @ sym.Swap(A, B)),
       "[chyp/smc.chyp:84]"),
    _t("hexagon", sym.Diagram.swap(A, B @ Cc),
       (sym.Swap(A, B) @ sym.Id(Cc)) >> (sym.Id(B) @ sym.Swap(A, Cc)),
       "[selinger] §3 (hexagon)"),
]
