"""Unit tests for additive + Q_ext extraction."""
from __future__ import annotations

import math

from ehyp.core import (
    BooleanQuantale,
    Extraction,
    LogProbQuantale,
    SoAStore,
    TropicalQuantale,
    extract,
)


class TestQuantales:
    def test_tropical(self):
        q = TropicalQuantale()
        assert q.top == math.inf
        assert q.bot == -math.inf
        assert q.meet(3, 5) == 3
        assert q.join(3, 5) == 5
        assert q.compose(3, 5) == 8

    def test_logprob(self):
        q = LogProbQuantale()
        assert q.meet(0.5, 0.7) == 0.7   # higher prob wins
        assert q.join(0.5, 0.7) == 0.5
        assert q.compose(0.5, 0.4) == 0.2

    def test_boolean(self):
        q = BooleanQuantale()
        assert q.meet(True, False) is True
        assert q.compose(True, True) is True
        assert q.compose(True, False) is False


class TestExtraction:
    def test_empty_store(self):
        s = SoAStore()
        result = extract(s, TropicalQuantale())
        assert isinstance(result, Extraction)
        assert len(result.chosen) == 0

    def test_single_cell(self):
        s = SoAStore()
        a, b = s.uf.fresh(), s.uf.fresh()
        gid = s.intern(grade=1, op_sym="f", src=[a], tgt=[b])
        result = extract(s, TropicalQuantale())
        # The tgt root b is the e-class key.
        assert b in result.chosen
        assert result.chosen[b] == gid

    def test_min_cost_walks_subtrees(self):
        """Extraction is a bottom-up MIN-COST DP, not intrinsic-only. An e-class with
        two members of EQUAL intrinsic cost but DIFFERENT subtree cost must pick the one
        with the cheaper subtree. The old code weighed only the cell's own cost, so it
        kept whichever member was interned first — here the expensive one."""
        s = SoAStore()
        # Expensive member: f(w2) where w2 is produced by a 2-deep g;g chain — interned
        # FIRST (so an intrinsic-only tie-break would keep it).
        w0, w1, w2, out2 = (s.uf.fresh() for _ in range(4))
        s.intern(grade=1, op_sym="g", src=[w0], tgt=[w1])
        s.intern(grade=1, op_sym="g", src=[w1], tgt=[w2])
        m_expensive = s.intern(grade=1, op_sym="f", src=[w2], tgt=[out2])
        # Cheap member: f(a) where a is a boundary input — subtree cost 0.
        a, out1 = s.uf.fresh(), s.uf.fresh()
        m_cheap = s.intern(grade=1, op_sym="f", src=[a], tgt=[out1])
        # Same output e-class.
        s.uf.assert_eq(out1, out2)
        cls = s.uf.canon(out1)[0]
        result = extract(s, TropicalQuantale())
        assert result.chosen[cls] == m_cheap        # cheaper TOTAL, not first-interned
        assert result.chosen[cls] != m_expensive
        assert result.weights[cls] == 1.0           # f(boundary) = 1, not 1+g+g = 3

    def test_quantale_does_not_touch_uf(self):
        """v2 §5 separation: Q_ext NEVER touches the UF."""
        s = SoAStore()
        a, b = s.uf.fresh(), s.uf.fresh()
        s.intern(grade=1, op_sym="f", src=[a], tgt=[b])
        # Snapshot UF state.
        parent_before = s.uf._parent.copy()
        sign_before = s.uf._sign.copy()
        # Extract.
        extract(s, TropicalQuantale())
        # UF unchanged.
        import numpy as np
        assert np.array_equal(s.uf._parent[: s.uf._W], parent_before[: s.uf._W])
        assert np.array_equal(s.uf._sign[: s.uf._W], sign_before[: s.uf._W])
