"""Named cartesian theorems — Fox's theorem: cartesian = symmetric +
natural commutative comonoid. Sources: `[fox-1976]`, `[selinger]`. Constructed
from generators (concrete instances of the comonoid laws + copy naturality).
"""
from __future__ import annotations

import discopy.markov as mk

from ehyp.core import CARTESIAN
from ehyp.theories.cartesian import axioms
from tests._theorem import Theorem
from tests.theories._catalog import SWEEP_FUEL

A, B = mk.Ty("A"), mk.Ty("B")
_f = mk.Box("f", A, A)


def _t(name, lhs, rhs, ref, holds=True):
    return Theorem(exprs=[lhs, rhs], theory=axioms, home=CARTESIAN, holds=holds,
                   name=f"cartesian/{name}", ref=ref, fuel=SWEEP_FUEL)


NAMED = [
    _t("copy_counit_L", mk.Copy(A) >> (mk.Discard(A) @ mk.Id(A)), mk.Id(A), "[fox-1976]"),
    _t("copy_counit_R", mk.Copy(A) >> (mk.Id(A) @ mk.Discard(A)), mk.Id(A), "[fox-1976]"),
    _t("copy_coassoc", mk.Copy(A) >> (mk.Copy(A) @ mk.Id(A)),
       mk.Copy(A) >> (mk.Id(A) @ mk.Copy(A)), "[fox-1976]"),
    _t("copy_cocomm", mk.Copy(A) >> mk.Swap(A, A), mk.Copy(A), "[fox-1976]"),
    # copy naturality holds in cartesian (Fox) — the distinction from Markov.
    _t("copy_natural", _f >> mk.Copy(A), mk.Copy(A) >> (_f @ _f), "[fox-1976]"),
    _t("discard_natural", mk.Box("g", A, B) >> mk.Discard(B), mk.Discard(A), "[fox-1976]"),
]
