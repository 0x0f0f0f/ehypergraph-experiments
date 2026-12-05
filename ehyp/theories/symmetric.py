"""
``symmetric`` — symmetric monoidal: monoidal + swap with ``σ²=id`` + swap naturality.

Status: complete (discopy's ``Swap`` is atomic and composite swaps are built from it,
so the hexagon equations are syntactic).

Authored with ``bind(discopy.symmetric)``: real ``sym.Swap`` generators and ``HoleBox``
box holes; inherits the monoidal laws. The carrier ``Enrichment`` (``SYMMETRIC``:
swaps absorbed as frame permutations, trace absorbed as feedback) is resolved at the
functor boundary by ``functors.enrichment_for``; under it both laws hold by construction.

Cite: ``[selinger]``; mathlib ``CategoryTheory.SymmetricCategory``;
``[guiraud]`` App. C.
"""
from __future__ import annotations

import discopy.symmetric as sym

from ehyp.rewrite import Theory, bind
from ehyp.theories.monoidal import axioms as _monoidal_axioms

R = bind(sym)

A, B, X, Y = R.VarTy("A"), R.VarTy("B"), R.VarTy("X"), R.VarTy("Y")

SWAP_INVOL = R.equation(
    sym.Swap(A, B) >> sym.Swap(B, A),
    sym.Id(A @ B),
    name="swap_invol",
)
"""σ²=id — swap is its own inverse."""

f = R.HoleBox("f", A, B)
g = R.HoleBox("g", X, Y)

SWAP_NAT = R.equation(
    (f @ g) >> sym.Swap(B, Y),
    sym.Swap(A, X) >> (g @ f),
    name="swap_nat",
)
"""(f⊗g);σ == σ;(g⊗f) — symmetry is natural."""

axioms: Theory = _monoidal_axioms | R.theory(SWAP_INVOL, SWAP_NAT, name="symmetric")

__all__ = ["axioms", "R", "SWAP_INVOL", "SWAP_NAT"]
