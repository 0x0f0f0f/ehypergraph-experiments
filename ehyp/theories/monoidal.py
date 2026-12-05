"""
``monoidal`` — the free strict monoidal category (``docs/SEMANTICS.md §4``).

Status: complete (strict monoidal: associativity and units of ``;``, associativity of
``⊗``, interchange; the tensor unit is discopy's empty type, so ``f⊗id_I = f`` is
syntactic).

Root of the doctrine lattice (``ARCHITECTURE.md §4.4``). These laws are silent in the
hypergraph carrier — lowering forgets bracketing, identity wires and the interleaving of
parallel boxes — so an absorbing carrier never fires them; they are listed so the
explicit/absorbed ablation can run both modes.

Authored with ``bind(discopy.monoidal)``: category-bound ``VarTy`` (object holes) and
``HoleBox`` (box holes) composed as real ``discopy.monoidal`` arrows. The carrier
``Enrichment`` (``MONOIDAL``) is resolved at the functor boundary by
``functors.enrichment_for``; theories do not import ``core``.

Cite: ``[selinger]``; mathlib ``CategoryTheory.MonoidalCategory``.
"""
from __future__ import annotations

import discopy.monoidal as mon

from ehyp.rewrite import Theory, bind

R = bind(mon)

A, B, C, D = R.VarTy("A"), R.VarTy("B"), R.VarTy("C"), R.VarTy("D")
f = R.HoleBox("f", A, B)
g = R.HoleBox("g", B, C)
h = R.HoleBox("h", C, D)


ASSOC_COMPOSE = R.equation((f >> g) >> h, f >> (g >> h), name="assoc_compose")
"""(f;g);h == f;(g;h)"""

UNIT_LEFT = R.equation(mon.Id(A) >> f, f, name="unit_left")
"""id_A ; f == f"""

UNIT_RIGHT = R.equation(f >> mon.Id(B), f, name="unit_right")
"""f ; id_B == f"""

# A second pair of types + fresh morphism holes for the ⊗ laws.
p = R.HoleBox("p", A, B)
q = R.HoleBox("q", C, D)
r = R.HoleBox("r", B, A)
s = R.HoleBox("s", D, C)

ASSOC_TENSOR = R.equation((p @ q) @ r, p @ (q @ r), name="assoc_tensor")
"""(p⊗q)⊗r == p⊗(q⊗r) — up to discopy's bracketing convention."""

INTERCHANGE = R.equation((p @ q) >> (r @ s), (p >> r) @ (q >> s), name="interchange")
"""(p⊗q);(r⊗s) == (p;r)⊗(q;s) — the bifunctoriality of ⊗."""

axioms: Theory = R.theory(
    ASSOC_COMPOSE, UNIT_LEFT, UNIT_RIGHT,
    ASSOC_TENSOR, INTERCHANGE,
    name="monoidal",
)

__all__ = [
    "axioms", "R",
    "ASSOC_COMPOSE", "UNIT_LEFT", "UNIT_RIGHT",
    "ASSOC_TENSOR", "INTERCHANGE",
]
