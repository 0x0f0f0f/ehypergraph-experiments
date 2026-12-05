"""Unit tests for the ``opaquify`` Enrichment-Descent endofunctor.

Covers: the polymorphic ``Canonizer.opaque_generators`` seam; the
``opaquify`` functor + its name retraction ``de_opaquify_name`` (round-trip);
``relevant_subtheory`` restriction; and the granular-proof property — an opaquified
spider fusion proves by EXPLICIT firings (matches > 0) under a SMALLER axiom bag
than the full theory, where at the home rung it fused silently (0 firings).
"""
from __future__ import annotations

import discopy.frobenius as fr

from ehyp.core import FROBENIUS, MONOIDAL
from ehyp.functors.opaquify import (
    de_opaquify_name, enrichment_opaque_generators, is_opaque, opaquify,
    relevant_subtheory,
)
from ehyp.theories.frobenius import axioms
from tests._harness import prove

X = fr.Ty("X")


# ── the polymorphic seam ───────────────────────────────────────────────────
def test_enrichment_opaque_generators_reads_the_rungs():
    # FROBENIUS absorbs the "Spider" generator (its SpiderFusion rung).
    assert enrichment_opaque_generators(FROBENIUS) == frozenset({"Spider"})
    # MONOIDAL has no absorbing canonizer → nothing to opaquify.
    assert enrichment_opaque_generators(MONOIDAL) == frozenset()


# ── the functor + its retraction ───────────────────────────────────────────
def test_opaquify_relabels_only_structural_generators():
    diag = fr.Spider(2, 1, X) >> fr.Spider(1, 2, X)
    out = opaquify(diag, frozenset({"Spider"}))
    assert all(is_opaque(b) for b in out.boxes)
    assert [b.name for b in out.boxes] == ["⟦Spider|2→1⟧", "⟦Spider|1→2⟧"]


def test_name_retraction_recovers_the_generator():
    out = opaquify(fr.Spider(2, 1, X), frozenset({"Spider"}))
    assert de_opaquify_name(out.boxes[0].name) == ("Spider", 2, 1)


def test_non_structural_box_passes_through_by_name():
    f = fr.Box("f", X, X)
    out = opaquify(f >> fr.Spider(1, 2, X), frozenset({"Spider"}))
    names = [b.name for b in out.boxes]
    assert "f" in names and any(n.startswith("⟦Spider") for n in names)


# ── restriction + the granular-proof property ──────────────────────────────
def test_relevant_subtheory_is_smaller():
    sub = relevant_subtheory(axioms, frozenset({"Spider"}))
    assert 0 < len(sub.rules) < len(axioms.rules)


def test_opaquified_fusion_proves_granularly():
    """The headline: at FROBENIUS ``S(2,1);S(1,2) == S(2,2)`` fuses SILENTLY (a
    canonizer ``*``-step, 0 firings). Opaquified + proven at the base rung under the
    restricted bag, it proves by EXPLICIT axiom firings (matches > 0) — the granular
    de-absorption."""
    opaque = enrichment_opaque_generators(FROBENIUS)
    lhs, rhs = fr.Spider(2, 1, X) >> fr.Spider(1, 2, X), fr.Spider(2, 2, X)
    sub = relevant_subtheory(axioms, opaque)
    out = prove(opaquify(lhs, opaque), opaquify(rhs, opaque), sub,
                doctrine=MONOIDAL, fuel=32, proofs=False)
    assert out.verdict is True and out.matches > 0
