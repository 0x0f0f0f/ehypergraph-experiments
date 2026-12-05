"""The two-mode adequacy ablation for a NON-silent law (commutativity).

Same theorem `a + b ≅ b + a`, two modes:

  * **explicit** — fire the `comm: x+y → y+x` rule (the interpreted matcher).
  * **absorbed** — mark `+` AC; REBUILD's sorted-src signature proves it by
    pure congruence, ZERO rule firings.

Both reach `equiv=True`; absorbed is strictly cheaper. This is the
two-mode adequacy ablation (explicit vs absorbed) / T6 property realised for a law that
is NOT silent in the cospan substrate (unlike monoidal associativity).
"""
from __future__ import annotations

from ehyp.core import MONOIDAL, Carrier
from ehyp.core._rebuild import rebuild
from ehyp.functors import lower_theory, saturate_with_theory
from ehyp.functors.diagram_carrier import lower
from ehyp.rewrite import equation, theory, vars
from ehyp.rewrite._trace import to_diagram


def _goal_outputs(carrier):
    """Lower `a + b` and `b + a` sharing their boundary; return (out_ab, out_ba)."""
    a, b = vars("a b")
    env: dict = {}
    out_ab = lower(carrier, to_diagram(a + b), wire_env=env)
    out_ba = lower(carrier, to_diagram(b + a), wire_env=env)
    return int(out_ab[0]), int(out_ba[0])


def test_explicit_fires_the_comm_rule():
    """Explicit mode: the comm rule fires (≥ 1 merge) and proves commutativity."""
    c = Carrier(enrichment=MONOIDAL)
    x, y = vars("x y")
    theory_gid = lower_theory(c, theory(equation(x + y, y + x, name="comm")))
    out_ab, out_ba = _goal_outputs(c)
    assert not c._uf.eq(out_ab, out_ba)
    stats = saturate_with_theory(c, theory_gid)
    assert c._uf.eq(out_ab, out_ba)
    assert stats["merges"] >= 1            # a rule genuinely fired


def test_absorbed_proves_by_congruence_zero_firings():
    """Absorbed mode: mark `+` AC; congruence proves commutativity, 0 firings."""
    c = Carrier(enrichment=MONOIDAL)
    out_ab, out_ba = _goal_outputs(c)
    # Mark `+` commutative — REBUILD's signature now sorts its src (multiset
    # canonizer). No rule is lowered, no matcher run, no firing.
    plus_op = c._store.symbols.get("+")
    c._store.ac_op_ids = frozenset({plus_op})
    assert not c._uf.eq(out_ab, out_ba)
    rebuild(c._store)
    assert c._uf.eq(out_ab, out_ba)        # proved by pure congruence


def test_ablation_absorbed_cheaper_than_explicit():
    """The headline: same verdict, absorbed strictly cheaper (0 rule firings)."""
    # explicit
    ce = Carrier(enrichment=MONOIDAL)
    x, y = vars("x y")
    theory_gid = lower_theory(ce, theory(equation(x + y, y + x, name="comm")))
    e_ab, e_ba = _goal_outputs(ce)
    e_stats = saturate_with_theory(ce, theory_gid)
    explicit_firings = e_stats["merges"]

    # absorbed
    ca = Carrier(enrichment=MONOIDAL)
    a_ab, a_ba = _goal_outputs(ca)
    ca._store.ac_op_ids = frozenset({ca._store.symbols.get("+")})
    rebuild(ca._store)
    absorbed_firings = 0                    # congruence only — nothing fired

    assert ce._uf.eq(e_ab, e_ba)            # explicit proves it
    assert ca._uf.eq(a_ab, a_ba)            # absorbed proves it (same verdict)
    assert absorbed_firings < explicit_firings   # absorption pays off


class TestGoalLessConvergence:
    """The interpreted matcher converges on a goal-less full-AC saturation. The
    historical divergence (cell-doubling per round when the matcher re-derived
    un-deduped re-associations) is closed by incremental merge + e-node dedup; this
    pins it so it cannot silently regress. Bounded rounds so a regression fails
    (non-fixpoint) rather than hangs."""

    def _left_nest(self, n):
        vs = vars(" ".join(f"v{i}" for i in range(n)))
        t = vs[0]
        for i in range(1, n):
            t = t + vs[i]
        return t

    def test_full_ac_reaches_fixpoint_without_a_goal(self):
        x, y, z = vars("x y z")
        th = theory(equation(x + y, y + x, name="comm"),
                    equation((x + y) + z, x + (y + z), name="assoc"))
        c = Carrier(enrichment=MONOIDAL)
        gid = lower_theory(c, th)
        env: dict = {}
        lower(c, to_diagram(self._left_nest(4)), wire_env=env)
        # NO ``until`` goal — pure saturation must terminate at a real fixpoint.
        stats = saturate_with_theory(c, gid, max_rounds=200)
        assert stats["reached_fp"] is True          # converged, not fuel-exhausted
        assert stats["rounds"] < 200
        live = sum(1 for sh in c._store._shards.values() for k in range(sh.K)
                   if int(sh.gid[k]) not in c._store.dead_cells)
        assert live < 200          # bounded — the AC closure of 4 atoms, not exploding

    def test_deeper_ac_still_converges(self):
        x, y, z = vars("x y z")
        th = theory(equation(x + y, y + x, name="comm"),
                    equation((x + y) + z, x + (y + z), name="assoc"))
        c = Carrier(enrichment=MONOIDAL)
        gid = lower_theory(c, th)
        env: dict = {}
        lower(c, to_diagram(self._left_nest(5)), wire_env=env)
        stats = saturate_with_theory(c, gid, max_rounds=400)
        assert stats["reached_fp"] is True

