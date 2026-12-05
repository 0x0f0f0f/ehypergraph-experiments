"""
``cartesian`` — symmetric + a comonoid (copy ``Δ``, discard ``ε``) on every object,
both natural (Fox's theorem: a symmetric monoidal category whose objects carry natural,
cocommutative comonoids compatible with ⊗ is cartesian).

Status: partial as an axiom set. There is no cocommutativity axiom ``Δ;σ = Δ`` (the
``markov`` rung states one), and naturality is stated for the named hole ``f`` only.
Under the ``CARTESIAN`` enrichment these hold by construction: copy lowers to a frame
fork, discard to a frame drop, and swaps are absorbed, so cocommutativity and
copy/discard naturality for every box need no rule firing.

Authored with ``bind(discopy.markov)`` and real ``markov.Copy``/``markov.Discard``
(discopy has no cartesian module). Same generators as ``markov``; the difference is
the enrichment (``CARTESIAN``: copy and discard absorbed; ``MARKOV``: discard only) and
the ``copy_nat`` axiom. ``functors.enrichment_for`` resolves ``discopy.markov`` diagrams
to ``MARKOV``, so callers must select ``CARTESIAN`` explicitly.

Cite: ``[fox-1976]``; ``[selinger]``; mathlib ``CategoryTheory.CartesianCategory``.
"""
from __future__ import annotations

import discopy.markov as mk

from ehyp.rewrite import Theory, bind
from ehyp.theories.symmetric import axioms as _symmetric_axioms

R = bind(mk)

A, B = R.VarTy("A"), R.VarTy("B")

COPY_A = mk.Copy(A)
"""Δ_A : A → A⊗A"""

DISCARD_A = mk.Discard(A)
"""ε_A : A → I"""

f = R.HoleBox("f", A, B)

COPY_NAT = R.equation(
    f >> mk.Copy(B),
    mk.Copy(A) >> (f @ f),
    name="copy_nat",
)
"""f;Δ_B == Δ_A;(f⊗f) — copy is natural."""

DISCARD_NAT = R.equation(
    f >> mk.Discard(B),
    mk.Discard(A),
    name="discard_nat",
)
"""f;ε_B == ε_A — discard is natural."""

COMONOID_COASSOC = R.equation(
    mk.Copy(A) >> (mk.Copy(A) @ mk.Id(A)),
    mk.Copy(A) >> (mk.Id(A) @ mk.Copy(A)),
    name="comonoid_coassoc",
)
"""(Δ⊗id);Δ == (id⊗Δ);Δ — copy is coassociative."""

COMONOID_COUNIT_L = R.equation(
    mk.Copy(A) >> (mk.Discard(A) @ mk.Id(A)),
    mk.Id(A),
    name="comonoid_counit_L",
)
"""Δ;(ε⊗id) == id — left counit."""

COMONOID_COUNIT_R = R.equation(
    mk.Copy(A) >> (mk.Id(A) @ mk.Discard(A)),
    mk.Id(A),
    name="comonoid_counit_R",
)
"""Δ;(id⊗ε) == id — right counit."""

axioms: Theory = _symmetric_axioms | R.theory(
    COPY_NAT, DISCARD_NAT,
    COMONOID_COASSOC, COMONOID_COUNIT_L, COMONOID_COUNIT_R,
    name="cartesian",
)

__all__ = [
    "axioms", "R",
    "COPY_A", "DISCARD_A",
    "COPY_NAT", "DISCARD_NAT",
    "COMONOID_COASSOC", "COMONOID_COUNIT_L", "COMONOID_COUNIT_R",
]
