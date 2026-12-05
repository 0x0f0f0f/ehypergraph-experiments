"""Unit tests for the enriched UF (IntUF[ℤ/2, ℤ])."""
from __future__ import annotations

import numpy as np
import pytest

from ehyp.core import IntUF, UnionFind


class TestFresh:
    def test_monotone(self):
        u = IntUF()
        ws = [u.fresh() for _ in range(5)]
        assert ws == [0, 1, 2, 3, 4]

    def test_canon_fresh_is_identity(self):
        u = IntUF()
        w = u.fresh()
        root, s, v = u.canon(w)
        assert root == w
        assert s == 0
        assert v == 0

    def test_batch_alloc(self):
        u = IntUF()
        rng = u.fresh_batch(10)
        assert rng.tolist() == list(range(10))
        assert len(u) == 10
        for w in rng:
            assert u.canon(int(w))[0] == int(w)


class TestAssertEq:
    def test_trivial_merge(self):
        u = IntUF()
        a, b = u.fresh(), u.fresh()
        u.assert_eq(a, b, sign=0, val=0)
        assert u.eq(a, b)

    def test_eq_reflexive(self):
        u = IntUF()
        a = u.fresh()
        assert u.eq(a, a)

    def test_eq_symmetric(self):
        u = IntUF()
        a, b = u.fresh(), u.fresh()
        u.assert_eq(a, b)
        assert u.eq(a, b)
        assert u.eq(b, a)

    def test_eq_transitive(self):
        u = IntUF()
        a, b, c = u.fresh(), u.fresh(), u.fresh()
        u.assert_eq(a, b)
        u.assert_eq(b, c)
        assert u.eq(a, c)

    def test_idempotent_merge(self):
        u = IntUF()
        a, b = u.fresh(), u.fresh()
        u.assert_eq(a, b)
        u.assert_eq(a, b)    # no-op (already merged)
        assert u.eq(a, b)

    def test_distinct_e_classes(self):
        u = IntUF()
        a, b, c = u.fresh(), u.fresh(), u.fresh()
        u.assert_eq(a, b)
        assert not u.eq(a, c)


class TestComposedSign:
    """The v2 §4.5 corrected case: edge sign on merge MUST be composed, not +1.

    A v2.0-bug implementation (edge_sgn = 0) would FAIL this test, so this is
    the critical guard against regressing the bug."""

    def test_two_step_negation_composes_to_plus(self):
        """assert_eq(a, b, σ=-1) + assert_eq(b, c, σ=-1) → canon(a)/canon(c)
        differ by σ = (-1)·(-1) = +1 (XOR: 1 ⊕ 1 = 0)."""
        u = IntUF()
        a, b, c = u.fresh(), u.fresh(), u.fresh()
        u.assert_eq(a, b, sign=1, val=0)        # 1 in ℤ/2 = "-1"
        u.assert_eq(b, c, sign=1, val=0)
        ra, sa, _ = u.canon(a)
        rc, sc, _ = u.canon(c)
        assert ra == rc
        # canon's σ counts edges from x to root. The chain a → b → c may
        # store the merges as different topologies depending on union-by-size,
        # but the IMPORTANT invariant: the signed difference between canon(a)
        # and canon(c) is 0 (since a ≡[+1] c after composition).
        # Equivalently: σ_a XOR σ_c == 0 (composed sign of a → c through root).
        assert (sa ^ sc) == 0

    def test_three_step_negation_yields_minus(self):
        """Three negations: σ = (-1)^3 = -1 (XOR: 1)."""
        u = IntUF()
        a, b, c, d = u.fresh(), u.fresh(), u.fresh(), u.fresh()
        u.assert_eq(a, b, sign=1)
        u.assert_eq(b, c, sign=1)
        u.assert_eq(c, d, sign=1)
        ra, sa, _ = u.canon(a)
        rd, sd, _ = u.canon(d)
        assert ra == rd
        # Composed sign a → d (through root) = (-1) · (-1) · (-1) = -1.
        # σ_a XOR σ_d should be 1.
        assert (sa ^ sd) == 1

    def test_val_composition(self):
        """assert_eq(a, b, val=3) + assert_eq(b, c, val=5) → composed val a→c = 8,
        with a WELL-DEFINED sign (not just magnitude). ``label(a→b)=3`` means
        ``canon(a).v - canon(b).v == 3``; composing, ``canon(a).v - canon(c).v == 8``
        regardless of union-by-size topology."""
        u = IntUF()
        a, b, c = u.fresh(), u.fresh(), u.fresh()
        u.assert_eq(a, b, val=3)
        u.assert_eq(b, c, val=5)
        ra, _, va = u.canon(a)
        rc, _, vc = u.canon(c)
        assert ra == rc
        assert va - vc == 8


class TestWellDefinedRelativeLabel:
    """The groupoid invariant: after ``assert_eq(a, b, σ, v)`` the relative label
    ``canon(a) ⊖ canon(b)`` MUST equal ``(σ, v)`` — well-defined independent of the
    union-by-size topology (SEMANTICS §3.5: "root-relative labels agree
    post-union"). This is the guard for the union's two-branch sign-of-``edge_val``
    bug: ℤ/2 sign is self-inverse and never exposed it, but the ℤ ``val`` did — the
    ``else`` branch negated ``edge_val`` the wrong way, so the relative val flipped
    sign depending on which tree won by size."""

    def test_val_sign_independent_of_which_branch_fires(self):
        # Fresh pair: size[root_a] == size[root_b] ⇒ the ``else`` branch fires.
        u = IntUF()
        a, b = u.fresh(), u.fresh()
        u.assert_eq(a, b, val=5)
        assert u.canon(a)[2] - u.canon(b)[2] == 5

        # Give b the bigger tree ⇒ the ``if`` branch fires for the SAME assertion.
        u2 = IntUF()
        a2, b2, x2 = u2.fresh(), u2.fresh(), u2.fresh()
        u2.assert_eq(b2, x2)                       # b2's component grows to size 2
        u2.assert_eq(a2, b2, val=5)                # size[a2]=1 < size[b2]=2 ⇒ if-branch
        assert u2.canon(a2)[2] - u2.canon(b2)[2] == 5

    def test_negative_val_composes_signed(self):
        u = IntUF()
        a, b, c = u.fresh(), u.fresh(), u.fresh()
        u.assert_eq(a, b, val=7)                   # a - b = 7
        u.assert_eq(b, c, val=-2)                  # b - c = -2  ⇒ a - c = 5
        assert u.canon(a)[2] - u.canon(c)[2] == 5

    def test_ground_truth_potentials(self):
        """Model check: assign each wire a true (sign, potential); assert a spanning
        set of edges with the induced labels; every pairwise relative label read back
        from ``canon`` must match the model. Exercises both union branches, deep
        chains, and path compression at once."""
        import random
        rng = random.Random(20260701)
        N = 60
        u = IntUF()
        wires = [u.fresh() for _ in range(N)]
        true_sign = [rng.randint(0, 1) for _ in range(N)]
        true_val = [rng.randint(-50, 50) for _ in range(N)]
        # Spanning tree in a shuffled order (varies which side wins by size), plus a
        # few redundant-but-CONSISTENT edges (must be idempotent no-ops).
        order = list(range(1, N))
        rng.shuffle(order)
        for i in order:
            j = rng.randint(0, i - 1)
            u.assert_eq(wires[i], wires[j],
                        sign=true_sign[i] ^ true_sign[j],
                        val=true_val[i] - true_val[j])
        for _ in range(20):
            i, j = rng.randint(0, N - 1), rng.randint(0, N - 1)
            u.assert_eq(wires[i], wires[j],
                        sign=true_sign[i] ^ true_sign[j],
                        val=true_val[i] - true_val[j])
        # All in one component; every pairwise relative label matches the model.
        for _ in range(300):
            i, j = rng.randint(0, N - 1), rng.randint(0, N - 1)
            ri, si, vi = u.canon(wires[i])
            rj, sj, vj = u.canon(wires[j])
            assert ri == rj
            assert (si ^ sj) == (true_sign[i] ^ true_sign[j])
            assert (vi - vj) == (true_val[i] - true_val[j])


class TestPathCompression:
    def test_chain_collapses_to_star(self):
        """After canon on a long chain, all nodes point directly at root."""
        u = IntUF()
        ws = [u.fresh() for _ in range(10)]
        # Chain them all together.
        for i in range(9):
            u.assert_eq(ws[i], ws[i + 1])
        # Force path compression by calling canon on every node.
        roots = [u.canon(w)[0] for w in ws]
        assert len(set(roots)) == 1
        # After compression: every node's parent should == root.
        # (Direct access through _parent for the white-box check.)
        root = roots[0]
        for w in ws:
            if w != root:
                assert u._parent[w] == root

    def test_labels_stable_across_recanon(self):
        """Pass 2 (label rewrite on compression) must preserve every node's composed
        label. A deep signed+valued chain, canon'd twice: the second canon reads the
        ROOT-RELATIVE labels Pass 2 wrote and must return the identical (root, σ, v)."""
        u = IntUF()
        ws = [u.fresh() for _ in range(12)]
        for i in range(11):
            u.assert_eq(ws[i], ws[i + 1], sign=i % 2, val=i + 1)
        first = [u.canon(w) for w in ws]           # compresses the whole chain
        # Every intermediate now points straight at the root (Pass 2 ran)...
        root = first[0][0]
        assert all(f[0] == root for f in first)
        assert all(u._parent[w] == root for w in ws if w != root)
        # ...and re-reading the rewritten labels is a fixpoint.
        assert [u.canon(w) for w in ws] == first


class TestKernelMatchesGroupSpec:
    """The numba fold kernel and the abstract ``Group`` objects are two
    declarations of one fold — the group is the spec, the kernel is the opted-into
    (``numba_fold``) implementation. These oracle tests pin them together so neither
    can silently drift: fold the SAME edge chain via ``canon`` (kernel) and via the
    group's own ``compose``/``inverse`` (spec) and require identical ``(σ, v)``."""

    def test_kernel_sign_fold_matches_Sign_group(self):
        from ehyp.core._valuegroup import Sign
        g = Sign()
        u = IntUF()
        ws = [u.fresh() for _ in range(8)]
        edge_sign = [(i * 5) % 2 for i in range(7)]
        for i in range(7):
            u.assert_eq(ws[i], ws[i + 1], sign=edge_sign[i], val=0)
        # spec fold: compose the edge signs a0→root through the chain via Sign.compose.
        spec = 0
        for s in edge_sign:
            spec = g.compose(spec, s)
        # kernel: σ(a0) ⊕ σ(a_last) is the composed sign a0→a_last (both through root).
        s0 = u.canon(ws[0])[1]
        slast = u.canon(ws[-1])[1]
        assert g.compose(s0, slast) == spec        # kernel agrees with the Sign spec

    def test_kernel_val_fold_matches_AdditiveInt_group(self):
        from ehyp.core._valuegroup import AdditiveInt
        g = AdditiveInt()
        u = IntUF()
        ws = [u.fresh() for _ in range(8)]
        edge_val = [i - 3 for i in range(7)]
        for i in range(7):
            u.assert_eq(ws[i], ws[i + 1], sign=0, val=edge_val[i])
        # spec: the composed val a0→a_last = Σ edge_val via AdditiveInt.compose.
        spec = 0
        for v in edge_val:
            spec = g.compose(spec, v)
        v0 = u.canon(ws[0])[2]
        vlast = u.canon(ws[-1])[2]
        # kernel: v(a0) - v(a_last) is the composed val (a0 relative to a_last).
        assert g.compose(v0, g.inverse(vlast)) == spec

    def test_non_abelian_group_is_rejected_not_silently_wrong(self):
        """A ``numba_fold == ''`` group (e.g. a free/braid product) CANNOT ride the
        ℤ-val column — ``IntUF`` must raise, forcing the ``ValuedUF`` overlay, never
        fold it silently wrong (the guard branches at ``_uf.py:242-249``)."""
        import pytest

        class _FreeProduct:
            numba_fold = ""      # non-abelian ⇒ no numba column fold
        with pytest.raises(ValueError):
            IntUF(value_group=_FreeProduct())


class TestBatchCanon:
    def test_batch_matches_scalar(self):
        u = IntUF()
        ws = [u.fresh() for _ in range(20)]
        for i in range(0, 18, 2):
            u.assert_eq(ws[i], ws[i + 1])
        xs = np.array(ws, dtype=np.int64)
        roots, sigmas, vals = u.canon_batch(xs)
        for i, w in enumerate(ws):
            r, s, v = u.canon(w)
            assert roots[i] == r
            assert sigmas[i] == s
            assert vals[i] == v

    def test_batch_matches_scalar_with_labels(self):
        """The batched kernel must agree with scalar ``canon`` on the enriched
        (σ, v) labels too, not just roots — a fresh UF so the batch kernel does the
        compression (scalar path pre-compressed in the other test)."""
        u = IntUF()
        ws = [u.fresh() for _ in range(16)]
        for i in range(15):
            u.assert_eq(ws[i], ws[i + 1], sign=(i * 3) % 2, val=(-1) ** i * (i + 1))
        xs = np.array(ws, dtype=np.int64)
        roots, sigmas, vals = u.canon_batch(xs)
        for i, w in enumerate(ws):
            r, s, v = u.canon(w)
            assert (roots[i], sigmas[i], vals[i]) == (r, s, v)


class TestGrow:
    def test_grow_on_overflow(self):
        """fresh past initial capacity triggers grow-by-doubling."""
        u = IntUF(capacity=4)
        ws = [u.fresh() for _ in range(20)]
        # All distinct roots.
        for w in ws:
            assert u.canon(w)[0] == w
        # Now merge some across the grow boundary.
        u.assert_eq(ws[0], ws[15])
        assert u.eq(ws[0], ws[15])

    def test_fresh_batch_grow_preserves_labels(self):
        """``fresh_batch`` crossing the capacity boundary (the grow path) must leave
        the arena a clean identity, so labelled merges across it stay well-defined."""
        u = IntUF(capacity=4)
        a = u.fresh()
        rng = u.fresh_batch(10)                     # forces _grow inside fresh_batch
        assert len(u) == 11
        for w in rng:                               # every batched wire is its own root
            assert u.canon(int(w)) == (int(w), 0, 0)
        u.assert_eq(a, int(rng[7]), sign=1, val=9)
        assert u.canon(a)[2] - u.canon(int(rng[7]))[2] == 9
        assert (u.canon(a)[1] ^ u.canon(int(rng[7]))[1]) == 1


class TestAbstractInterface:
    def test_int_uf_subclasses_unionfind(self):
        assert issubclass(IntUF, UnionFind)

    def test_methods_present(self):
        u = IntUF()
        assert callable(u.fresh)
        assert callable(u.canon)
        assert callable(u.assert_eq)
        assert callable(u.eq)


class TestBoundsCheck:
    def test_canon_out_of_range_raises(self):
        u = IntUF()
        u.fresh()
        with pytest.raises(IndexError):
            u.canon(99)

    def test_assert_eq_out_of_range_raises(self):
        u = IntUF()
        u.fresh()
        with pytest.raises(IndexError):
            u.assert_eq(0, 99)
