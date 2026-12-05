"""Coarity>1 (multi-output) firing — behaviour tests on the interpreted matcher.

A Frobenius cocommutativity rule
`Spider(1,2);Swap == Spider(1,2)` and a braided naturality rule `(f⊗g);β == β;(g⊗f)`
are multi-head CQs whose 2-wire output frame must merge leg-wise — and an unrelated
term must not merge (soundness). All fire through `Carrier.saturate`'s loop →
`TheoryMatcher.run` (the one matcher).
"""
from __future__ import annotations

import discopy.frobenius as fr

from ehyp.core import Carrier, MONOIDAL
from ehyp.functors import lower, lower_theory
from ehyp.functors.carrier_matcher import saturate_with_theory
from ehyp.rewrite import bind

_A = fr.Ty("A")


def _cocomm():
    sp = fr.Spider(1, 2, _A)
    sw = fr.Swap(_A, _A)
    return sp >> sw, sp                     # Δ;σ == Δ


def test_cocomm_fires_leg_wise():
    """Cocommutativity proves through the interpreted matcher: matching `Δ;σ` and
    deriving `Δ`, BOTH legs of the 2-wire output frame merge (`Δ;σ`-leg-j ≡ `Δ`-leg-j).
    The spider is a MULTI-OUTPUT producer feeding both swap inputs (write-plan `"cN"`):
    the matcher finds it by ONE frame find, derives the RHS frame via `instantiate_cq`,
    and merges the frame leg-wise."""
    R = bind(fr)
    lhs_d, rhs_d = _cocomm()
    c = Carrier(enrichment=MONOIDAL)
    gid = lower_theory(c, R.theory(R.equation(lhs_d, rhs_d, name="cocomm")))
    env: dict = {}
    f_lhs = [int(w) for w in lower(c, lhs_d, wire_env=env)]
    f_rhs = [int(w) for w in lower(c, rhs_d, wire_env=env)]
    assert not c._uf.eq(f_lhs[0], f_rhs[0])
    stats = saturate_with_theory(c, gid)
    assert stats["reached_fp"] is True
    assert c._uf.eq(f_lhs[0], f_rhs[0]) is True
    assert c._uf.eq(f_lhs[1], f_rhs[1]) is True


def test_cocomm_does_not_overfire_unrelated_spiders():
    """SOUNDNESS: cocommutativity fires on `Δ;σ` only — it must NOT merge an UNRELATED
    bare spider's frame (a different input). The CQ match binds to real wires; the
    WRITE reuses them; nothing connects the two terms."""
    R = bind(fr)
    lhs_d, rhs_d = _cocomm()
    c = Carrier(enrichment=MONOIDAL)
    gid = lower_theory(c, R.theory(R.equation(lhs_d, rhs_d, name="cocomm")))
    env1: dict = {}
    f1 = [int(w) for w in lower(c, lhs_d, wire_env=env1)]   # Δ_a ; σ
    env2: dict = {}
    f2 = [int(w) for w in lower(c, rhs_d, wire_env=env2)]   # a DIFFERENT bare Δ_b
    saturate_with_theory(c, gid)
    assert c._uf.eq(f1[0], f2[0]) is False
    assert c._uf.eq(f1[1], f2[1]) is False


def test_braid_nat_compiled_coarity_gt1_fires_both_legs():
    """`braid_nat` `(f⊗g);β == β;(g⊗f)` is single-root-cell coarity>1 (the braid
    produces the whole 2-wire frame) with coarity-1 producers f,g of DIFFERENT arity
    than the braid ⇒ the padded-buffer + `instantiate_cq` WRITE (write-plan `"cN"`).
    Firing must merge BOTH output legs."""
    import discopy.braided as br

    from ehyp.core import BRAIDED
    from ehyp.theories.braided import axioms

    A, B, C = br.Ty("A"), br.Ty("B"), br.Ty("C")
    f, g = br.Box("f", A, B), br.Box("g", C, A)
    lhs_d = (f @ g) >> br.Braid(B, A)
    rhs_d = br.Braid(A, C) >> (g @ f)

    c = Carrier(enrichment=BRAIDED)
    gid = lower_theory(c, axioms)
    env: dict = {}
    fl = [int(w) for w in lower(c, lhs_d, wire_env=env)]
    fr_ = [int(w) for w in lower(c, rhs_d, wire_env=env)]
    assert not c._uf.eq(fl[0], fr_[0])
    saturate_with_theory(c, gid)
    assert c._uf.eq(fl[0], fr_[0]) is True
    assert c._uf.eq(fl[1], fr_[1]) is True
