"""Unit tests for Axis-2 topological soundness — the convex / path-induced filter
(SEMANTICS §11). ``is_convex`` rejects a match you cannot contract without a cycle."""
from __future__ import annotations

from ehyp.core import SoAStore
from ehyp.core._convex import (
    is_convex,
    lhs_strongly_connected,
    needs_convex_filter,
    needs_convex_for_rule,
)
from ehyp.functors.carrier_matcher._walk import RuleConjunct, RuleWalk


def _cell(s, op, src, tgt):
    return s.intern(grade=1, op_sym=op, src=src, tgt=tgt)


class TestIsConvex:
    def test_singleton_is_convex(self):
        s = SoAStore()
        a, b = s.uf.fresh(), s.uf.fresh()
        g = _cell(s, "f", [a], [b])
        assert is_convex([g], s) is True

    def test_convex_pair_no_feedback(self):
        # f: a->b, g: b->c. W={f,g} is a straight path — convex.
        s = SoAStore()
        a, b, c = (s.uf.fresh() for _ in range(3))
        f = _cell(s, "f", [a], [b])
        g = _cell(s, "g", [b], [c])
        assert is_convex([f, g], s) is True

    def test_non_convex_match_with_feedback_path_is_rejected(self):
        # W = {f, h}. f: a->b, then an OUTSIDE cell g: b->d, then h: d->e is in W.
        # A path leaves W (through g ∉ W) and returns to W (h) ⇒ NON-convex.
        s = SoAStore()
        a, b, d, e = (s.uf.fresh() for _ in range(4))
        f = _cell(s, "f", [a], [b])
        _g = _cell(s, "g", [b], [d])       # OUTSIDE the match
        h = _cell(s, "h", [d], [e])
        assert is_convex([f, h], s) is False

    def test_wrapping_the_intermediate_cell_makes_it_convex(self):
        # Same shape but W = {f, g, h} contains the intermediate ⇒ convex again.
        s = SoAStore()
        a, b, d, e = (s.uf.fresh() for _ in range(4))
        f = _cell(s, "f", [a], [b])
        g = _cell(s, "g", [b], [d])
        h = _cell(s, "h", [d], [e])
        assert is_convex([f, g, h], s) is True


class TestNeedsConvexFilter:
    def test_gate_is_polymorphic_on_tier(self):
        from ehyp.core import FROBENIUS, MONOIDAL, ZX
        # The tier-only half: SAFE/AMBER report False here; RED (Frobenius/ZX) True.
        assert needs_convex_filter(MONOIDAL) is False
        assert needs_convex_filter(FROBENIUS) is True
        assert needs_convex_filter(ZX) is True


def _conj(ins, outs):
    return RuleConjunct(
        shard_sig=(1, len(ins), len(outs), 0),
        var_names=tuple(ins),
        out_names=tuple(outs),
    )


def _walk(conjuncts, roots):
    return RuleWalk(
        rule_gid=0, name="r",
        lhs_conjuncts=tuple(conjuncts), rhs_conjuncts=(),
        lhs_root_names=tuple(roots),
    )


class TestLhsStronglyConnected:
    """Bonchi II Def. 37 — every LHS boundary input reaches every boundary output."""

    def test_single_cell_input_reaches_output(self):
        assert lhs_strongly_connected(_walk([_conj(["?vx"], ["?root"])], ["?root"])) is True

    def test_chain_is_strongly_connected(self):
        # f: ?vx -> ?i ; g: ?i -> ?root
        rw = _walk([_conj(["?vx"], ["?i"]), _conj(["?i"], ["?root"])], ["?root"])
        assert lhs_strongly_connected(rw) is True

    def test_two_inputs_both_reach_single_output(self):
        assert lhs_strongly_connected(_walk([_conj(["?vx", "?vy"], ["?root"])], ["?root"])) is True

    def test_disconnected_parallel_components_are_rejected(self):
        # f: ?vx -> ?r1 ; g: ?vy -> ?r2 ; ?vx never reaches ?r2 ⇒ not strongly connected.
        rw = _walk([_conj(["?vx"], ["?r1"]), _conj(["?vy"], ["?r2"])], ["?r1", "?r2"])
        assert lhs_strongly_connected(rw) is False

    def test_unreachable_output_is_rejected(self):
        # ?r2 is never produced, so no input reaches it.
        rw = _walk([_conj(["?vx"], ["?r1"])], ["?r1", "?r2"])
        assert lhs_strongly_connected(rw) is False

    def test_ground_lhs_no_free_input_is_vacuous(self):
        assert lhs_strongly_connected(_walk([_conj([], ["?root"])], ["?root"])) is True

    def test_empty_lhs_is_vacuous(self):
        assert lhs_strongly_connected(_walk([], ["?root"])) is True


class TestNeedsConvexForRule:
    """The sound per-rule gate — the fix: a non-left-connected AMBER rule is filtered."""

    def _sc(self):   # strongly connected
        return _walk([_conj(["?vx"], ["?root"])], ["?root"])

    def _nsc(self):  # NOT strongly connected (parallel components)
        return _walk([_conj(["?vx"], ["?r1"]), _conj(["?vy"], ["?r2"])], ["?r1", "?r2"])

    def test_red_always_needs_filter(self):
        from ehyp.core import FROBENIUS
        assert needs_convex_for_rule(FROBENIUS, self._sc()) is True
        assert needs_convex_for_rule(FROBENIUS, self._nsc()) is True

    def test_safe_never_needs_filter(self):
        from ehyp.core import MONOIDAL
        assert needs_convex_for_rule(MONOIDAL, self._sc()) is False
        assert needs_convex_for_rule(MONOIDAL, self._nsc()) is False

    def test_amber_skips_strongly_connected_filters_the_rest(self):
        from ehyp.core import SYMMETRIC
        # left-connected (strongly-connected LHS) ⇒ vacuous, skip.
        assert needs_convex_for_rule(SYMMETRIC, self._sc()) is False
        # THE FIX: non-left-connected AMBER rule now runs the convex filter.
        assert needs_convex_for_rule(SYMMETRIC, self._nsc()) is True
