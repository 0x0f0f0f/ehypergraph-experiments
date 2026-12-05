"""Unit tests — operators (not colours) + phase as a rational-mod-2 analysis value.

Covers operators and phases at the core level (no discopy): a spider is a first-class
*named* operator whose fusability is *declared* by the enrichment (``SpiderFusion.operators``,
arbitrary names — not just Z/X), and its phase is a per-cell analysis value (a rational
`Fraction` in π-units mod 2) combined by the fusion canonizer's own ``+`` — the "data
analysis variable" mechanism (egg/egglog: a primitive value + a rewrite, NOT a lattice
`Analysis::merge`, since sum-mod-2 is a group).
"""
from __future__ import annotations

from fractions import Fraction as F

from ehyp.core._canonizer import (
    SpiderFusion, _operator_op_ids, _same_op_components, fuse_spiders,
)
from ehyp.core._store import SoAStore
from ehyp.functors._phase import Phase


def test_same_op_components_sigma_gates_colour_boundary():
    """σ-colour: with a colourless spider op (all cells share ``ops[i]``), the
    composition-edge index keyed by ``(root, σ)`` fuses only SAME-σ (same-colour)
    neighbours. Three colourless spiders on a chain w0→w1→w2: the w0→w1 join is plain
    (σ0=σ0, same colour ⇒ link) but w1→w2 crosses an H (producer σ0, consumer σ1 ⇒ NO
    link). So {0,1} fuse and {2} stays separate — colour rides the sign, not the op."""
    ops = ["spider", "spider", "spider"]         # ALL colourless — op cannot distinguish
    #        cell0        cell1         cell2
    srcs = [[0],         [1],          [1]]        # cell1,cell2 both consume root wire 1
    tgts = [[1],         [2],          [3]]
    # σ to the shared root: cell0 produces wire1 at σ0; cell1 consumes wire1 at σ0 (plain,
    # SAME colour); cell2 consumes wire1 at σ1 (an H sits on its leg — DIFFERENT colour).
    src_sig = [[0],      [0],          [1]]
    tgt_sig = [[0],      [0],          [0]]
    comps = _same_op_components(ops, srcs, tgts, src_sig=src_sig, tgt_sig=tgt_sig)
    comp_sets = sorted(sorted(c) for c in comps)
    assert comp_sets == [[0, 1], [2]]            # σ0 chain fuses; σ1 (H) boundary blocks
    # σ-BLIND (no sig) would wrongly fuse all three on the shared root wire 1:
    blind = _same_op_components(ops, srcs, tgts)
    assert sorted(sorted(c) for c in blind) == [[0, 1, 2]]


def _line(store, operator, phases):
    """Intern a chain of same-operator spiders ``w0 -[p0]-> w1 -[p1]-> … `` and return
    the boundary wires (first in, last out)."""
    wires = [store._uf.fresh()]
    for p in phases:
        w_out = store._uf.fresh()
        store.intern(1, ("spider", operator), [wires[-1]], [w_out],
                     value=(None if p is None else Phase.from_turns(p)))
        wires.append(w_out)
    return wires[0], wires[-1]


def _fused_value(store, operator):
    """The summed phase of the fused spider for ``operator``. Egg-term fusion:
    fusion interns ONE merged cell — the rule RHS ``Z(a);Z(b) → Z(a+b)`` — marked in
    ``store.fused_cells``, carrying the summed phase on its analysis value ``_val`` (the egg
    e-class analysis datum). Find the live merged cell for ``operator`` and return its value
    (``None`` for an all-phaseless Frobenius web)."""
    for shape in store._shards.values():
        if store.symbols.lookup(shape.op_id) != ("spider", operator):
            continue
        for k in range(shape.K):
            g = int(shape.gid[k])
            if g in store.fused_cells and g not in store.dead_cells:
                return store.value_of(int(shape.val[k]))
    return "NO-FUSED-CELL"


# ─── Part A: operators are arbitrary NAMED, declared by the enrichment ───────


def test_operator_is_arbitrary_named_and_fuses_when_declared():
    """A custom operator ``WhiteSpider`` — NOT Z/X — fuses when the enrichment declares
    it. "colour is a bit" is too narrow: an operator is any name."""
    store = SoAStore()
    _line(store, "WhiteSpider", [F(1, 4), F(1, 8)])
    op_map = _operator_op_ids(store, ("WhiteSpider",))
    assert len(op_map) == 1
    assert fuse_spiders(store, op_map) == 1
    # 1/4 + 1/8 turns fused → 3/8 turns (= 3/4 π).
    assert _fused_value(store, "WhiteSpider") == Phase.from_turns(F(3, 8))


def test_undeclared_operator_does_not_fuse():
    """An operator the enrichment does NOT declare is inert — no magic prefix makes a
    ``("spider", …)`` symbol fuse. The declaration is the gate."""
    store = SoAStore()
    _line(store, "BlackSpider", [F(1, 4), F(1, 8)])
    op_map = _operator_op_ids(store, ("WhiteSpider",))    # BlackSpider NOT declared
    assert op_map == {}
    assert fuse_spiders(store, op_map) == 0


def test_distinct_operators_do_not_cross_fuse():
    """Two DIFFERENT operators sharing a wire do NOT fuse into one (Z≠X); each declared
    operator fuses only with itself."""
    store = SoAStore()
    a = store._uf.fresh()
    b = store._uf.fresh()
    c = store._uf.fresh()
    store.intern(1, ("spider", "Z"), [a], [b], value=Phase.from_turns(F(1, 4)))
    store.intern(1, ("spider", "X"), [b], [c], value=Phase.from_turns(F(1, 4)))
    op_map = _operator_op_ids(store, ("Z", "X"))
    # Both operators present, but the Z→X composition edge is cross-operator ⇒ no fusion.
    assert fuse_spiders(store, op_map) == 0


def test_spiderfusion_declares_its_operators_like_acflatten():
    """``SpiderFusion(operators=…)`` carries its operator set (the ``SpiderFusion.operators``
    pattern) — the enrichment MARKS which operators fuse, resolved to op_ids."""
    store = SoAStore()
    _line(store, "Z", [F(1, 2)])
    rung = SpiderFusion(operators=("Z", "X"))
    assert rung.ac_op_ids(store) == frozenset(_operator_op_ids(store, ("Z", "X")).keys())


# ─── Part B: phase is a rational value, mod 2, exact ─────────────────────────


def test_phase_is_exact_rational_where_float_fails():
    """The classic float trap ``0.1 + 0.2 ≠ 0.3`` — exact with rational phases:
    ``1/10 + 1/5 = 3/10`` turns, no float dust (pyzx also uses `Fraction`)."""
    got = Phase.from_turns(F(1, 10)) + Phase.from_turns(F(1, 5))
    assert got.turns == F(3, 10)


def test_phase_reduces_mod_2_pi_units():
    """Phase is π-units mod 2 (pyzx convention): ``3/2·π + 3/2·π = 3·π ≡ 1·π`` (a full
    turn wraps). ``__bool__`` is False iff the phase is zero (the ``S(1,1)=id`` law)."""
    p = Phase.from_turns(F(3, 4))                # 3/2 π
    assert p.value == F(3, 2)
    assert (p + p).value == F(1)                 # 3 mod 2
    assert bool(Phase(F(0))) is False and bool(Phase(F(2))) is False
    assert bool(Phase(F(1))) is True


def test_fusion_sums_rational_phases_mod_2():
    """Spider fusion binds each spider's phase VALUE and sums mod 2 — the parametric
    ``Z(α);Z(β);Z(γ) → Z(α+β+γ)`` data-analysis rule, exact: ¾+¾+¾ turns = 9/4 ≡ ¼."""
    store = SoAStore()
    _line(store, "Z", [F(3, 4), F(3, 4), F(3, 4)])
    fuse_spiders(store, _operator_op_ids(store, ("Z",)))
    # 9/4 turns mod 1 = 1/4 turns.
    assert _fused_value(store, "Z") == Phase.from_turns(F(1, 4))


def test_phaseless_frobenius_stays_none():
    """A phaseless Frobenius ``Spider`` (``phase is None``) carries NO analysis value —
    ``_val`` = ⊥ = 0 — so it never churns the value table."""
    store = SoAStore()
    a, out = _line(store, "Spider", [None, None])
    fuse_spiders(store, _operator_op_ids(store, ("Spider",)))
    assert _fused_value(store, "Spider") is None


def test_same_boundary_distinct_phase_are_distinct_cells():
    """``Z(a→b, ¼)`` and ``Z(a→b, ½)`` share op + boundary but the analysis value keeps
    them distinct cells (hashcons + congruence are value-aware) — else a phase would be
    silently lost."""
    store = SoAStore()
    a = store._uf.fresh()
    b = store._uf.fresh()
    g1 = store.intern(1, ("spider", "Z"), [a], [b], value=Phase.from_turns(F(1, 4)))
    g2 = store.intern(1, ("spider", "Z"), [a], [b], value=Phase.from_turns(F(1, 2)))
    assert g1 != g2                              # NOT hashcons-collapsed
    g1b = store.intern(1, ("spider", "Z"), [a], [b], value=Phase.from_turns(F(1, 4)))
    assert g1b == g1                             # same value ⇒ same cell (idempotent)
