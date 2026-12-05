"""Unit tests for the faithful braid group — a real free group carried
by the polymorphic ValuedUF, not the ℤ/2 crossing-parity abelianization."""
from __future__ import annotations

from ehyp.core._valuegroup import Braid, ValuedUF


class TestBraidIsARealGroup:
    def test_inverse_cancels_to_identity(self):
        b = Braid()
        # the old free MONOID left (1,-1); a real group reduces it to the identity.
        assert b.compose((1,), b.inverse((1,))) == ()
        assert b.compose((1, 2), b.inverse((1, 2))) == ()

    def test_sigma_squared_is_not_identity(self):
        # σ² ≠ id (braided, not symmetric) — and it does NOT collapse to ℤ/2 parity 0.
        b = Braid()
        assert b.compose((1,), (1,)) == (1, 1)
        assert b.compose((1,), (1,)) != b.identity

    def test_faithful_word_not_parity(self):
        # writhe parity of (1,1) is 0 (≡ identity in ℤ/2) but the faithful word is (1,1).
        b = Braid()
        assert b.compose((1,), (1,)) != ()      # distinguished from identity — faithful

    def test_decompose_is_the_braid_word(self):
        assert Braid().decompose((1, -2, 1)) == [1, -2, 1]


class TestValuedUFCarriesBraidFaithfully:
    def test_relation_tracks_the_full_word(self):
        b = Braid()
        uf = ValuedUF(b)
        # a -> b related by σ1 ; b -> c related by σ2 ⇒ a -> c is σ1·σ2 (word (1,2)),
        # NOT the ℤ/2 parity 0.
        uf.union(1, 2, (1,))
        uf.union(2, 3, (2,))
        assert uf.rel(1, 3) == (1, 2)

    def test_inverse_relation_cancels(self):
        b = Braid()
        uf = ValuedUF(b)
        uf.union(1, 2, (1,))
        uf.union(2, 3, (-1,))
        assert uf.rel(1, 3) == ()          # σ1 · σ1⁻¹ = id, faithfully
