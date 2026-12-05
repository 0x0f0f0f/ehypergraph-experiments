"""Unit tests for ``ehyp.rewrite._trace``.

Mirrors ``ehyp/rewrite/_trace.py`` (tests mirror the source tree). Plain
pytest, no marimo. Asserts:

  (a) ``vars("x y"); rule(x+y, y+x)`` yields a coarity-1 diagram structurally equal
      to the hand-built ``(Id(?x) @ Id(?y)) >> OpBox("+", ?x@?y, ·)``;
  (b) ``vars("x"); x @ x`` produces two boundary feet (monogamous fan-out — the
      Cartesian/coarity-1 collapse);
  (c) ``term(x)`` is idempotent (Var → Diagram → same Diagram);
  (d) ``vars("x"); x >> x`` is a well-typed coarity-1 diagram (``?x → ?x``);
  (e) Trace order matches author order (the diagrammatic LTR convention).
"""
from __future__ import annotations

import pytest

from discopy.monoidal import Diagram, Id, Ty

from ehyp.rewrite import OpBox, VarTy, rule, equation
from ehyp.rewrite._trace import Var, term, to_diagram, vars


_SORT = Ty("·")   # mirror of the tracer's default coarity-1 output sort


# ---------------------------------------------------------------------------
# vars() — parsing + handle shape
# ---------------------------------------------------------------------------

class TestVars:
    def test_split_on_whitespace(self):
        x, y, z = vars("x y z")
        assert {x.dom.inside[0].name, y.dom.inside[0].name, z.dom.inside[0].name} == {"?x", "?y", "?z"}

    def test_positional_names(self):
        x, y = vars("x", "y")
        assert x.dom == VarTy("x")
        assert y.dom == VarTy("y")

    def test_single_name_returns_var_not_tuple(self):
        v = vars("x")
        assert isinstance(v, Var)
        assert v.dom == VarTy("x")

    def test_empty_raises(self):
        with pytest.raises(ValueError):
            vars()

    def test_leaf_var_is_identity_wire(self):
        x = vars("x")
        d = to_diagram(x)
        # An identity has no boxes and equal dom/cod.
        assert d.dom == d.cod == VarTy("x")


# ---------------------------------------------------------------------------
# Binary/unary tracing — diagrams have the right shape
# ---------------------------------------------------------------------------

class TestBinop:
    def test_add_matches_hand_built(self):
        """(a) ``x + y`` equals the hand-built ``(Id @ Id) >> OpBox("+", ?x@?y, ·)``."""
        x, y = vars("x y")
        traced = to_diagram(x + y)
        hand = (Id(VarTy("x")) @ Id(VarTy("y"))) >> OpBox("+", VarTy("x") @ VarTy("y"), _SORT)
        assert traced == hand

    def test_swap_argument_order(self):
        """(e) author order is preserved — ``y + x`` differs from ``x + y``."""
        x, y = vars("x y")
        assert to_diagram(x + y) != to_diagram(y + x)
        # The boundary order is the author order.
        assert [str(o.name) for o in to_diagram(y + x).dom.inside] == ["?y", "?x"]

    def test_nested_binop_shape(self):
        x, y, z = vars("x y z")
        d = to_diagram(x + (y * z))
        # Outer head is `+`; the rhs subdiagram is `(y@z) >> OpBox("*", …)`.
        outer = d.boxes[-1]
        assert isinstance(outer, OpBox) and outer.op_sym == "+"
        # There is exactly one `*` box.
        stars = [b for b in d.boxes if isinstance(b, OpBox) and b.op_sym == "*"]
        assert len(stars) == 1

    def test_unary_neg(self):
        x = vars("x")
        d = to_diagram(-x)
        assert isinstance(d.boxes[-1], OpBox) and d.boxes[-1].op_sym == "neg"


# ---------------------------------------------------------------------------
# Tensor / fan-out — the monogamous coarity-1 encoding
# ---------------------------------------------------------------------------

class TestTensor:
    def test_repeated_var_two_feet(self):
        """(b) ``x @ x`` produces two boundary feet (fan-out, no Copy box)."""
        x = vars("x")
        d = to_diagram(x @ x)
        assert [str(o.name) for o in d.dom.inside] == ["?x", "?x"]
        assert len(d.dom.inside) == 2

    def test_tensor_of_distinct_vars(self):
        x, y = vars("x y")
        d = to_diagram(x @ y)
        assert [str(o.name) for o in d.dom.inside] == ["?x", "?y"]


# ---------------------------------------------------------------------------
# Sequential composition (>>) — well-typed coarity-1
# ---------------------------------------------------------------------------

class TestThen:
    def test_x_then_x_well_typed(self):
        """(d) ``x >> x`` is a well-typed coarity-1 diagram ``?x → ?x``."""
        x = vars("x")
        d = to_diagram(x >> x)
        assert d.dom == VarTy("x")
        assert d.cod == VarTy("x")

    def test_then_type_mismatch_raises(self):
        """discopy enforces ``a.cod == b.dom`` on ``>>``."""
        x, y = vars("x y")
        with pytest.raises(Exception):
            _ = x >> y     # ?x cod -> ?y dom mismatch


# ---------------------------------------------------------------------------
# term() — idempotence + application
# ---------------------------------------------------------------------------

class TestTerm:
    def test_term_idempotent_on_var(self):
        """(c) ``term(x)`` returns the underlying Diagram of the Var."""
        x = vars("x")
        d1 = term(x)
        d2 = term(x)
        assert isinstance(d1, Diagram)
        assert d1 == d2 == to_diagram(x)

    def test_term_idempotent_on_diagram(self):
        x = vars("x")
        d = to_diagram(x)
        assert term(d) is d

    def test_term_application_form(self):
        x, y = vars("x y")
        d = term("f", x, y)
        head = d.boxes[-1]
        assert isinstance(head, OpBox) and head.op_sym == "f"
        assert [str(o.name) for o in d.dom.inside] == ["?x", "?y"]

    def test_term_nullary(self):
        d = term("c")
        # Single constant box: ()->·
        assert d.dom == Ty()
        assert d.cod == _SORT


# ---------------------------------------------------------------------------
# Call form on Var — `f(x)` for f a Var-handle
# ---------------------------------------------------------------------------

class TestCall:
    def test_var_call(self):
        f, x = vars("f x")
        d = to_diagram(f(x))
        head = d.boxes[-1]
        assert isinstance(head, OpBox) and head.op_sym == "f"
        assert d.dom == VarTy("x")

    def test_var_call_with_multiple_args(self):
        f, x, y = vars("f x y")
        d = to_diagram(f(x, y))
        head = d.boxes[-1]
        assert isinstance(head, OpBox) and head.op_sym == "f"
        assert [str(o.name) for o in d.dom.inside] == ["?x", "?y"]


# ---------------------------------------------------------------------------
# Integration with the ``rule``/``equation`` surface
# ---------------------------------------------------------------------------

class TestRuleIntegration:
    def test_rule_from_traced_terms(self):
        x, y = vars("x y")
        r = rule(x + y, y + x, name="comm")
        assert r.lhs.dom == VarTy("x") @ VarTy("y")
        assert r.rhs.dom == VarTy("y") @ VarTy("x")
        assert r.name == "comm" and r.equiv is False

    def test_rule_lambda_form(self):
        r = rule(lambda x, y: (x + y, y + x), name="comm_lam")
        assert r.name == "comm_lam"
        assert r.lhs.dom == VarTy("x") @ VarTy("y")

    def test_equation_from_traced_terms(self):
        x, y = vars("x y")
        e = equation(x + y, y + x, name="comm_eq")
        assert e.equiv is True
        # Same structure as the rule form.
        assert e.lhs.dom == VarTy("x") @ VarTy("y")


# ---------------------------------------------------------------------------
# Isolation — no core/functors/theories reached from the tracer
# ---------------------------------------------------------------------------

def test_trace_imports_clean():
    """``_trace`` must not pull in core/functors/theories transitively via its own
    module dependencies. Inspect the module object's referenced classes/fns
    rather than global ``sys.modules`` (other tests may have loaded sibling
    modules unrelated to ``_trace``)."""
    import sys
    if "ehyp.rewrite._trace" in sys.modules:
        del sys.modules["ehyp.rewrite._trace"]
    from ehyp.rewrite import _trace
    # Inspect each public attribute's ``__module__`` for forbidden origins.
    forbidden = ("ehyp.core", "ehyp.functors",
                 "ehyp.theories")
    for attr_name in _trace.__all__:
        attr = getattr(_trace, attr_name)
        attr_mod = getattr(attr, "__module__", "")
        for f in forbidden:
            assert not attr_mod.startswith(f), (
                f"_trace.{attr_name} defined in {attr_mod} (forbidden)"
            )
