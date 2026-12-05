# /// script
# requires-python = ">=3.12"
# dependencies = [
#   "marimo",
#   "discopy",
#   "ehyp",
# ]
# ///
"""``ehyp.rewrite`` integration notebook.

Witnesses: ``ehyp.rewrite`` is a faithful presentation of the free monoidal
category. The rule/equation/theory surface and the coarity-1 tracer
commute with ``>>``/``@``. The notebook does not use the Carrier.
"""
from __future__ import annotations

import marimo

__generated_with = "0.23.9"
app = marimo.App(width="medium")


# ===========================================================================
# Slot 2 — module-level test_* (no marimo import)
# ===========================================================================

def test_rule_typing():
    """T1: ``rule(lhs, rhs)`` has ``dom = lhs.dom`` and ``cod = lhs.cod``."""
    from discopy.monoidal import Box, Ty
    from ehyp.rewrite import rule
    X, Y = Ty("X"), Ty("Y")
    a = Box("a", X, Y)
    b = Box("b", X, Y)
    r = rule(a, b, name="ab")
    assert r.dom == X and r.cod == Y
    return r


def test_equation_bidirectional():
    """T2: ``equation(a, b)`` is undirected (``equiv=True``) and ``converse`` swaps."""
    from discopy.monoidal import Box, Ty
    from ehyp.rewrite import equation
    X = Ty("X")
    a, b = Box("a", X, X), Box("b", X, X)
    e = equation(a, b, name="eq")
    rev = e.converse()
    assert e.equiv is True and rev.equiv is True
    assert rev.lhs == b and rev.rhs == a
    return e, rev


def test_theory_union_associative():
    """T3: ``(a | b) | c == a | (b | c)`` on the rule sequence."""
    from discopy.monoidal import Box, Ty
    from ehyp.rewrite import rule, theory
    X = Ty("X")
    r1 = rule(Box("a", X, X), Box("b", X, X), name="r1")
    r2 = rule(Box("c", X, X), Box("d", X, X), name="r2")
    r3 = rule(Box("e", X, X), Box("f", X, X), name="r3")
    a, b, c = theory(r1), theory(r2), theory(r3)
    left = (a | b) | c
    right = a | (b | c)
    assert left.rules == right.rules
    return left, right


def test_repeated_var_two_feet():
    """T4: ``vars("x"); x @ x`` produces two boundary feet (the monogamous fan-out —
    the Cartesian/coarity-1 collapse)."""
    from ehyp.rewrite import vars
    from ehyp.rewrite._trace import to_diagram
    x = vars("x")
    d = to_diagram(x @ x)
    assert [str(o.name) for o in d.dom.inside] == ["?x", "?x"]
    return d


def test_order_preserved():
    """T5: ``term(x + y)`` and ``term(y + x)`` differ as diagrams (no implicit AC)."""
    from ehyp.rewrite import vars
    from ehyp.rewrite._trace import to_diagram
    x, y = vars("x y")
    d_xy = to_diagram(x + y)
    d_yx = to_diagram(y + x)
    assert d_xy != d_yx
    return d_xy, d_yx


def test_tracer_round_trip():
    """T6: ``vars("x y"); rule(x+y, y+x)`` equals the hand-built coarity-1
    diagram constructed via ``OpBox`` directly."""
    from discopy.monoidal import Id, Ty
    from ehyp.rewrite import OpBox, VarTy, rule, vars
    x, y = vars("x y")
    r = rule(x + y, y + x)
    hand_lhs = (Id(VarTy("x")) @ Id(VarTy("y"))) >> OpBox(
        "+", VarTy("x") @ VarTy("y"), Ty("·"),
    )
    assert r.lhs == hand_lhs
    return r


# ===========================================================================
# Slots 3–7 — marimo cells
# ===========================================================================

@app.cell
def _():
    import marimo as mo
    return (mo,)


@app.cell
def _intro(mo):
    intro = mo.md(r"""
    # ``ehyp.rewrite`` is a faithful presentation of the free monoidal category

    **Theorem suite for the rule/equation/theory surface + the coarity-1
    tracer.**

    - ``rule(lhs, rhs)`` builds a directed 2-cell ``L ⤳ R``;
    - ``equation(lhs, rhs)`` is its undirected partner ``L ≅ R``;
    - ``theory(*rules)`` collects rules; ``|`` is associative whole-graph union;
    - ``vars`` / ``term`` produce coarity-1 diagrams that commute with
      ``>>``/``@``;
    - **fan-out is monogamous**: a repeated variable becomes a repeated boundary
      foot (the Cartesian/coarity-1 collapse).
    """)
    return (intro,)


@app.cell
def _setup():
    from ehyp.rewrite import (
        Id, OpBox, Ty, VarTy, equation, rule, rulestr, theory, vars,
    )
    from ehyp.rewrite._trace import to_diagram
    return (
        Id, OpBox, Ty, VarTy, equation, rule, rulestr, theory, to_diagram, vars,
    )


@app.cell
def _draw(mo):
    # discopy can draw a Diagram but Theory is a list of Rules, so there is no
    # theory figure; the per-theorem cells below show the individual diagrams.
    draw_placeholder = mo.md("_(no theory figure: a Theory is a list of rules)_")
    return (draw_placeholder,)


@app.cell
def _starting(VarTy):
    A, B, X, Y = VarTy("A"), VarTy("B"), VarTy("X"), VarTy("Y")
    return (A, B, X, Y)


@app.cell
def _t1_doc(mo):
    t1_doc = mo.md(r"""
    ## T1 — ``rule(lhs, rhs)`` has the right ``dom``/``cod``
    """)
    return (t1_doc,)


@app.cell
def _t1_ing():
    # Ingredients: from test_rule_typing
    t1_expect = "X → Y"
    return (t1_expect,)


@app.cell
def _t1_display(mo):
    t1_rule = test_rule_typing()
    t1_disp = mo.md(f"**Verdict:** OK · ``dom={t1_rule.dom}`` · ``cod={t1_rule.cod}``")
    return (t1_disp,)


@app.cell
def _t2_doc(mo):
    t2_doc = mo.md(r"""
    ## T2 — ``equation`` is undirected (``equiv=True``); ``converse`` swaps sides
    """)
    return (t2_doc,)


@app.cell
def _t2_display(mo):
    e, rev = test_equation_bidirectional()
    t2_disp = mo.md(
        f"**Verdict:** OK · ``e.equiv={e.equiv}`` · ``rev.equiv={rev.equiv}``"
    )
    return (t2_disp,)


@app.cell
def _t3_doc(mo):
    t3_doc = mo.md(r"""
    ## T3 — Theory union is associative: ``(a | b) | c == a | (b | c)``
    """)
    return (t3_doc,)


@app.cell
def _t3_display(mo):
    left, right = test_theory_union_associative()
    t3_disp = mo.md(f"**Verdict:** OK · ``len(rules)={len(left.rules)}``")
    return (t3_disp,)


@app.cell
def _t4_doc(mo):
    t4_doc = mo.md(r"""
    ## T4 — Repeated var → two boundary feet (monogamous fan-out)

    The Cartesian/coarity-1 collapse is presented as repeated VarTy feet rather
    than a Copy box.
    """)
    return (t4_doc,)


@app.cell
def _t4_display(mo):
    d = test_repeated_var_two_feet()
    t4_disp = mo.md(f"**Verdict:** OK · ``dom={d.dom}``")
    return (t4_disp,)


@app.cell
def _t5_doc(mo):
    t5_doc = mo.md(r"""
    ## T5 — Author order is preserved: ``x + y`` and ``y + x`` are distinct diagrams
    """)
    return (t5_doc,)


@app.cell
def _t5_display(mo):
    d_xy, d_yx = test_order_preserved()
    t5_disp = mo.md(
        f"**Verdict:** OK · ``dom(x+y)={d_xy.dom}`` ≠ ``dom(y+x)={d_yx.dom}``"
    )
    return (t5_disp,)


@app.cell
def _t6_doc(mo):
    t6_doc = mo.md(r"""
    ## T6 — Round-trip: traced ``x+y`` equals hand-built ``(Id @ Id) >> OpBox("+", …)``
    """)
    return (t6_doc,)


@app.cell
def _t6_display(mo):
    t6_rule = test_tracer_round_trip()
    t6_disp = mo.md(f"**Verdict:** OK · ``r.lhs.cod={t6_rule.lhs.cod}``")
    return (t6_disp,)


if __name__ == "__main__":
    app.run()
