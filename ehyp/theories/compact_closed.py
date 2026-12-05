"""
``compact_closed`` — symmetric + right duals ``A.r`` with cup/cap and the zigzag.

Status: partial. Only one zigzag is an axiom (``SNAKE_L`` on ``A``); the mirror zigzag
on ``A.r`` is not stated. Under the ``COMPACT_CLOSED`` enrichment both zigzags hold
through the ``SnakeYank`` canonizer (cup/cap lower as cells and a zigzag is
straightened during saturation); in explicit mode only ``SNAKE_L`` holds.

Authored with ``bind(discopy.compact)`` and real ``compact.Cup``/``compact.Cap``.

Cite: ``[selinger]``; mathlib ``CategoryTheory.CompactClosedCategory``;
``[guiraud]`` App. C.
"""
from __future__ import annotations

import discopy.compact as cc

from ehyp.rewrite import Theory, bind
from ehyp.theories.symmetric import axioms as _symmetric_axioms

R = bind(cc)

# Concrete object: duals (``A.r``) escape the metalanguage ``VarTy`` subclass
# (they return the base ``Ty``), so dual-bearing doctrines use real discopy
# objects; the snake proves by absorption regardless of var/concrete.
A = cc.Ty("A")

CUP_A = cc.Cup(A, A.r)
"""ε_A : A⊗A^* → I"""

CAP_A = cc.Cap(A.r, A)
"""η_A : I → A^*⊗A"""

SNAKE_L = R.equation(
    (cc.Id(A) @ cc.Cap(A.r, A)) >> (cc.Cup(A, A.r) @ cc.Id(A)),
    cc.Id(A),
    name="snake_L",
)
"""(id⊗η);(ε⊗id) == id — the yanking / zigzag identity."""

axioms: Theory = _symmetric_axioms | R.theory(SNAKE_L, name="compact_closed")

__all__ = ["axioms", "R", "CUP_A", "CAP_A", "SNAKE_L"]
