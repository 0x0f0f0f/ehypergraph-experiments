"""Unit tests — the phase-carrying mode of the ``SnakeYank`` canonizer (formerly a
separate ``CapCupYank``, now folded into the one snake rung): a generalized,
phase-carrying ZX cap/cup snake, driven by ``yank_snakes(store, colours=("Z","X"))``.
A ``(0,2)`` STATE ("cap") of one colour and a ``(2,0)`` EFFECT ("cup") of the OPPOSITE
colour, sharing exactly one wire, straighten into two ``(1,1)`` spiders in series
(cap-colour(α) then cup-colour(β)) carrying both phases through — the case needed to
close the Bell-state/Bell-effect residual of van der Wetering §5.4 teleportation.

No discopy — plain ``SoAStore`` cells, mirroring ``test_pi_commute.py``.
"""
from __future__ import annotations

from fractions import Fraction as F

from ehyp.core._canonizer import PhasedSnake, yank_snakes
from ehyp.core._store import SoAStore
from ehyp.functors._phase import Phase


def cap_cup_yank(store, pair=("Z", "X"), *, destructive=True):
    """The former standalone engine, now the phase-carrying `PhasedSnake` geometry."""
    return yank_snakes(store, PhasedSnake(pair), destructive=destructive)


def _cap(store, operator, phase, w_out0, w_out1):
    store.intern(1, ("spider", operator), [], [w_out0, w_out1], value=Phase.from_turns(phase))


def _cup(store, operator, phase, w_in0, w_in1):
    store.intern(1, ("spider", operator), [w_in0, w_in1], [], value=Phase.from_turns(phase))


def _live_11(store, operator):
    """Every live (1,1) cell of ``operator``, as ``(src_wire, tgt_wire, value)``."""
    out = []
    for shape in store._shards.values():
        if store.symbols.lookup(shape.op_id) != ("spider", operator):
            continue
        if shape.n_in != 1 or shape.n_out != 1:
            continue
        for k in range(shape.K):
            if int(shape.gid[k]) in store.dead_cells:
                continue
            out.append((int(store._uf.canon(int(shape.src[k][0]))[0]),
                       int(store._uf.canon(int(shape.tgt[k][0]))[0]),
                       store.value_of(int(shape.val[k]))))
    return out


def test_cap_cup_yank_straightens_into_two_phase_carrying_spiders():
    """Z-cap(α) + X-cup(β) sharing one wire -> X(1,1,β) then Z(1,1,α) in series,
    reading the straightened wire cup_far ─▶ cap_far: the CUP's colour+phase sits
    adjacent to the cup's far leg, the CAP's adjacent to the cap's far leg. The two
    colours do not commute, so this order matters — the reverse order is a
    DIFFERENT linear map, not a scalar (verified against a direct tensor computation:
    ``(id⊗Z(0,2,α));(X(2,0,β)⊗id) == X(1,1,β);Z(1,1,α)`` exactly, scalar 1)."""
    store = SoAStore()
    w_shared, w_cup_far, w_cap_far = (store._uf.fresh() for _ in range(3))
    _cap(store, "Z", F(1, 4), w_shared, w_cap_far)
    _cup(store, "X", F(1, 2), w_cup_far, w_shared)
    assert cap_cup_yank(store, ("Z", "X"), destructive=True) == 1
    z_live = _live_11(store, "Z")
    x_live = _live_11(store, "X")
    assert len(z_live) == 1 and len(x_live) == 1
    (z_src, z_tgt, z_val) = z_live[0]
    (x_src, x_tgt, x_val) = x_live[0]
    assert x_src == w_cup_far                 # cup-colour spider adjacent to cup_far
    assert x_tgt == z_src                     # the fresh intermediate wire, shared
    assert z_tgt == w_cap_far                 # cap-colour spider adjacent to cap_far
    assert x_val == Phase.from_turns(F(1, 2))   # the CUP's phase, unchanged
    assert z_val == Phase.from_turns(F(1, 4))   # the CAP's phase, unchanged


def test_cap_cup_yank_dual_colour_ordering():
    """The dual: X-cap(α) + Z-cup(β) — cup-colour (Z, β) first, then cap-colour (X, α),
    reading cup_far ─▶ cap_far."""
    store = SoAStore()
    w_shared, w_cup_far, w_cap_far = (store._uf.fresh() for _ in range(3))
    _cap(store, "X", F(1, 8), w_shared, w_cap_far)
    _cup(store, "Z", F(3, 8), w_cup_far, w_shared)
    assert cap_cup_yank(store, ("Z", "X"), destructive=True) == 1
    x_live = _live_11(store, "X")
    z_live = _live_11(store, "Z")
    assert len(x_live) == 1 and len(z_live) == 1
    (x_src, x_tgt, x_val) = x_live[0]
    (z_src, z_tgt, z_val) = z_live[0]
    assert z_src == w_cup_far                 # cup-colour (Z) spider adjacent to cup_far
    assert z_tgt == x_src
    assert x_tgt == w_cap_far                 # cap-colour (X) spider adjacent to cap_far
    assert z_val == Phase.from_turns(F(3, 8))   # the CUP's phase
    assert x_val == Phase.from_turns(F(1, 8))   # the CAP's phase


def test_cap_cup_yank_zero_phase_reduces_toward_plain_snake():
    """When both phases are 0, the two new (1,1) spiders are plain identities —
    left for SpiderFusion's own identity pass to collapse (this rung itself only
    straightens; it does not special-case phase 0)."""
    store = SoAStore()
    w_shared, w_cup_far, w_cap_far = (store._uf.fresh() for _ in range(3))
    _cap(store, "Z", F(0), w_shared, w_cap_far)
    _cup(store, "X", F(0), w_cup_far, w_shared)
    assert cap_cup_yank(store, ("Z", "X"), destructive=True) == 1
    assert _live_11(store, "Z")[0][2] == Phase.from_turns(F(0))
    assert _live_11(store, "X")[0][2] == Phase.from_turns(F(0))


def test_cap_cup_yank_same_colour_does_not_fire():
    """Two Z-coloured (0,2)/(2,0) cells are SpiderFusion's job, not this rung's —
    the declared ``pair`` only yanks OPPOSITE colours."""
    store = SoAStore()
    w_shared, w_a, w_b = (store._uf.fresh() for _ in range(3))
    _cap(store, "Z", F(1, 4), w_shared, w_a)
    _cup(store, "Z", F(1, 2), w_b, w_shared)
    assert cap_cup_yank(store, ("Z", "X"), destructive=True) == 0


def test_cap_cup_yank_skips_closed_loop_scalar():
    """A cap+cup sharing BOTH wires (a closed loop, a scalar) is not a yank —
    mirrors SnakeYank's own soundness rail."""
    store = SoAStore()
    w0, w1 = store._uf.fresh(), store._uf.fresh()
    _cap(store, "Z", F(1, 4), w0, w1)
    _cup(store, "X", F(1, 2), w0, w1)
    assert cap_cup_yank(store, ("Z", "X"), destructive=True) == 0
