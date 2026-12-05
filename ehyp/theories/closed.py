"""
``closed`` — monoidal + an internal hom ``[A,B]`` with an evaluation map.

Status: partial. The single axiom is one β-law instance ``(curry_h⊗id_A);ev = h``,
where ``curry_h``, ``h`` and ``ev`` are independent named holes (box holes are named
constants, see the package docstring): nothing ties ``curry_h`` to ``h`` as ``Λ(h)``,
there is no η-law (uniqueness of currying), and discopy.closed's own ``Curry``/``Eval``
generators are not used. ``[A,B]`` is a ``VarTy`` object hole, not discopy's ``Exp``.

Authored with ``bind(discopy.closed)``; inherits the monoidal laws.

Cite: ``[selinger]``; mathlib ``CategoryTheory.ClosedMonoidal``.
"""
from __future__ import annotations

import discopy.closed as cl

from ehyp.rewrite import Theory, bind
from ehyp.theories.monoidal import axioms as _monoidal_axioms

R = bind(cl)

A, B, C = R.VarTy("A"), R.VarTy("B"), R.VarTy("C")

EXP_AB = R.VarTy("[A,B]")
"""The internal hom object [A,B]."""

EVAL_AB = R.HoleBox("eval", EXP_AB @ A, B)
"""ev : [A,B]⊗A → B"""

h = R.HoleBox("h", C @ A, B)
curry_h = R.HoleBox("curry_h", C, EXP_AB)

EVAL_TRIANGLE = R.equation(
    (curry_h @ cl.Id(A)) >> EVAL_AB,
    h,
    name="eval_triangle",
)
"""(Λ(h)⊗id_A);ev == h — universal property of curry/eval."""

axioms: Theory = _monoidal_axioms | R.theory(EVAL_TRIANGLE, name="closed")

__all__ = ["axioms", "R", "EXP_AB", "EVAL_AB", "EVAL_TRIANGLE"]
