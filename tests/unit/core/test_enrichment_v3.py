"""Unit tests for the Enrichment ``add`` coordinate and the quadrant table.

The 5-coord enrichment ``E = (G, h, Q_UF, Q_ext, add)`` (SEMANTICS §2.0)
widens Enrichment with the operational ``add`` coordinate. ``quadrant_of``
reads ``(G, add)`` only (the quadrant table, SEMANTICS §2.2); ``assert_quadrant``
is the audit gate.
"""
from __future__ import annotations

import pytest

from ehyp.core.enrichment import (
    CARTESIAN, COMPACT_CLOSED, Enrichment, FROBENIUS, MARKOV, TRIVIAL, Z2,
    MONOIDAL, Quadrant, SYMMETRIC, ZX, assert_quadrant,
    quadrant_of,
)


def test_doctrine_has_add_field():
    assert Enrichment(TRIVIAL).add is True


def test_doctrine_add_default_is_true():
    for d in (MONOIDAL, SYMMETRIC, CARTESIAN, MARKOV, COMPACT_CLOSED, FROBENIUS, ZX):
        assert d.add is True, f"{d!r} should be additive (Q1/Q2)"


def test_quadrant_of_monoidal_is_q1():
    assert quadrant_of(MONOIDAL) is Quadrant.Q1


def test_quadrant_of_symmetric_is_q2():
    assert quadrant_of(SYMMETRIC) is Quadrant.Q2


def test_quadrant_of_destructive_trivial_is_q3():
    assert quadrant_of(Enrichment(TRIVIAL, add=False)) is Quadrant.Q3


def test_quadrant_of_destructive_z2_is_q4():
    assert quadrant_of(Enrichment(Z2, add=False)) is Quadrant.Q4


def test_destructive_lens_is_the_add_coordinate():
    # The destructive lens is just ``not enrichment.add``; there is no separate
    # codegen flag for it.
    assert MONOIDAL.add is True
    assert Enrichment(TRIVIAL, add=False).add is False


def test_assert_quadrant_passes_on_match():
    # Returns None on success.
    assert assert_quadrant(MONOIDAL, Quadrant.Q1) is None


def test_assert_quadrant_raises_on_mismatch():
    with pytest.raises(AssertionError, match="quadrant mismatch"):
        assert_quadrant(MONOIDAL, Quadrant.Q2)
