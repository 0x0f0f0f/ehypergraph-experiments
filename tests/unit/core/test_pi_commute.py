"""Unit tests — the ``PiCommute`` canonizer (`[vandewetering-2020-zx-calculus]` Fig 1
rule (π)): a bare STATE/EFFECT of one colour commuting through a TOTAL-ARITY-2 cell of
the OPPOSITE colour whose phase is exactly π (negate) or exactly 0 (the "(id)" branch,
unchanged) — the state/effect-degenerate (``n=0`` other legs) case needed to close van
der Wetering's own worked examples (§5.2 Pauli-pushing, §5.3 magic-state injection).

No discopy — plain ``SoAStore`` cells, mirroring ``test_operators_and_phases.py``.
"""
from __future__ import annotations

from fractions import Fraction as F

from ehyp.core._canonizer import _operator_op_ids, fuse_spiders, pi_commute
from ehyp.core._store import SoAStore
from ehyp.functors._phase import Phase


def _state(store, operator, phase, w_out):
    store.intern(1, ("spider", operator), [], [w_out], value=Phase.from_turns(phase))


def _effect(store, operator, phase, w_in):
    store.intern(1, ("spider", operator), [w_in], [], value=Phase.from_turns(phase))


def _spider11(store, operator, phase, w_in, w_out):
    store.intern(1, ("spider", operator), [w_in], [w_out], value=Phase.from_turns(phase))


def _live_bare(store, operator):
    """The single live (0,1)/(1,0) cell of ``operator``, as ``(n_in, n_out, wire, value)``."""
    out = []
    for shape in store._shards.values():
        if store.symbols.lookup(shape.op_id) != ("spider", operator):
            continue
        if shape.n_in + shape.n_out != 1:
            continue
        for k in range(shape.K):
            if int(shape.gid[k]) in store.dead_cells:
                continue
            w = int(shape.src[k][0]) if shape.n_in == 1 else int(shape.tgt[k][0])
            out.append((shape.n_in, shape.n_out, int(store._uf.canon(w)[0]),
                       store.value_of(int(shape.val[k]))))
    return out


def test_pi_commute_negates_state_through_11_pi_spider():
    """Z-state(α) -- X(π) --> commutes: Z-state(-α) on the far wire, X gone."""
    store = SoAStore()
    w0, w1 = store._uf.fresh(), store._uf.fresh()
    _state(store, "Z", F(1, 4), w0)          # T-like: phase 1/4 turn
    _spider11(store, "X", F(1, 2), w0, w1)   # X(π) — 1/2 turn = π
    op_map = _operator_op_ids(store, ("Z", "X"))
    assert pi_commute(store, ("Z", "X"), destructive=True) == 1
    live = _live_bare(store, "Z")
    assert live == [(0, 1, w1, Phase.from_turns(F(-1, 4)))]


def test_pi_commute_preserves_phase_through_11_identity_spider():
    """The (id) branch: X(π) replaced by X(0) — the state's phase passes through
    UNCHANGED (van der Wetering §5.3's a=0 case: "the grey dot can be removed
    using (id) so the phase on the white dot remains π/4")."""
    store = SoAStore()
    w0, w1 = store._uf.fresh(), store._uf.fresh()
    _state(store, "Z", F(1, 4), w0)
    _spider11(store, "X", F(0), w0, w1)      # phaseless X — the (id) branch
    pi_commute(store, ("Z", "X"), destructive=True)
    live = _live_bare(store, "Z")
    assert live == [(0, 1, w1, Phase.from_turns(F(1, 4)))]


def test_pi_commute_arity_2_0_effect_becomes_effect_on_far_wire():
    """The magic-state-injection shape: SpiderFusion has already folded a spider +
    effect into ONE arity-(2,0) cell. A bare Z-state on one of its two (both SRC)
    legs commutes: the negated cell reattaches as an EFFECT (not a state) on the
    far wire, because the far wire was itself CONSUMED by the arity-(2,0) cell."""
    store = SoAStore()
    w0, w1 = store._uf.fresh(), store._uf.fresh()
    _state(store, "Z", F(1, 4), w1)
    store.intern(1, ("spider", "X"), [w0, w1], [], value=Phase.from_turns(F(1, 2)))  # X(2,0,π)
    assert pi_commute(store, ("Z", "X"), destructive=True) == 1
    live = _live_bare(store, "Z")
    assert live == [(1, 0, w0, Phase.from_turns(F(-1, 4)))]   # now an EFFECT on w0


def test_pi_commute_arity_0_2_state_stays_state_on_far_wire():
    """The dual: a bare EFFECT commuting through an arity-(0,2) π-cell reattaches
    as a STATE (the far wire was itself PRODUCED by the (0,2) cell)."""
    store = SoAStore()
    w0, w1 = store._uf.fresh(), store._uf.fresh()
    _effect(store, "Z", F(1, 4), w1)
    store.intern(1, ("spider", "X"), [], [w0, w1], value=Phase.from_turns(F(1, 2)))  # X(0,2,π)
    assert pi_commute(store, ("Z", "X"), destructive=True) == 1
    live = _live_bare(store, "Z")
    assert live == [(0, 1, w0, Phase.from_turns(F(-1, 4)))]   # now a STATE on w0


def test_pi_commute_does_not_fire_on_non_self_inverse_phase():
    """Soundness rail: a companion phase that is neither 0 nor π (not self-inverse)
    must NOT commute — the rule only holds for those two special values."""
    store = SoAStore()
    w0, w1 = store._uf.fresh(), store._uf.fresh()
    _state(store, "Z", F(1, 4), w0)
    _spider11(store, "X", F(1, 4), w0, w1)   # X(π/2) — not self-inverse
    assert pi_commute(store, ("Z", "X"), destructive=True) == 0


def test_pi_commute_same_colour_does_not_fire():
    """A Z-state through a Z(π) (1,1) cell is same-colour — SpiderFusion's job, not
    π-commute's (the declared ``pair`` only commutes OPPOSITE colours)."""
    store = SoAStore()
    w0, w1 = store._uf.fresh(), store._uf.fresh()
    _state(store, "Z", F(1, 4), w0)
    _spider11(store, "Z", F(1, 2), w0, w1)
    assert pi_commute(store, ("Z", "X"), destructive=True) == 0


# ─── regression: a REALIZED self-loop must not be swept into a later fusion ───


def test_fuse_spiders_ignores_a_realized_self_loop_identity():
    """Found reducing van der Wetering's magic-state injection: once a
    phaseless (1,1) spider's OWN identity pass has already unioned its wire to
    itself (``src == tgt`` after canon — a fully-resolved no-op), a LATER fusion
    pass must NOT sweep it into a new component: doing so wrongly treats the
    shared wire as INTERNAL (produced AND consumed within the loop) instead of a
    genuine external leg, starving the fused cell of its real output wire.

    Shape (exactly the magic-state-injection residual): a HUB spider
    ``win --Z(α)--> (w1, w2)`` (two outputs) where ``w1`` feeds a (1,1) spider
    whose OWN identity has ALREADY been resolved (src==tgt==w1, a fully-realized
    no-op — Z18's fate after a=0), AND ``w2`` feeds a genuine same-colour EFFECT
    (the far end of a π-commute — gid944's role). Fusing the hub with BOTH must
    treat ONLY w2 as internal (consumed by the real effect) — the resolved
    self-loop must not ALSO claim w1 as internal, or the fused cell loses its one
    true external leg (``ext_out`` would wrongly be empty instead of ``[w1]``).
    """
    store = SoAStore()
    win, w1, w2 = (store._uf.fresh() for _ in range(3))
    hub = store.intern(1, ("spider", "Z"), [win], [w1, w2], value=Phase.from_turns(F(1, 4)))
    _spider11(store, "Z", F(0), w1, w1)          # w1's OWN identity already resolved (src==tgt)
    _effect(store, "Z", F(1, 8), w2)              # a genuine same-colour effect on w2
    fuse_spiders(store, _operator_op_ids(store, ("Z",)))
    # Egg-term fusion: the hub + the effect fuse into ONE merged cell (the rule RHS,
    # marked in ``store.fused_cells``) whose boundary drops the INTERNAL wire w2 (produced by the
    # hub AND consumed by the effect) and keeps w1 as a genuine external output. The realized
    # self-loop on w1 is skipped by fusion's self-loop guard, so it never makes w1 internal.
    def canon(w):
        return int(store._uf.canon(int(w))[0])
    merged = None
    for shape in store._shards.values():
        if store.symbols.lookup(shape.op_id) != ("spider", "Z"):
            continue
        for k in range(shape.K):
            g = int(shape.gid[k])
            if g in store.fused_cells and g not in store.dead_cells:
                merged = (shape, k)
    assert merged is not None, "fusion must intern a merged cell"
    mshape, mk = merged
    ext_out = [canon(w) for w in mshape.tgt[mk]]
    assert canon(w1) in ext_out, "w1 must survive as the merged cell's genuine external output"
    assert canon(w2) not in ext_out, "w2 (consumed by the effect) must be internal"
