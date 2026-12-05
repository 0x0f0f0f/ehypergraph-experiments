"""Unit tests for ``SoAStore`` (View B + CSR View A)."""
from __future__ import annotations


from ehyp.core import SoAStore


class TestSingleIntern:
    def test_grade0_cells_via_wires(self):
        """Wires live in the UF, not as cells."""
        s = SoAStore()
        w1 = s.uf.fresh()
        w2 = s.uf.fresh()
        assert w1 != w2

    def test_grade1_intern(self):
        s = SoAStore()
        a, b, c = s.uf.fresh(), s.uf.fresh(), s.uf.fresh()
        gid = s.intern(grade=1, op_sym="plus", src=[a, b], tgt=[c])
        # Tagged gid: high 8 bits = grade.
        assert gid >> 56 == 1

    def test_hashcons_hit(self):
        s = SoAStore()
        a, b, c = s.uf.fresh(), s.uf.fresh(), s.uf.fresh()
        g1 = s.intern(grade=1, op_sym="plus", src=[a, b], tgt=[c])
        g2 = s.intern(grade=1, op_sym="plus", src=[a, b], tgt=[c])
        assert g1 == g2

    def test_distinct_cells_distinct_gids(self):
        s = SoAStore()
        a, b, c, d = (s.uf.fresh() for _ in range(4))
        g1 = s.intern(grade=1, op_sym="plus", src=[a, b], tgt=[c])
        g2 = s.intern(grade=1, op_sym="plus", src=[a, b], tgt=[d])  # different tgt
        assert g1 != g2

    def test_distinct_ops_distinct_shards(self):
        s = SoAStore()
        a, b, c = s.uf.fresh(), s.uf.fresh(), s.uf.fresh()
        g1 = s.intern(grade=1, op_sym="plus", src=[a, b], tgt=[c])
        g2 = s.intern(grade=1, op_sym="times", src=[a, b], tgt=[c])
        assert g1 != g2


class TestSignDistinct:
    """The sign is not part of the hashcons key: f(x) and f(-x) with the same
    src/tgt share a gid; sign equivariance is recorded on REBUILD edges."""

    def test_same_src_different_sign_same_cell(self):
        """Sign of the cell is a side column, not part of the hashcons key.
        Two interns with same src/tgt but different sign land in the same gid
        (sign goes to the row's sign column, not the key)."""
        s = SoAStore()
        a, b = s.uf.fresh(), s.uf.fresh()
        g1 = s.intern(grade=1, op_sym="f", src=[a], tgt=[b], sign=0)
        g2 = s.intern(grade=1, op_sym="f", src=[a], tgt=[b], sign=1)
        # Hashcons key = src + tgt (canonical). Same gid; the sign on the
        # SECOND intern is silently dropped (caller should use REBUILD edge).
        assert g1 == g2


class TestHigherGrade:
    def test_grade2_intern(self):
        """Grade-2 cell whose src/tgt are grade-1 gids."""
        s = SoAStore()
        a, b, c = s.uf.fresh(), s.uf.fresh(), s.uf.fresh()
        g1 = s.intern(grade=1, op_sym="lhs", src=[a, b], tgt=[c])
        g2 = s.intern(grade=1, op_sym="rhs", src=[a, b], tgt=[c])
        rule = s.intern(grade=2, op_sym="rule_comm", src=[g1], tgt=[g2])
        assert rule >> 56 == 2

    def test_grade3_theory(self):
        """Grade-3 theory whose src/tgt are grade-2 rule gids."""
        s = SoAStore()
        a, b = s.uf.fresh(), s.uf.fresh()
        g1 = s.intern(grade=1, op_sym="L", src=[a], tgt=[b])
        g2 = s.intern(grade=1, op_sym="R", src=[a], tgt=[b])
        rule = s.intern(grade=2, op_sym="R1", src=[g1], tgt=[g2])
        theory = s.intern(grade=3, op_sym="T", src=[rule], tgt=[rule])
        assert theory >> 56 == 3


class TestCanonOnIntern:
    """Eager UF canon on src/tgt before hashcons."""

    def test_uf_merge_changes_hashcons_key(self):
        """When UF merges two wires, subsequent interns with the same src
        (under canon) should HIT the hashcons (not re-allocate)."""
        s = SoAStore()
        a, b, c = s.uf.fresh(), s.uf.fresh(), s.uf.fresh()
        # First intern with src=[a]
        g1 = s.intern(grade=1, op_sym="f", src=[a], tgt=[c])
        # Merge a == b via UF.
        s.uf.assert_eq(a, b)
        # Now intern with src=[b]; under canon b == a, so should HIT.
        g2 = s.intern(grade=1, op_sym="f", src=[b], tgt=[c])
        assert g1 == g2


class TestIntrospection:
    def test_view_shard(self):
        s = SoAStore()
        a, b = s.uf.fresh(), s.uf.fresh()
        s.intern(grade=1, op_sym="f", src=[a], tgt=[b])
        plus_id = s.symbols.get("f")
        key = (1, 1, 1, plus_id)
        shape = s.view_shard(key)
        assert shape is not None
        assert shape.K == 1

    def test_view_cells_at(self):
        s = SoAStore()
        a, b = s.uf.fresh(), s.uf.fresh()
        s.intern(grade=1, op_sym="f", src=[a], tgt=[b])
        s.intern(grade=1, op_sym="g", src=[a], tgt=[b])
        shards_at_1 = list(s.view_cells_at(1))
        assert len(shards_at_1) == 2

    def test_n_cells_at(self):
        s = SoAStore()
        a, b = s.uf.fresh(), s.uf.fresh()
        s.intern(grade=1, op_sym="f", src=[a], tgt=[b])
        s.intern(grade=1, op_sym="f", src=[b], tgt=[a])
        assert s.n_cells_at(1) == 2
        assert s.n_cells_at(2) == 0


class TestLiveness:
    """The scan-liveness interface — is_live / mark_dead /
    live_cells_at — so the invariant is enforced by the store, not a raw-set convention."""

    def test_mark_dead_hides_from_is_live_and_live_cells_at(self):
        s = SoAStore()
        a, b, c = (s.uf.fresh() for _ in range(3))
        g0 = s.intern(grade=1, op_sym="f", src=[a], tgt=[b])
        g1 = s.intern(grade=1, op_sym="g", src=[b], tgt=[c])
        assert set(s.live_cells_at(1)) == {g0, g1}
        assert s.is_live(g0) and s.is_live(g1)
        s.mark_dead(g0)
        assert not s.is_live(g0) and s.is_live(g1)
        assert set(s.live_cells_at(1)) == {g1}      # dead cell filtered from the scan
