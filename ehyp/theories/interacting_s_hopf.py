"""
``interacting_s_hopf`` — a fragment of chyp's interacting special symmetric Frobenius
algebras (two colours whose monoid/comonoid pairs form Hopf algebras; the algebraic
backbone of the ZX-calculus).

Status: partial — four equations. Only the unit-transpose laws ``(u_i⊗id);cap_j = v_i``
(i≠j) and an invertible colour-change ``d`` (``d;d⁻¹ = id``, ``d⁻¹;d = id``) are stated.
Missing: both SSFA structures (no multiplication/comultiplication generators, no
cups, no spec/symm laws), both Hopf/bialgebra interactions, and the derived rewrites.
In chyp ``d = id⊗cup1 ; cap2⊗id`` is a definition and ``d;d⁻¹ = id`` is a derived
rewrite; here ``d``/``d_inv`` are opaque named holes and invertibility is an axiom.

Authored with ``bind(discopy.symmetric)`` and named ``HoleBox`` generators on a single
concrete object ``A`` (units/caps use the empty type, so a ``VarTy`` would clash).
Source: chyp (github.com/akissinger/chyp) ``examples/interacting_s_hopf.chyp``.

Cite: ``[chyp/interacting_s_hopf.chyp]``; ``[coecke-duncan-2011]`` (ZX as
interacting Frobenius algebras); ``[bonchi-2017-interacting-hopf]``.
"""
from __future__ import annotations

import discopy.symmetric as sym

from ehyp.rewrite import Theory, bind

R = bind(sym)

A = sym.Ty("A")
EMPTY = sym.Ty()
id_A = sym.Id(A)

# Colour 1 (green) and colour 2 (red): only the unit, counit and cap of each SSFA.
u1 = R.HoleBox("u1", EMPTY, A)
v1 = R.HoleBox("v1", A, EMPTY)
cap1 = R.HoleBox("cap1", A @ A, EMPTY)
u2 = R.HoleBox("u2", EMPTY, A)
v2 = R.HoleBox("v2", A, EMPTY)
cap2 = R.HoleBox("cap2", A @ A, EMPTY)

# The colour-change iso d : A → A (Hadamard-like) and its inverse.
d = R.HoleBox("d", A, A)
d_inv = R.HoleBox("d_inv", A, A)

# Unit-transpose interaction: the unit of one algebra, capped by the other, is
# the counit (u_i ⊗ id ; cap_j == v_i).
U1_TR = R.equation((u1 @ id_A) >> cap2, v1, name="u1_tr")
U2_TR = R.equation((u2 @ id_A) >> cap1, v2, name="u2_tr")

# The colour-change iso is invertible (derived in chyp; assumed here).
D_D_INV = R.equation(d >> d_inv, id_A, name="d_d_inv")
D_INV_D = R.equation(d_inv >> d, id_A, name="d_inv_d")

axioms: Theory = R.theory(
    U1_TR, U2_TR, D_D_INV, D_INV_D, name="interacting_s_hopf",
)

__all__ = [
    "axioms", "R", "u1", "v1", "cap1", "u2", "v2", "cap2", "d", "d_inv",
    "U1_TR", "U2_TR", "D_D_INV", "D_INV_D",
]
