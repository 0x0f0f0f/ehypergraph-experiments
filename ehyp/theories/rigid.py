"""
``rigid`` — closed + planar duals with cup/cap and the zigzag (no symmetry).

Status: partial. Only the right dual ``A.r`` appears: one cup, one cap, one zigzag
(``SNAKE_L``). There is no left-dual ``A.l`` cup/cap and no second zigzag. Under the
``RIGID`` enrichment both zigzags, for left and right duals, hold through the
``SnakeYank`` canonizer (cup/cap are cells straightened during saturation, not absorbed
at lowering); in explicit mode only ``SNAKE_L`` holds.

Authored with ``bind(discopy.rigid)`` and real ``rigid.Cup``/``rigid.Cap``; inherits
the closed laws.

Cite: ``[selinger]``; mathlib ``CategoryTheory.Bicategory.Adjoint``.
"""
from __future__ import annotations

import discopy.rigid as rg

from ehyp.rewrite import Theory, bind
from ehyp.theories.closed import axioms as _closed_axioms

R = bind(rg)

# Concrete object — duals (``A.r``) escape the ``VarTy`` subclass.
A = rg.Ty("A")

CUP_A = rg.Cup(A, A.r)
"""ε : A⊗A^r → I"""

CAP_A = rg.Cap(A.r, A)
"""η : I → A^r⊗A"""

SNAKE_L = R.equation(
    (rg.Id(A) @ rg.Cap(A.r, A)) >> (rg.Cup(A, A.r) @ rg.Id(A)),
    rg.Id(A),
    name="rigid_snake_L",
)
"""(id⊗η);(ε⊗id) == id — the planar zigzag (yanking)."""

axioms: Theory = _closed_axioms | R.theory(SNAKE_L, name="rigid")

__all__ = ["axioms", "R", "CUP_A", "CAP_A", "SNAKE_L"]
