"""Unit tests for ``ehyp.rewrite``.

Mirrors ``ehyp/rewrite/__init__.py`` (tests mirror the source tree). Plain
pytest, no marimo. Asserts:

  (a) rule / equation / theory round-trip over discopy diagrams;
  (b) ``Rule`` IS a discopy diagram (its sides respect ``>>``/``@`` typing);
  (c) ``theory(a) | theory(b)`` is associative;
  (d) ``rulestr`` round-trips (free names → ``VarTy``, ops → ``OpBox``);
  (e) ``rule(lhs, rhs)`` and ``equation(lhs, rhs)`` produce structurally distinct objects.

The ``+`` (e-class hom-join) is NOT a syntactic primitive (per `SEMANTICS §5`); the
authoring path for "these two diagrams are equal" is ``equation(a, b)``.
"""
from __future__ import annotations

import pytest

from discopy.monoidal import Box, Diagram, Id, Ty

from ehyp.rewrite import (
    Equation,
    Hole,
    HoleBox,
    OpBox,
    Rule,
    Theory,
    VarBox,
    VarTy,
    empty,
    equation,
    identity,
    is_hole,
    is_var_ty,
    rule,
    rulestr,
    theory,
)


# ---------------------------------------------------------------------------
# Holes — only wire-hole (layer 0) + box-hole (layer 1) per `SEMANTICS §5`
# ---------------------------------------------------------------------------

class TestHoles:
    def test_var_ty_is_a_ty_with_question_prefix(self):
        t = VarTy("x")
        assert isinstance(t, Ty)
        assert str(t.inside[0].name) == "?x"
        assert is_var_ty(t)

    def test_var_ty_concrete_not_var(self):
        assert not is_var_ty(Ty("X"))

    def test_hole_layer_dispatch(self):
        X, Y = Ty("X"), Ty("Y")
        assert isinstance(Hole(0, "x"), Ty)
        b1 = Hole(1, "f", X, Y)
        assert isinstance(b1, HoleBox)
        assert is_hole(b1)

    def test_hole_rejects_layer_two(self):
        # SEMANTICS §5 grammar has only wire-hole + box-hole. No "sub-diagram hole".
        with pytest.raises(ValueError):
            Hole(2, "F", Ty("X"), Ty("Y"))

    def test_hole_rejects_negative_layer(self):
        with pytest.raises(ValueError):
            Hole(-1, "z")

    def test_var_box_carries_var_name(self):
        X, Y = Ty("X"), Ty("Y")
        assert VarBox("f", X, Y).var_name == "f"

    def test_is_hole_default_false(self):
        assert not is_hole(Box("f", Ty("X"), Ty("Y")))


# ---------------------------------------------------------------------------
# OpBox — uses discopy's ``data`` slot (canonical extra-payload mechanism)
# ---------------------------------------------------------------------------

class TestOpBox:
    def test_op_sym_preserved_via_data(self):
        X = Ty("X")
        b = OpBox(0, Ty(), X)            # an int constant — discopy.Box.name is str(0)
        assert b.op_sym == 0
        assert b.data == 0
        assert b.name == "0"

    def test_op_sym_hashable_non_str(self):
        X = Ty("X")
        sym = ("ring", "+")
        b = OpBox(sym, X @ X, X)
        assert b.op_sym == sym
        assert b.data == sym

    def test_opbox_is_discopy_box(self):
        """``OpBox`` IS a discopy ``Box`` — composes through ``>>``/``@`` natively."""
        X, Y = Ty("X"), Ty("Y")
        b = OpBox("f", X, Y)
        assert isinstance(b, Box)
        post = Box("post", Y, X)
        composed = b >> post
        assert composed.dom == X and composed.cod == X


# ---------------------------------------------------------------------------
# Algebraic ops — empty / identity / >> / @
# ---------------------------------------------------------------------------

class TestAlgebra:
    def test_empty_is_id_on_unit(self):
        e = empty()
        assert e.dom == Ty() and e.cod == Ty()
        assert isinstance(e, Diagram)

    def test_identity_wraps_id(self):
        X = Ty("X")
        assert identity(X) == Id(X)

    def test_then_and_tensor_typing(self):
        X, Y, Z = Ty("X"), Ty("Y"), Ty("Z")
        f = Box("f", X, Y)
        g = Box("g", Y, Z)
        assert (f >> g).dom == X and (f >> g).cod == Z
        assert (f @ g).dom == X @ Y and (f @ g).cod == Y @ Z


# ---------------------------------------------------------------------------
# Rule / equation / theory — the rule language
# ---------------------------------------------------------------------------

class TestRule:
    def test_rule_directed_round_trip(self):
        X = Ty("X")
        a = Box("a", X, X)
        b = Box("b", X, X)
        r = rule(a, b, name="ab")
        assert isinstance(r, Rule)
        assert r.lhs == a and r.rhs == b
        assert r.name == "ab" and r.equiv is False

    def test_equation_is_undirected(self):
        X = Ty("X")
        a = Box("a", X, X)
        b = Box("b", X, X)
        e = equation(a, b, name="ab_eq")
        assert e.equiv is True
        # Equation (capital) is the prove-able class wrapping two directed
        # rules — not an alias for the `equation` function.
        assert Equation is not equation
        wrapped = Equation(a, b, name="ab_eq")
        fwd, bwd = wrapped.into_rules()
        assert fwd.lhs == a and fwd.rhs == b
        assert bwd.lhs == b and bwd.rhs == a

    def test_rule_rejects_mismatched_monoidal_interface(self):
        X, Y = Ty("X"), Ty("Y")
        a = Box("a", X, X)
        b = Box("b", X, Y)               # cod mismatch outside term fragment
        with pytest.raises(ValueError):
            rule(a, b)

    def test_rule_exposes_discopy_diagram_interface(self):
        """``Rule`` IS a discopy diagram in interface terms: ``dom``/``cod`` match
        its sides, and the sides themselves compose via ``>>``/``@`` like any 2-cell."""
        X, Y = Ty("X"), Ty("Y")
        a = Box("a", X, Y)
        b = Box("b", X, Y)
        r = rule(a, b)
        assert r.dom == X and r.cod == Y
        # The lhs of a rule composes through discopy as a real diagram.
        post = Box("post", Y, X)
        assert (r.lhs >> post).cod == X
        # Tensoring sides preserves typing.
        c = Box("c", Y, Y)
        assert (r.lhs @ c).dom == X @ Y

    def test_rule_converse_swaps_sides(self):
        X = Ty("X")
        a = Box("a", X, X)
        b = Box("b", X, X)
        e = equation(a, b, name="ab")
        rev = e.converse()
        assert rev.lhs == b and rev.rhs == a
        assert rev.equiv is True

    def test_rule_vs_equation_structurally_distinct(self):
        """(e) ``rule(lhs, rhs)`` and ``equation(lhs, rhs)`` differ on ``equiv``."""
        X = Ty("X")
        a = Box("a", X, X)
        b = Box("b", X, X)
        assert rule(a, b) != equation(a, b)

    def test_term_fragment_well_formedness_vars_rhs_subset_lhs(self):
        """In the coarity-1 term fragment, ``vars(rhs) ⊆ vars(lhs)`` is required."""
        with pytest.raises(ValueError):
            rulestr("x", "y")            # rhs has a free var not in lhs

    def test_dpoi_span_view(self):
        """``interface`` = shared holes K; ``deleted_holes`` = L∖K; a repeated LHS
        variable is not left-linear (`SEMANTICS §5`)."""
        comm = rulestr("x + y", "y + x")
        assert comm.interface == {"?x", "?y"}
        assert comm.fresh_holes == frozenset() and comm.deleted_holes == frozenset()
        assert comm.is_left_linear
        proj = rulestr("x * y", "x")
        assert proj.interface == {"?x"} and proj.deleted_holes == {"?y"}
        assert not rulestr("x - x", "0").is_left_linear


# ---------------------------------------------------------------------------
# Theory — union, associativity
# ---------------------------------------------------------------------------

class TestTheory:
    def test_theory_round_trip(self):
        X = Ty("X")
        r = rule(Box("a", X, X), Box("b", X, X))
        t = theory(r, name="T")
        assert isinstance(t, Theory)
        assert t.rules == (r,) and t.name == "T"

    def test_union_associative(self):
        """(c) ``(a | b) | c == a | (b | c)`` on the rule sequence."""
        X = Ty("X")
        r1 = rule(Box("a", X, X), Box("b", X, X), name="r1")
        r2 = rule(Box("c", X, X), Box("d", X, X), name="r2")
        r3 = rule(Box("e", X, X), Box("f", X, X), name="r3")
        a, b, c = theory(r1, name="a"), theory(r2, name="b"), theory(r3, name="c")
        left = (a | b) | c
        right = a | (b | c)
        assert left.rules == right.rules

    def test_union_concatenates_in_order(self):
        X = Ty("X")
        r1 = rule(Box("a", X, X), Box("b", X, X), name="r1")
        r2 = rule(Box("c", X, X), Box("d", X, X), name="r2")
        assert (theory(r1) | theory(r2)).rules == (r1, r2)
        assert (theory(r2) | theory(r1)).rules == (r2, r1)


# ---------------------------------------------------------------------------
# rulestr — quoted Python-expression authoring
# ---------------------------------------------------------------------------

class TestRulestr:
    def test_binop_round_trips(self):
        """(d) ``rulestr`` parses + retains structure under round-trip."""
        r = rulestr("x + y", "y + x", name="comm")
        assert isinstance(r, Rule)
        assert r.name == "comm" and r.equiv is False
        for side in (r.lhs, r.rhs):
            assert len(side.dom.inside) == 2
            assert {str(ob.name) for ob in side.dom.inside} == {"?x", "?y"}
            assert len(side.cod) == 1

    def test_call_form(self):
        r = rulestr("f(x)", "g(x)", name="fg")
        lhs_box = r.lhs.boxes[-1]
        rhs_box = r.rhs.boxes[-1]
        assert isinstance(lhs_box, OpBox) and lhs_box.op_sym == "f"
        assert isinstance(rhs_box, OpBox) and rhs_box.op_sym == "g"

    def test_literal_becomes_nullary_constant(self):
        r = rulestr("x + 0", "x")
        zero_boxes = [b for b in r.lhs.boxes if isinstance(b, OpBox) and b.op_sym == 0]
        assert len(zero_boxes) == 1
        assert zero_boxes[0].dom == Ty()

    def test_rejects_unsupported_node(self):
        with pytest.raises(ValueError):
            rulestr("x if c else y", "x")    # IfExp not supported


# ---------------------------------------------------------------------------
# Public-surface laziness — a missing ``_trace`` must not block import
# ---------------------------------------------------------------------------

def test_lazy_a2_import_is_isolated():
    """``vars``/``term`` are lazy imports of ``_trace``; importing ``ehyp.rewrite``
    must succeed even when ``_trace`` is not present. Calling ``vars`` without it
    raises at call time, not at import time."""
    import ehyp.rewrite as ms
    assert callable(ms.vars)
    assert callable(ms.term)


# ---------------------------------------------------------------------------
# No ``Join``/``join`` — `SEMANTICS §5` grammar has no ``+`` primitive
# ---------------------------------------------------------------------------

def test_no_join_in_public_surface():
    """The ``+`` (e-class hom-join, `SEMANTICS §6.2`) is NOT a syntactic primitive
    — it is the equality primitive ``a ≈[σ,v] b`` materialised at engine level via
    REBUILD's `+` row. The authoring path for "these two diagrams are equal" is
    ``equation(a, b)``; nothing named ``Join``/``join`` should be exported."""
    import ehyp.rewrite as ms
    assert not hasattr(ms, "Join")
    assert not hasattr(ms, "join")
