"""Named Frobenius theorems — special commutative Frobenius algebra.

Sources: `[carboni-walters-1987]` (special commutative Frobenius = the spider
laws), `[coecke-kissinger]` §8 (the spider theorem), `[chyp/frobenius.chyp]`
(frobL/frobR worked identities), discopy's own `test/syntax/frobenius.py`.
Transcribed from the engine-verified statements in `tests/theories/frobenius.py`.
"""
from __future__ import annotations

import discopy.frobenius as fr

from ehyp.core import FROBENIUS
from ehyp.theories.frobenius import axioms
from tests._theorem import Theorem
from tests.theories._catalog import SWEEP_FUEL

X = fr.Ty("X")
_m, _d = fr.Spider(2, 1, X), fr.Spider(1, 2, X)   # μ (multiply), δ (comultiply)
_I = fr.Id(X)


def _t(name: str, lhs, rhs, ref: str) -> Theorem:
    return Theorem(exprs=[lhs, rhs], theory=axioms, home=FROBENIUS, holds=True,
                   name=f"frobenius/{name}", ref=ref, fuel=SWEEP_FUEL)


_CW = "[carboni-walters-1987]; [coecke-kissinger] §8"

NAMED = [
    _t("spider_fusion", _m >> _d, fr.Spider(2, 2, X), _CW),
    _t("spider_assoc", (_m @ _I) >> _m, (_I @ _m) >> _m, _CW),
    _t("special_law", _d >> _m, _I, _CW),
    _t("frobL", (_I @ _d) >> (_m @ _I), _m >> _d, "[chyp/frobenius.chyp:34]"),
    _t("frobR", (_d @ _I) >> (_I @ _m), _m >> _d, "[chyp/frobenius.chyp:34]"),
    _t("cup_coassoc", fr.Spider(0, 2, X) >> (_d @ _I),
       fr.Spider(0, 2, X) >> (_I @ _d), _CW),
    _t("unit_L", (fr.Spider(0, 1, X) @ _I) >> _m, _I, _CW),
    _t("unit_R", (_I @ fr.Spider(0, 1, X)) >> _m, _I, _CW),
    _t("counit_L", _d >> (fr.Spider(1, 0, X) @ _I), _I, _CW),
    _t("counit_R", _d >> (_I @ fr.Spider(1, 0, X)), _I, _CW),
    _t("comult_coassoc", _d >> (_d @ _I), _d >> (_I @ _d), _CW),
    _t("spider_decomp", fr.Spider(2, 2, X), _m >> _d,
       "[coecke-kissinger] §8 (spider theorem)"),
    _t("mult_comm", fr.Swap(X, X) >> _m, _m, _CW),
    _t("comult_cocomm", _d >> fr.Swap(X, X), _d, _CW),
]
