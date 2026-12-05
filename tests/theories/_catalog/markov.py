"""Named Markov-category theorems — copy is not natural (a Markov category is a
semicartesian symmetric monoidal category
with a commutative comonoid whose copy is not natural). Sources:
`[fritz-2020]`, `[cho-jacobs-2019]`. Constructed from generators.
"""
from __future__ import annotations

import discopy.markov as mk

from ehyp.core import MARKOV
from ehyp.theories.markov import axioms
from tests._theorem import Theorem
from tests.theories._catalog import SWEEP_FUEL

A, B = mk.Ty("A"), mk.Ty("B")
_f = mk.Box("f", A, A)


def _t(name, lhs, rhs, ref, holds=True):
    return Theorem(exprs=[lhs, rhs], theory=axioms, home=MARKOV, holds=holds,
                   name=f"markov/{name}", ref=ref, fuel=SWEEP_FUEL)


NAMED = [
    _t("discard_natural", mk.Box("g", A, B) >> mk.Discard(B), mk.Discard(A),
       "[fritz-2020] (semicartesian: discard IS natural)"),
    _t("copy_coassoc", mk.Copy(A) >> (mk.Copy(A) @ mk.Id(A)),
       mk.Copy(A) >> (mk.Id(A) @ mk.Copy(A)), "[fritz-2020]"),
    _t("copy_cocomm", mk.Copy(A) >> mk.Swap(A, A), mk.Copy(A), "[fritz-2020]"),
    # the DEFINING negative: a generic morphism does NOT commute with copy.
    _t("copy_not_natural", _f >> mk.Copy(A), mk.Copy(A) >> (_f @ _f),
       "[fritz-2020] (copy is not natural in a Markov cat)", holds=False),
]
