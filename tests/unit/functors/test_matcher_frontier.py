"""Matcher correctness frontier — regression repros.

Each test states a true goal the engine once failed to prove and now proves; it
guards against the failure returning. Controls check the machinery each repro
relies on.

These are coarity-1 term-tracer corpora ported from the egg/egglog/Metatheory.jl
algebra cases (ring, group).
"""
from __future__ import annotations

from ehyp.core import MONOIDAL
from ehyp.rewrite import equation, theory, vars, term
from ehyp.rewrite._trace import to_diagram
from tests._harness import prove


def _prove(lhs, rhs, th, *, fuel=64):
    return prove(to_diagram(lhs), to_diagram(rhs), th,
                 doctrine=MONOIDAL, fuel=fuel, proofs=False)


# ─── sanity controls (must already PASS — guard the repros below) ──────────

def test_control_repeated_var_idempotence_fires():
    """``a+a == a`` fires (provenance goal-keying) — the control
    that the repeated-variable machinery works at all."""
    x, a = vars("x a")
    t = theory(equation(x + x, x, name="idem"))
    assert _prove(a + a, a, t).verdict is True


def test_ring_distributivity_and_foil_prove():
    """The egg/egglog RING corpus proves end-to-end (via goal
    provenance-keying — the old failure was the repeated ``a`` in the RHS being split
    into two wires). Distributivity reorder AND the full FOIL close."""
    x, y, z, a, b, c, d = vars("x y z a b c d")
    ring = theory(
        equation(x * (y + z), (x * y) + (x * z), name="distrib"),
        equation(x * y, y * x, name="times_comm"),
        equation(x + y, y + x, name="plus_comm"),
        equation((x + y) + z, x + (y + z), name="plus_assoc"),
        equation((x * y) * z, x * (y * z), name="times_assoc"),
    )
    assert _prove(a * (b + c), (c * a) + (a * b), ring).verdict is True
    assert _prove((a + b) * (c + d),
                  ((a * c) + (b * c)) + ((a * d) + (b * d)), ring).verdict is True


def test_control_group_left_inverse_fires():
    """``i(a)*a == e`` fires (the left-inverse axiom on its own instance)."""
    x, a = vars("x a")
    t = theory(equation(term("i", x) * x, term("e"), name="inv_l"))
    assert _prove(term("i", a) * a, term("e"), t).verdict is True


# ─── fixed regressions ──────────────────────────────────────────────────────

def test_group_inverse_chain_proves():
    """The group-theory inverse chains prove.
    Root cause: a WRITE-derived ``e`` was hashcons-aliased to the rule's PROGRAM
    ``e`` cell, which the matcher excludes, so ``id_l: e*x→x`` never saw a producer.
    Excluding PROGRAM cells from ``_find_cell`` makes derived terms DATUMS.

    * LEFT-nested ``(i(a)*a)*b == b`` (inv_l then id_l).
    * RIGHT-nested ``i(a)*(a*b) == b`` with assoc in the correct (backward)
      direction (the old forward-only theory was mis-specified: a
      directed rewrite ``(x*y)*z→x*(y*z)`` cannot fire on a right-nested term).
      NB: small fuel — assoc saturation diverges at higher fuel."""
    x, y, z, a, b = vars("x y z a b")
    id_inv = theory(
        equation(term("e") * x, x, name="id_l"),
        equation(term("i", x) * x, term("e"), name="inv_l"),
    )
    assert _prove((term("i", a) * a) * b, b, id_inv, fuel=64).verdict is True

    grp_bwd = theory(
        equation(x * (y * z), (x * y) * z, name="assoc_bwd"),
        equation(term("e") * x, x, name="id_l"),
        equation(term("i", x) * x, term("e"), name="inv_l"),
    )
    assert _prove(term("i", a) * (a * b), b, grp_bwd, fuel=8).verdict is True


def test_assoc_group_proof_short_circuits_at_high_fuel():
    """A prover stops the moment the goal holds. ``i(a)*(a*b)==b``
    over an associativity theory closes early, but full saturation of an assoc/AC
    theory takes many more rounds. The goal-directed
    short-circuit (``Carrier.saturate(until=…)``) makes the PROOF terminate well
    inside the fuel even when full saturation would diverge: at ``fuel=40`` the run
    proves and stops at ``rounds ≪ 40`` (without the short-circuit it timed out by
    ~fuel 16)."""
    x, y, z, a, b = vars("x y z a b")
    grp_bwd = theory(
        equation(x * (y * z), (x * y) * z, name="assoc_bwd"),
        equation(term("e") * x, x, name="id_l"),
        equation(term("i", x) * x, term("e"), name="inv_l"),
    )
    out = _prove(term("i", a) * (a * b), b, grp_bwd, fuel=40)
    assert out.verdict is True and out.rounds < 40   # short-circuited, did not diverge


def test_spider_fusion_across_fired_gap_proves():
    """``f;f→id`` fires BETWEEN two spider chains; the
    canonizer must re-run AFTER the firing (it connected the regions) and fusion must
    not double-count legs when a component holds both originals and a prior fusion, so
    ``(S(3,1)⊗S(2,1));S(2,1);f;f;S(1,5)`` fuses to ``S(5,5)``. Three coupled fixes:
    (1) ``Carrier.saturate`` re-runs ``_run_canonizers`` after each firing round;
    (2) ``fuse_spiders`` excludes fusion-DERIVED cells (``store.fused_cells``) as
    re-fusion inputs (else S(5,1)+its originals ⇒ a spurious S(10,5)); (3) it skips a
    fully-closed (empty-boundary) component instead of interning a degenerate
    ``S(0,0)`` (a loop the firing created)."""
    import discopy.frobenius as frob

    from ehyp.core import FROBENIUS
    from ehyp.rewrite import bind
    R2 = bind(frob)
    tX = frob.Ty("X")
    f = frob.Box("f", tX, tX)
    f_invol = theory(R2.rule(f >> f, frob.Id(tX), name="f_invol"))
    slhs = ((frob.Spider(3, 1, tX) @ frob.Spider(2, 1, tX))
            >> frob.Spider(2, 1, tX) >> f >> f >> frob.Spider(1, 5, tX))
    out = prove(slhs, frob.Spider(5, 5, tX), f_invol,
                doctrine=FROBENIUS, fuel=32, proofs=False)
    assert out.verdict is True


def test_two_distinct_fixed_phases_on_one_shard_matched_soundly():
    """A rule whose LHS mentions the SAME op+arity at TWO
    distinct fixed phases — ``Z(¼);Z(½) → Z(¾)`` — is matched SOUNDLY. The interpreted
    bottom-up matcher filters EACH conjunct by its own phase (the ``Z(¼)`` conjunct
    matches only ¼ cells, the ``Z(½)`` conjunct only ½ cells), so it proves the real
    law: it proves ``Z(¼);Z(½) = Z(¾)`` and does not collapse the distinct phases."""
    import discopy.quantum.zx as zx
    from fractions import Fraction

    from ehyp.core import Carrier, ZX_EXPLICIT
    from ehyp.functors import lower_theory, saturate_with_theory
    from ehyp.functors.diagram_carrier import lower
    from ehyp.rewrite import bind

    R = bind(zx)
    rule = R.equation(zx.Z(1, 1, Fraction(1, 4)) >> zx.Z(1, 1, Fraction(1, 2)),
                      zx.Z(1, 1, Fraction(3, 4)), name="twophase")
    c = Carrier(enrichment=ZX_EXPLICIT)
    gid = lower_theory(c, R.theory(rule))
    env: dict = {}
    L = int(lower(c, zx.Z(1, 1, Fraction(1, 4)) >> zx.Z(1, 1, Fraction(1, 2)),
                  wire_env=env)[0])
    Rroot = int(lower(c, zx.Z(1, 1, Fraction(3, 4)), wire_env=env)[0])
    # A standalone ½ spider — the negative control (it must NOT be proven equal to ¾).
    half = int(lower(c, zx.Z(1, 1, Fraction(1, 2)), wire_env={})[0])
    saturate_with_theory(c, gid, max_rounds=8)
    assert c._uf.eq(L, Rroot)                    # the two-phase law proves (sound + capable)
    assert not c._uf.eq(half, Rroot)             # ½ ≠ ¾ — no unsound phase collapse
