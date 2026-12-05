"""Unit tests — the pluggable UF value groups (`core/_valuegroup.py`). Each is a
group (identity + associative compose + inverse); the free
product realises the ZX ``(1,1)`` fusion semantics (same-colour merges, cross-colour
does not) that a plain additive value CANNOT."""
from __future__ import annotations

from fractions import Fraction as F

import pytest

from ehyp.core._valuegroup import (
    AdditiveInt,
    FreeProductPhase,
    PhaseCodec,
    Trivial,
    ValuedUF,
)


def _check_group_laws(g, elements):
    """identity is a two-sided unit; compose is associative; inverse cancels."""
    e = g.identity
    for a in elements:
        assert g.compose(a, e) == a
        assert g.compose(e, a) == a
        assert g.compose(a, g.inverse(a)) == e
        assert g.compose(g.inverse(a), a) == e
    for a in elements:
        for b in elements:
            for c in elements:
                assert g.compose(g.compose(a, b), c) == g.compose(a, g.compose(b, c))


def test_trivial_is_the_one_element_group():
    g = Trivial()
    assert g.identity == 0 and g.is_additive_int
    _check_group_laws(g, [0])
    assert g.compose(0, 0) == 0


def test_additive_int_matches_current_uf_value():
    g = AdditiveInt()
    assert g.is_additive_int
    _check_group_laws(g, [-3, 0, 1, 5])
    assert g.compose(7, 9) == 16 and g.inverse(4) == -4


def test_phase_codec_encodes_rationals_additively():
    g = PhaseCodec(denominator=8)      # dyadic eighths
    assert g.is_additive_int
    # Z(1/4);Z(1/8) = Z(3/8): encode adds, decode reads back mod 2.
    a, b = g.encode(F(1, 4)), g.encode(F(1, 8))
    assert g.decode(g.compose(a, b)) == F(3, 8)
    # mod 2 wrap: 7/8 + 3/8 = 10/8 = 5/4  (still < 2, no wrap); 7/4 + 3/4 = 10/4 = 1/2 mod 2
    g2 = PhaseCodec(denominator=4)
    assert g2.decode(g2.compose(g2.encode(F(7, 4)), g2.encode(F(3, 4)))) == F(1, 2)
    _check_group_laws(g, [g.encode(F(1, 4)), g.encode(F(1, 2)), g.identity])
    with pytest.raises(ValueError):
        g.encode(F(1, 3))               # not representable at denominator 8


def test_free_product_same_colour_merges_cross_colour_does_not():
    """The key property: Z(α);Z(β) fuses to Z(α+β) (one letter), but Z(α);X(β)
    stays TWO letters — the free product is NON-abelian, exactly ZX's (1,1) reality."""
    g = FreeProductPhase()
    Za, Zb = g.letter("Z", F(1, 4)), g.letter("Z", F(1, 8))
    Xb = g.letter("X", F(1, 2))
    # same colour: composes to a single Z(3/8) letter
    assert g.elem(g.compose(Za, Zb)) == (("Z", F(3, 8)),)
    # cross colour: stays a two-letter word (does NOT fuse)
    assert g.elem(g.compose(Za, Xb)) == (("Z", F(1, 4)), ("X", F(1, 2)))
    # non-commutative: Z;X  ≠  X;Z
    assert g.compose(Za, Xb) != g.compose(Xb, Za)


def test_free_product_is_a_group_and_reduces():
    g = FreeProductPhase()
    Za = g.letter("Z", F(1, 4))
    Xb = g.letter("X", F(3, 8))
    word = g.compose(Za, Xb)
    # inverse reverses and negates: (Z¼ X⅜)⁻¹ = X(−⅜) Z(−¼)
    assert g.elem(g.inverse(word)) == (("X", F(-3, 8) % 2 if False else F(-3, 8)),
                                       ("Z", F(-1, 4)))
    _check_group_laws(g, [g.identity, Za, Xb, word])
    # a same-colour pair that cancels to identity collapses to the empty word
    assert g.compose(Za, g.letter("Z", F(-1, 4))) == g.identity
    # phaseless letters vanish (Z(0) = id wire)
    assert g.letter("Z", F(0)) == g.identity


def test_valued_uf_folds_a_zx_11_spider_chain():
    """End-to-end: a chain of (1,1) spiders as UF edges. Same-colour
    fusion happens by the FOLD (no cell, no canonizer); cross-colour stays a word."""
    g = FreeProductPhase()
    uf = ValuedUF(g)
    a, b, c, d = 0, 1, 2, 3
    # Z(¼) between a,b ; Z(⅛) between b,c ; X(½) between c,d
    uf.union(a, b, g.letter("Z", F(1, 4)))
    uf.union(b, c, g.letter("Z", F(1, 8)))
    uf.union(c, d, g.letter("X", F(1, 2)))
    # a → c is a single fused Z(⅜) (same colour merged by the fold — spider fusion, free)
    assert g.elem(uf.rel(a, c)) == (("Z", F(3, 8)),)
    # a → d keeps the colour change: Z(⅜) then X(½), TWO letters (not fused)
    assert g.elem(uf.rel(a, d)) == (("Z", F(3, 8)), ("X", F(1, 2)))
    # canon agrees regardless of which node is root, and inverse is consistent
    assert g.compose(uf.rel(a, c), uf.rel(c, d)) == uf.rel(a, d)


def test_valued_uf_trivial_group_is_a_plain_uf():
    """Degrades to a plain union-find under Trivial (Zucker: 'basically a regular UF')."""
    uf = ValuedUF(Trivial())
    uf.union(0, 1)
    uf.union(1, 2)
    assert uf.canon(0)[0] == uf.canon(2)[0]
    assert uf.rel(0, 2) == 0


def test_valued_uf_shares_the_unionfind_verb_surface():
    """ValuedUF speaks the same verbs as UnionFind — fresh/canon/assert_eq/eq
    — so a caller treats the equality authority uniformly (IntUF vs ValuedUF), with the one
    difference that canon returns (root, g) not (root, σ, v). ``union`` stays a
    back-compat alias of ``assert_eq``."""
    from ehyp.core._valuegroup import Braid
    uf = ValuedUF(Braid())
    a, b, c = uf.fresh(), uf.fresh(), uf.fresh()       # verb: fresh
    uf.assert_eq(a, b)                                  # verb: assert_eq
    assert uf.eq(a, b) and not uf.eq(a, c)             # verb: eq
    uf.union(b, c)                                      # back-compat alias
    assert uf.eq(a, c)
    assert uf.canon(a)[0] == uf.canon(c)[0]            # canon returns (root, g)


def test_free_product_phase_reduces_mod_two():
    """The ZX π-unit fold: with ``modulus=2`` a same-colour chain sums phases mod 2, so
    ``Z(7/4)·Z(3/4) = Z(10/4=5/2) ≡ Z(1/2)`` — the pyzx ``set_phase … % 2``. Single-colour
    components stay abelian (H is a cell, so the overlay never mixes colours)."""
    g = FreeProductPhase(modulus=2)
    Za, Zb = g.letter("Z", F(7, 4)), g.letter("Z", F(3, 4))
    assert g.elem(g.compose(Za, Zb)) == (("Z", F(1, 2)),)     # 10/4 mod 2 = 1/2
    # a full-turn pair vanishes: Z(1)·Z(1) = Z(2) ≡ Z(0) = identity
    assert g.compose(g.letter("Z", F(1)), g.letter("Z", F(1))) == g.identity
