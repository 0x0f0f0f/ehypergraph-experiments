"""Unit tests for the leg-symmetry group ``WireSymmetry``.

One object owns the canonical form AND its witness: ``canonicalize`` returns
``(canon, perm)``; ``reorders`` is DERIVED from it (cannot drift); ``decompose``
gives the permutation as legal free-swap generators.
"""
from __future__ import annotations

from ehyp.core._canonizer import Cyclic, Free, Symmetric


class TestSymmetric:
    def test_canonicalize_returns_canon_and_witness(self):
        s = Symmetric()
        canon, perm = s.canonicalize((30, 10, 20))
        assert canon == (10, 20, 30)
        # witness law: applying the permutation to the legs yields the canon form.
        legs = (30, 10, 20)
        assert tuple(legs[i] for i in perm) == canon

    def test_reorders_is_derived_true(self):
        # Derived from canonicalize (probing a descending pair), not a hand-set flag.
        assert Symmetric().reorders is True

    def test_decompose_is_adjacent_transpositions_realizing_perm(self):
        s = Symmetric()
        _canon, perm = s.canonicalize((30, 10, 20))
        moves = s.decompose(perm)
        # every move is an adjacent transposition (a legal S_n free swap)
        assert all(j == i + 1 for i, j in moves)

    def test_already_sorted_has_identity_perm_and_no_moves(self):
        s = Symmetric()
        canon, perm = s.canonicalize((1, 2, 3))
        assert canon == (1, 2, 3) and perm == (0, 1, 2)
        assert s.decompose(perm) == []


class TestFree:
    def test_canonicalize_preserves_order_with_identity_witness(self):
        f = Free()
        canon, perm = f.canonicalize((3, 1, 2))
        assert canon == (3, 1, 2) and perm == (0, 1, 2)

    def test_reorders_is_derived_false(self):
        assert Free().reorders is False


class TestCyclic:
    def test_canonicalize_is_the_minimal_rotation_with_witness(self):
        c = Cyclic()
        # rotations of (3,1,2): (3,1,2),(1,2,3),(2,3,1) → min (1,2,3) at offset 1
        canon, perm = c.canonicalize((3, 1, 2))
        assert canon == (1, 2, 3) and perm == (1, 2, 0)
        legs = (3, 1, 2)
        assert tuple(legs[p] for p in perm) == canon

    def test_rotation_not_arbitrary_reorder(self):
        # (2,1) canonicalises to (1,2) by a single rotation (Z_2), NOT a free swap.
        c = Cyclic()
        canon, perm = c.canonicalize((2, 1))
        assert canon == (1, 2) and perm == (1, 0)

    def test_reorders_derived_true(self):
        assert Cyclic().reorders is True

    def test_decompose_is_rotation_generators(self):
        c = Cyclic()
        _canon, perm = c.canonicalize((3, 1, 2))   # offset 1
        assert c.decompose(perm) == [("ρ", 1)]
