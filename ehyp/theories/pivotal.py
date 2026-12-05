"""
``pivotal`` — rigid + a chosen iso ``A^l ≅ A^r`` (the pivot).

Status: partial. discopy.pivotal has no pivot generator, so the pivot and its inverse
are named holes ``pivot``/``pivot_inv`` at one concrete object ``A``. Only one side of
the inverse is an axiom (``pivot;pivot_inv = id_{A^l}``; ``pivot_inv;pivot = id_{A^r}``
is missing), and the pivot is neither natural nor monoidal here. Inherits the rigid
rung's single zigzag; under the ``PIVOTAL`` enrichment the ``SnakeYank`` canonizer
supplies the zigzags.

Authored with ``bind(discopy.pivotal)``; inherits the rigid laws.

Cite: ``[selinger]``; mathlib ``CategoryTheory.Pivotal``.
"""
from __future__ import annotations

import discopy.pivotal as pv

from ehyp.rewrite import Theory, bind
from ehyp.theories.rigid import axioms as _rigid_axioms

R = bind(pv)

# Concrete object — duals (``A.l``/``A.r``) escape the ``VarTy`` subclass.
A = pv.Ty("A")

PIVOT_A = R.HoleBox("pivot", A.l, A.r)
"""Pivot iso A^l → A^r at A."""

PIVOT_INV_A = R.HoleBox("pivot_inv", A.r, A.l)

PIVOT_INVERSE = R.equation(
    PIVOT_A >> PIVOT_INV_A,
    pv.Id(A.l),
    name="pivot_inverse_lr",
)
"""pivot ; pivot⁻¹ == id_{A^l}."""

axioms: Theory = _rigid_axioms | R.theory(PIVOT_INVERSE, name="pivotal")

__all__ = ["axioms", "R", "PIVOT_A", "PIVOT_INV_A", "PIVOT_INVERSE"]
