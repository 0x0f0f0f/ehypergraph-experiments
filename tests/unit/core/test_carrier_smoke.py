"""Smoke tests for the public ``Carrier`` surface."""
from __future__ import annotations

import pytest

from ehyp.core import (
    MONOIDAL,
    SYMMETRIC,
    Carrier,
    Enrichment,
    TRIVIAL,
    MatcherCache,
)


class TestConstruction:
    def test_default(self):
        c = Carrier()
        assert c.enrichment is MONOIDAL

    def test_with_doctrine(self):
        c = Carrier(enrichment=SYMMETRIC)
        assert c.enrichment is SYMMETRIC

    def test_source_category_default(self):
        c = Carrier()
        assert c.source_category is None

    def test_source_category_setter(self):
        c = Carrier()
        c.source_category = "discopy.symmetric"
        assert c.source_category == "discopy.symmetric"

    def test_proof_buffer_toggled_by_h(self):
        c_off = Carrier(enrichment=Enrichment(TRIVIAL, h=-1))
        c_on = Carrier(enrichment=Enrichment(TRIVIAL, h=0))
        assert c_off._proof_buffer is None
        assert c_on._proof_buffer is not None


class TestPublicSurface:
    def test_matcher_cache_public(self):
        c = Carrier()
        assert isinstance(c.matcher_cache, MatcherCache)

    def test_intern_lowers_discopy_diagram(self):
        """intern accepts a discopy Diagram and returns a wire-id."""
        from discopy.monoidal import Box, Ty
        c = Carrier()
        X, Y = Ty("X"), Ty("Y")
        f = Box("f", X, Y)
        gid = c.intern(f)
        assert isinstance(gid, int)
        assert gid >= 0

    def test_saturate_empty_reaches_fp(self):
        c = Carrier()
        rounds, matches, fp = c.saturate(fuel=10)
        # Empty carrier: no matcher → immediate fixpoint.
        assert fp is True
        assert matches == 0

    def test_equiv_reflexive(self):
        c = Carrier()
        assert c.equiv(0, 0) is True

    def test_equiv_distinct_wires(self):
        c = Carrier()
        w1 = c._uf.fresh()
        w2 = c._uf.fresh()
        assert c.equiv(w1, w2) is False

    def test_equiv_after_merge(self):
        c = Carrier()
        w1 = c._uf.fresh()
        w2 = c._uf.fresh()
        c._uf.assert_eq(w1, w2)
        assert c.equiv(w1, w2) is True


class TestUnion:
    def test_union_mutable(self):
        c1 = Carrier()
        c2 = Carrier()
        result = c1.union(c2)
        assert result is c1   # mutable: returns self

    def test_union_immutable_returns_new(self):
        c1 = Carrier()
        c2 = Carrier()
        result = c1.union_immutable(c2)
        assert result is not c1
        assert result is not c2


class TestIntrospection:
    def test_view_cells_at_empty(self):
        c = Carrier()
        cells = list(c.view_cells_at(1))
        assert cells == []

    def test_stats(self):
        c = Carrier()
        stats = c.stats()
        assert stats.n_wires == 0


class TestDuckTypeDiscopy:
    """The Carrier duck-types a discopy category (ARCHITECTURE.md §1): ``then`` is the
    boundary pushout (as in discopy ``Hypergraph.then``), ``tensor`` juxtaposes, and the
    categorical laws hold up to e-graph equality (``.equiv``), not ``==``.
    A 'box' morphism is minted from fresh boundary wires (its interior is irrelevant to
    the boundary laws)."""

    @staticmethod
    def _box(c, n_dom, n_cod):
        """A generator morphism ``A → B`` of the given widths (fresh boundary wires)."""
        from ehyp.core.carrier import Morphism
        return Morphism(c, c.wires(n_dom), c.wires(n_cod))

    def test_id_is_a_wire_passthrough(self):
        c = Carrier()
        i = c.id(2)                          # id on a width-2 type
        assert i.dom == i.cod and len(i.dom) == 2

    def test_left_identity_up_to_equiv(self):
        c = Carrier()
        f = self._box(c, 2, 3)               # f : A → B
        assert c.then(c.id(f.dom), f).equiv(f)      # id(A) ; f == f

    def test_right_identity_up_to_equiv(self):
        c = Carrier()
        f = self._box(c, 2, 3)
        assert c.then(f, c.id(f.cod)).equiv(f)      # f ; id(B) == f

    def test_composition_connects_the_shared_boundary(self):
        c = Carrier()
        f, g = self._box(c, 2, 3), self._box(c, 3, 1)   # f:A→B, g:B→C
        fg = c.then(f, g)
        assert fg.dom == f.dom and fg.cod == g.cod      # (f;g): A → C
        # the pushout identified f.cod with g.dom
        assert all(c.equiv(a, b) for a, b in zip(f.cod, g.dom))

    def test_associativity_up_to_equiv(self):
        c = Carrier()
        f, g, h = self._box(c, 1, 2), self._box(c, 2, 2), self._box(c, 2, 1)
        assert c.then(c.then(f, g), h).equiv(c.then(f, c.then(g, h)))

    def test_then_width_mismatch_raises(self):
        c = Carrier()
        f, g = self._box(c, 1, 2), self._box(c, 3, 1)   # 2 ≠ 3
        with pytest.raises(ValueError):
            c.then(f, g)

    def test_tensor_juxtaposes_boundaries(self):
        c = Carrier()
        f, g = self._box(c, 1, 2), self._box(c, 2, 1)
        fg = c.tensor(f, g)
        assert fg.dom == f.dom + g.dom and fg.cod == f.cod + g.cod

    def test_interchange_up_to_equiv(self):
        c = Carrier()
        # (f;g) ⊗ (h;k) == (f⊗h) ; (g⊗k)   — the bifunctoriality / interchange law
        f, g = self._box(c, 1, 2), self._box(c, 2, 1)
        h, k = self._box(c, 2, 1), self._box(c, 1, 2)
        lhs = c.tensor(c.then(f, g), c.then(h, k))
        rhs = c.then(c.tensor(f, h), c.tensor(g, k))
        assert lhs.equiv(rhs)
