"""
``balanced`` — braided + a twist ``θ_A : A → A`` on each atomic object.

Status: partial. The only twist axiom is naturality (for the named hole ``f``). The
balance law ``θ_{A⊗B} = β;(θ_B⊗θ_A);β`` and ``θ_I = id`` are not axioms: they hold
only because discopy's ``Diagram.twist`` builds composite twists by that formula (its
``Twist`` generator is atomic). Twist invertibility is not stated, and the braided
rung it inherits has no inverse-braid law.

Authored with ``bind(discopy.balanced)`` and real ``balanced.Twist``; inherits the
braided laws (not traced).

Cite: ``[selinger]``; mathlib ``CategoryTheory.BalancedCategory``.
"""
from __future__ import annotations

import discopy.balanced as bal

from ehyp.rewrite import Theory, bind
from ehyp.theories.braided import axioms as _braided_axioms

R = bind(bal)

A, B = R.VarTy("A"), R.VarTy("B")

TWIST_A = bal.Twist(A)
"""θ_A : A → A"""

f = R.HoleBox("f", A, B)
TWIST_NAT = R.equation(
    f >> bal.Twist(B),
    bal.Twist(A) >> f,
    name="twist_nat",
)
"""f;θ_B == θ_A;f — twist is natural."""

axioms: Theory = _braided_axioms | R.theory(TWIST_NAT, name="balanced")

__all__ = ["axioms", "R", "TWIST_A", "TWIST_NAT"]
