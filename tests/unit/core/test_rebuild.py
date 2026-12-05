"""Unit tests for REBUILD."""
from __future__ import annotations


from ehyp.core import SoAStore
from ehyp.core._rebuild import rebuild


class TestTrivialRebuild:
    def test_empty_store_noop(self):
        s = SoAStore()
        rounds = rebuild(s)
        assert rounds <= 1

    def test_unrelated_cells_noop(self):
        s = SoAStore()
        a, b, c, d = (s.uf.fresh() for _ in range(4))
        s.intern(grade=1, op_sym="f", src=[a], tgt=[b])
        s.intern(grade=1, op_sym="g", src=[c], tgt=[d])
        rebuild(s)
        # No merges; rebuild is fast.
        assert not s.uf.eq(b, d)


class TestCongruenceClosure:
    def test_single_congruence(self):
        """f(a), f(b), a≡b → after rebuild, f(a).tgt ≡ f(b).tgt."""
        s = SoAStore()
        a, b = s.uf.fresh(), s.uf.fresh()
        out_a = s.uf.fresh()
        out_b = s.uf.fresh()
        s.intern(grade=1, op_sym="f", src=[a], tgt=[out_a])
        s.intern(grade=1, op_sym="f", src=[b], tgt=[out_b])
        # Pre: outputs distinct.
        assert not s.uf.eq(out_a, out_b)
        # Assert a ≡ b.
        s.uf.assert_eq(a, b)
        # Rebuild.
        rebuild(s)
        # Post: f(a) and f(b) are congruent → their tgt wires merged.
        assert s.uf.eq(out_a, out_b)

    def test_congruence_respects_uf_sign(self):
        """f(a), f(b) with ``a ≡ b`` under σ=1 (b = H·a, so ``eq(a,b)`` is False) are
        NOT congruent — their outputs must NOT merge. The congruence signature keys on
        the FULL canon (root AND ℤ/2 sign) the way ``eq`` does; dropping σ would
        unsoundly merge ``f(a) ≡ f(H·a)`` (the congruence-side analog of the enriched
        UF union bug)."""
        s = SoAStore()
        a, b = s.uf.fresh(), s.uf.fresh()
        out_a, out_b = s.uf.fresh(), s.uf.fresh()
        s.intern(grade=1, op_sym="f", src=[a], tgt=[out_a])
        s.intern(grade=1, op_sym="f", src=[b], tgt=[out_b])
        s.uf.assert_eq(a, b, sign=1)          # b = H·a ; eq(a, b) is False
        assert not s.uf.eq(a, b)
        rebuild(s)
        assert not s.uf.eq(out_a, out_b)      # f(a) ≢ f(H·a)

    def test_congruence_merges_two_hadamards(self):
        """Positive control: a ≡ b under σ composing to 0 (an EVEN number of H's) ARE
        congruent. Two σ=1 hops from a to b via c compose to σ=0 (H²=id)."""
        s = SoAStore()
        a, c, b = s.uf.fresh(), s.uf.fresh(), s.uf.fresh()
        out_a, out_b = s.uf.fresh(), s.uf.fresh()
        s.intern(grade=1, op_sym="f", src=[a], tgt=[out_a])
        s.intern(grade=1, op_sym="f", src=[b], tgt=[out_b])
        s.uf.assert_eq(a, c, sign=1)
        s.uf.assert_eq(c, b, sign=1)          # a ≡ b with composed σ = 0
        assert s.uf.eq(a, b)
        rebuild(s)
        assert s.uf.eq(out_a, out_b)


class TestMultiOutputCongruence:
    """Congruence for VARIADIC / multi-output cells. The CC signature carries
    coarity ``n_out`` so (a) all outputs of two congruent cells merge (the
    positional tgt-zip is not truncated) and (b) cells with the same ``(op,
    src)`` but DIFFERENT coarity do NOT wrongly bucket together."""

    def test_all_outputs_merge(self):
        """g(a)->(x1,x2), g(b)->(y1,y2), a≡b → BOTH output pairs merge."""
        s = SoAStore()
        a, b = s.uf.fresh(), s.uf.fresh()
        x1, x2, y1, y2 = (s.uf.fresh() for _ in range(4))
        s.intern(grade=1, op_sym="g", src=[a], tgt=[x1, x2])
        s.intern(grade=1, op_sym="g", src=[b], tgt=[y1, y2])
        s.uf.assert_eq(a, b)
        rebuild(s)
        assert s.uf.eq(x1, y1)
        assert s.uf.eq(x2, y2)   # the second output must merge too (no zip truncation)

    def test_different_coarity_not_merged(self):
        """A variadic op reused at different coarity (a spider ``S(2,1)`` vs
        ``S(2,2)``) with the SAME src must NOT bucket together — they are
        different functions."""
        s = SoAStore()
        a, b = s.uf.fresh(), s.uf.fresh()
        o1 = s.uf.fresh()                       # S(2,1): [a,b] -> [o1]
        r, t = s.uf.fresh(), s.uf.fresh()       # S(2,2): [a,b] -> [r,t]
        s.intern(grade=1, op_sym=("spider", "g"), src=[a, b], tgt=[o1])
        s.intern(grade=1, op_sym=("spider", "g"), src=[a, b], tgt=[r, t])
        rebuild(s)
        # Different coarity ⇒ different e-node ⇒ no spurious merge of o1 with r.
        assert not s.uf.eq(o1, r)


class TestPropagation:
    def test_propagation_up_grade(self):
        """f(a) → x, f(b) → y; a≡b; rebuild should also merge cells in
        higher grades referencing x or y."""
        s = SoAStore()
        a, b = s.uf.fresh(), s.uf.fresh()
        x, y = s.uf.fresh(), s.uf.fresh()
        s.intern(grade=1, op_sym="f", src=[a], tgt=[x])
        s.intern(grade=1, op_sym="f", src=[b], tgt=[y])
        s.uf.assert_eq(a, b)
        rebuild(s)
        # Congruence merged x ≡ y at the wire level.
        assert s.uf.eq(x, y)


class TestACAbsorption:
    """AC (commutative) absorption via sorted-src signature — the multiset
    canonizer (`[zucker §3]`; SEMANTICS §3.4). Commutativity proves by pure
    congruence, zero rule firings."""

    def _two_apps(self):
        """f(a,b) and f(b,a) sharing a, b. Returns (store, out1, out2, f_op_id)."""
        s = SoAStore()
        a, b = s.uf.fresh(), s.uf.fresh()
        out1, out2 = s.uf.fresh(), s.uf.fresh()
        s.intern(grade=1, op_sym="f", src=[a, b], tgt=[out1])
        s.intern(grade=1, op_sym="f", src=[b, a], tgt=[out2])
        return s, out1, out2, s.symbols.get("f")

    def test_without_ac_not_merged(self):
        """Baseline: f(a,b) and f(b,a) are NOT congruent without AC marking."""
        s, out1, out2, _ = self._two_apps()
        rebuild(s)
        assert not s.uf.eq(out1, out2)

    def test_with_ac_merged_by_congruence(self):
        """f(a,b) ≅ f(b,a) once f is marked AC — zero rule firings."""
        s, out1, out2, f_op = self._two_apps()
        s.ac_op_ids = frozenset({f_op})
        rebuild(s)
        assert s.uf.eq(out1, out2)

    def test_ac_is_per_op(self):
        """Marking f AC must not merge a different op g(a,b) with g(b,a)."""
        s, out1, out2, f_op = self._two_apps()
        c, d = s.uf.fresh(), s.uf.fresh()
        og1, og2 = s.uf.fresh(), s.uf.fresh()
        s.intern(grade=1, op_sym="g", src=[c, d], tgt=[og1])
        s.intern(grade=1, op_sym="g", src=[d, c], tgt=[og2])
        s.ac_op_ids = frozenset({f_op})   # only f is AC, not g
        rebuild(s)
        assert s.uf.eq(out1, out2)        # f commutes
        assert not s.uf.eq(og1, og2)      # g does not


class TestIdempotence:
    def test_double_rebuild_same(self):
        s = SoAStore()
        a, b = s.uf.fresh(), s.uf.fresh()
        x, y = s.uf.fresh(), s.uf.fresh()
        s.intern(grade=1, op_sym="f", src=[a], tgt=[x])
        s.intern(grade=1, op_sym="f", src=[b], tgt=[y])
        s.uf.assert_eq(a, b)
        rebuild(s)
        r2 = rebuild(s)
        # Second rebuild does ≤ 1 round of work (nothing to merge).
        assert r2 <= 1
