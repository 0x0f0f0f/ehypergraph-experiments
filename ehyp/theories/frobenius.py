"""
``frobenius`` — compact closed + Frobenius spiders on every object. The RED-tier
doctrine.

Status: partial as an axiom set; the special commutative Frobenius structure is
supplied by the ``FROBENIUS`` enrichment, not by these axioms. The explicit axioms
are: monoid associativity, comonoid coassociativity, ONE side of the Frobenius law
(``μ;Δ = (id⊗Δ);(μ⊗id)``), and ``SPECIAL``, which is spider fusion ``μ;Δ = S(2,2)``
— not specialness ``Δ;μ = id``. There is no commutativity/cocommutativity axiom, no
unit/counit law (``ETA``/``EPSILON`` are exported but appear in no axiom), and no
specialness axiom (the ``ssfa`` rung adds ``Δ;μ = id``).

Under ``FROBENIUS`` (swaps absorbed + the ``SpiderFusion`` canonizer) the full
structure holds with zero firings: connected spiders fuse to one spider whose legs are
a multiset (so (co)associativity, (co)commutativity, (co)unit laws and both Frobenius
sides follow), and a phaseless ``S(1,1)`` is the identity (specialness ``Δ;μ = id``).
In explicit mode, or under ``MONOIDAL``, only the four listed spider laws fire.

Authored with ``bind(discopy.frobenius)`` and real ``frobenius.Spider`` generators —
``μ = S(2,1)``, ``η = S(0,1)``, ``Δ = S(1,2)``, ``ε = S(1,0)``; inherits the
compact-closed laws.

Cite: ``[selinger]``; ``[carboni-walters-1987]``; mathlib
``CategoryTheory.Frobenius``; ``[guiraud]`` App. C (spider presentation).
"""
from __future__ import annotations

import discopy.frobenius as fr

from ehyp.rewrite import Theory, bind
from ehyp.theories.compact_closed import axioms as _compact_axioms

R = bind(fr)

A = R.VarTy("A")

MU = fr.Spider(2, 1, A)
"""μ : A⊗A → A — multiplication."""
ETA = fr.Spider(0, 1, A)
"""η : I → A — unit."""
DELTA = fr.Spider(1, 2, A)
"""Δ : A → A⊗A — comultiplication."""
EPSILON = fr.Spider(1, 0, A)
"""ε : A → I — counit."""

MONOID_ASSOC = R.equation(
    (fr.Spider(2, 1, A) @ fr.Id(A)) >> fr.Spider(2, 1, A),
    (fr.Id(A) @ fr.Spider(2, 1, A)) >> fr.Spider(2, 1, A),
    name="monoid_assoc",
)
"""(μ⊗id);μ == (id⊗μ);μ — multiplication is associative."""

COMONOID_COASSOC = R.equation(
    fr.Spider(1, 2, A) >> (fr.Spider(1, 2, A) @ fr.Id(A)),
    fr.Spider(1, 2, A) >> (fr.Id(A) @ fr.Spider(1, 2, A)),
    name="comonoid_coassoc",
)
"""Δ;(Δ⊗id) == Δ;(id⊗Δ) — comultiplication is coassociative."""

FROBENIUS_LAW = R.equation(
    fr.Spider(2, 1, A) >> fr.Spider(1, 2, A),
    (fr.Id(A) @ fr.Spider(1, 2, A)) >> (fr.Spider(2, 1, A) @ fr.Id(A)),
    name="frobenius_law",
)
"""μ;Δ == (id⊗Δ);(μ⊗id) — the defining Frobenius relation."""

SPECIAL = R.equation(
    fr.Spider(2, 1, A) >> fr.Spider(1, 2, A),
    fr.Spider(2, 2, A),
    name="special",
)
"""μ;Δ == S(2,2) — spider fusion of a merge followed by a split (NOT specialness)."""

axioms: Theory = _compact_axioms | R.theory(
    MONOID_ASSOC, COMONOID_COASSOC, FROBENIUS_LAW, SPECIAL,
    name="frobenius",
)

__all__ = [
    "axioms", "R",
    "MU", "ETA", "DELTA", "EPSILON",
    "MONOID_ASSOC", "COMONOID_COASSOC", "FROBENIUS_LAW", "SPECIAL",
]
