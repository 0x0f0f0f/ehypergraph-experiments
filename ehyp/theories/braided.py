"""
``braided`` — monoidal + a braid ``β`` (``β²`` NOT the identity) with naturality and
the Yang–Baxter relation.

Status: partial. There is no inverse-braid law: discopy's ``Braid(...).dagger()``
exists syntactically, but ``β;β⁻¹ = id`` is not an axiom, so braids are not invertible
in this presentation and it is not a full braided monoidal theory. The hexagon
equations are syntactic (discopy's ``Braid`` is atomic; composite braids are built from
it). Naturality is stated for the named holes ``f``/``g`` only (see the package
docstring).

Authored with ``bind(discopy.braided)`` and real ``braided.Braid`` generators. Carrier
``Enrichment`` ``BRAIDED`` (group ``G = Braid``, OUT tier): the braid is a genuine cell,
never absorbed, so every braid law here must fire through the matcher.

Cite: ``[selinger]``; mathlib ``CategoryTheory.BraidedCategory``;
``[guiraud]`` App. C (braid presentations).
"""
from __future__ import annotations

import discopy.braided as br

from ehyp.rewrite import Theory, bind
from ehyp.theories.monoidal import axioms as _monoidal_axioms

R = bind(br)

A, B, C = R.VarTy("A"), R.VarTy("B"), R.VarTy("C")

BRAID_AB = br.Braid(A, B)

f = R.HoleBox("f", A, B)
g = R.HoleBox("g", C, A)

BRAID_NAT = R.equation(
    (f @ g) >> br.Braid(B, A),
    br.Braid(A, C) >> (g @ f),
    name="braid_nat",
)
"""(f⊗g);β == β;(g⊗f) — braid is natural."""

YANG_BAXTER = R.equation(
    (br.Braid(A, B) @ br.Id(C)) >> (br.Id(B) @ br.Braid(A, C)) >> (br.Braid(B, C) @ br.Id(A)),
    (br.Id(A) @ br.Braid(B, C)) >> (br.Braid(A, C) @ br.Id(B)) >> (br.Id(C) @ br.Braid(A, B)),
    name="yang_baxter",
)
"""(β⊗id);(id⊗β);(β⊗id) == (id⊗β);(β⊗id);(id⊗β) — the braid relation (third
Reidemeister move / Artin relation). A DEFINING relation of the braid structure
(`[guiraud]` App. C); NOT definitional in the cospan substrate (the two sides are
distinct braid-cell sequences, σ²≠id forbids the frame-permutation absorption that
proves the SYMMETRIC version), so it is the doctrine's OUT-tier FIRING law — a
coarity-3, depth-3, multi-atom rule that exercises the general matcher. Cite:
`[joyal-street]` (braided coherence); `[delpeuch-vicary]` (braid eqsat)."""

axioms: Theory = _monoidal_axioms | R.theory(BRAID_NAT, YANG_BAXTER, name="braided")

__all__ = ["axioms", "R", "BRAID_NAT", "YANG_BAXTER", "BRAID_AB"]
