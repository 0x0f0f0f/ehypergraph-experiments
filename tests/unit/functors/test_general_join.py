"""The general join executor — depth-≥2 rule firing.

Exercises the general-arity e-matching executor that fires arbitrary term-tree rules
(associativity and beyond) by the conjunctive-query join + hashconsed WRITE +
congruence saturation — through the one interpreted matcher (`Carrier.saturate`'s loop →
`TheoryMatcher.run`), with a goal-directed short-circuit so a divergent assoc/AC
theory still proves. There is no separate oracle; the tests check the theorem.
"""
from __future__ import annotations

from ehyp.core import MONOIDAL, Carrier
from ehyp.functors import compile_matcher, lower, lower_theory
from ehyp.rewrite import equation, theory, vars
from ehyp.rewrite._trace import to_diagram

_x, _y, _z = vars("x y z")
ASSOC = (to_diagram((_x + _y) + _z), to_diagram(_x + (_y + _z)))
COMM = (to_diagram(_x + _y), to_diagram(_y + _x))


def _run(c, eqs, L, R, *, fuel=200) -> dict:
    """Lower a theory built from raw equation diagram-pairs into ``c`` and run the
    interpreted matcher with a goal-directed short-circuit. Returns saturate stats."""
    t = theory(*[equation(le, re, name=f"r{i}") for i, (le, re) in enumerate(eqs)])
    compile_matcher(c, lower_theory(c, t))           # arms c._theory_gid
    rounds, matches, fp = c.saturate(fuel=fuel, until=lambda: c._uf.eq(L, R))
    return {"reached_fp": fp, "rounds": rounds, "matches": matches}


def _goal(lhs_expr, rhs_expr):
    c = Carrier(enrichment=MONOIDAL)
    env: dict = {}
    L = lower(c, to_diagram(lhs_expr), wire_env=env)
    R = lower(c, to_diagram(rhs_expr), wire_env=env)
    return c, int(L[0]), int(R[0])


def test_associativity_fires_depth2():
    """(a+b)+c == a+(b+c) — a depth-2 join LHS, beyond a single-cell match.
    Fires and proves."""
    a, b, cc = vars("a b cc")
    c, L, R = _goal((a + b) + cc, a + (b + cc))
    st = _run(c, [ASSOC], L, R)
    assert st["reached_fp"] is True
    assert c._uf.eq(L, R)


def test_commutativity_via_general_executor():
    a, b = vars("a b")
    c, L, R = _goal(a + b, b + a)
    st = _run(c, [COMM], L, R)
    assert st["reached_fp"] is True
    assert c._uf.eq(L, R)


def test_deep_reassociation():
    """((a+b)+c)+d == a+(b+(c+d)) — needs the e-matcher to try ALL e-nodes of a
    class (the merged `(a+b)+(c+d)` cell), not just the first producer."""
    a, b, cc, d = vars("a b cc d")
    c, L, R = _goal(((a + b) + cc) + d, a + (b + (cc + d)))
    st = _run(c, [ASSOC], L, R)
    assert st["reached_fp"] is True
    assert c._uf.eq(L, R)


def test_full_ac_by_firing():
    """(a+b)+c == c+(b+a) — associativity AND commutativity, both by firing
    (the explicit mode of the two-mode ablation; cf. the AC-flatten canonizer
    which absorbs the same law)."""
    a, b, cc = vars("a b cc")
    c, L, R = _goal((a + b) + cc, cc + (b + a))
    st = _run(c, [ASSOC, COMM], L, R)
    assert st["reached_fp"] is True
    assert c._uf.eq(L, R)


def test_unrelated_terms_stay_distinct():
    """Soundness: a different-leaf goal does NOT become equal under AC firing."""
    a, b, cc, d = vars("a b cc d")
    c, L, R = _goal((a + b) + cc, a + (b + d))
    _run(c, [ASSOC, COMM], L, R)
    assert not c._uf.eq(L, R)


def test_firing_records_a_verifiable_proof():
    """With proofs ON (``h ≥ 0``), firing records an APPLY proof step per merge,
    so `Carrier.explain(L, R)` reconstructs the firing chain and `verify_proof`
    accepts it — the proofs-on arm of the standard prove-A=B skeleton."""
    from ehyp.core import Enrichment, TRIVIAL
    from ehyp.core.proof import ProofOp, verify_proof

    a, b, cc = vars("a b cc")
    c = Carrier(enrichment=Enrichment(TRIVIAL, h=0))   # proofs ON
    env: dict = {}
    L = lower(c, to_diagram((a + b) + cc), wire_env=env)
    R = lower(c, to_diagram(a + (b + cc)), wire_env=env)
    st = _run(c, [ASSOC], int(L[0]), int(R[0]))
    assert st["reached_fp"] is True
    assert c._uf.eq(int(L[0]), int(R[0]))
    assert len(c._proof_buffer) >= 1                # a step was recorded
    tree = c.explain(int(L[0]), int(R[0]))
    assert tree is not None
    assert tree.op is ProofOp.APPLY
    assert verify_proof(tree) is True               # the proof replays


def test_repeated_variable_rule_idempotence():
    """A REPEATED-variable LHS `x+x → x` fires only on `f(a,a)` (the leaf
    consistency check), proving idempotence `a+a == a` — and soundly NOT
    equating `a+b` with `a` or `b`. Repeated vars are the right substitution
    semantics, not a limitation."""
    x = vars("x")
    idem = (to_diagram(x + x), to_diagram(x))
    a, b = vars("a"), vars("b")
    # a+a == a
    c, L, R = _goal(a + a, a)
    assert _run(c, [idem], L, R)["reached_fp"] is True
    assert c._uf.eq(L, R)
    # a+b stays distinct from both a and b (idem only matches f(x,x))
    for other in (a, b):
        c2, L2, R2 = _goal(a + b, other)
        _run(c2, [idem], L2, R2)
        assert not c2._uf.eq(L2, R2)
