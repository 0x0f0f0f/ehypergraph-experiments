"""The interpreted matcher's depth reach (capability pin).

The one general matcher (`saturate_with_theory` → the walk-driven
`TheoryMatcher` + the driver WRITE) fires any-depth coarity-1 rules. These
tests pin that depth-1, depth-2, and deeper all fire.
"""
from __future__ import annotations

from ehyp.core import MONOIDAL, Carrier
from ehyp.functors import lower, lower_theory, saturate_with_theory
from ehyp.rewrite import equation, theory, vars
from ehyp.rewrite._trace import to_diagram


def _carrier_with_rule(eqn):
    c = Carrier(enrichment=MONOIDAL)
    theory_gid = lower_theory(c, theory(eqn))
    return c, theory_gid


def test_depth1_single_cell_rule_fires():
    """comm: x+y → y+x — a single-cell LHS — fires and proves a+b ≡ b+a."""
    x, y = vars("x y")
    c, theory_gid = _carrier_with_rule(equation(x + y, y + x, name="comm"))
    a, b = vars("a b")
    env: dict = {}
    out_ab = lower(c, to_diagram(a + b), wire_env=env)
    out_ba = lower(c, to_diagram(b + a), wire_env=env)
    stats = saturate_with_theory(c, theory_gid)
    assert stats["merges"] >= 1
    assert c._uf.eq(int(out_ab[0]), int(out_ba[0]))


def test_depth2_join_rule_fires_compiled():
    """assoc: (x+y)+z → x+(y+z) — a depth-2 (two-cell join) LHS — fires on the
    interpreted matcher: `(a+b)+c ≡ a+(b+c)`. The walk-driven matcher joins the d−1
    producer finds; both sides present ⇒ the WRITE finds the RHS and merges."""
    x, y, z = vars("x y z")
    c, theory_gid = _carrier_with_rule(equation((x + y) + z, x + (y + z), name="assoc"))
    a, b, cc = vars("a b cc")
    env: dict = {}
    out_l = lower(c, to_diagram((a + b) + cc), wire_env=env)
    out_r = lower(c, to_diagram(a + (b + cc)), wire_env=env)
    stats = saturate_with_theory(c, theory_gid)
    assert stats["merges"] >= 1
    assert c._uf.eq(int(out_l[0]), int(out_r[0]))


def test_deep_reassoc_derives_compiled():
    """A 4-atom reassociation `((a+b)+c)+d ≡ a+(b+(c+d))` via the BINARY assoc rule:
    the WRITE derives the intermediate sums (term-derivation) — depth-2 rule,
    deeper goal — and proves it."""
    x, y, z = vars("x y z")
    c, theory_gid = _carrier_with_rule(equation((x + y) + z, x + (y + z), name="assoc"))
    a, b, cc, dd = vars("a b cc dd")
    env: dict = {}
    out_l = lower(c, to_diagram(((a + b) + cc) + dd), wire_env=env)
    out_r = lower(c, to_diagram(a + (b + (cc + dd))), wire_env=env)
    saturate_with_theory(c, theory_gid)
    assert c._uf.eq(int(out_l[0]), int(out_r[0]))
