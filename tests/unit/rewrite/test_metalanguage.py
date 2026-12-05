"""Unit tests for the parametrized metalanguage — ``bind`` / ``Metalanguage[C]``
/ ``Equation``."""
from __future__ import annotations

import discopy.closed as closed
import discopy.monoidal as monoidal

from ehyp.rewrite import Equation, Metalanguage, bind, equation


class TestBind:
    def test_bind_returns_metalanguage(self):
        R = bind(monoidal)
        assert isinstance(R, Metalanguage)
        assert R.module is monoidal            # bound to the doctrine MODULE

    def test_bind_equal_per_doctrine(self):
        # No cache (removed): two binds of the same doctrine are EQUAL, not identical.
        assert bind(monoidal) == bind(monoidal)

    def test_bind_distinct_per_doctrine(self):
        assert bind(monoidal) != bind(closed)


class TestParametrizedHoles:
    def test_varty_typed_in_doctrine(self):
        """``R.VarTy`` is a subclass of the bound doctrine's ``Ty``."""
        Rm = bind(monoidal)
        Rc = bind(closed)
        assert isinstance(Rm.VarTy("A"), monoidal.Ty)
        assert isinstance(Rc.VarTy("A"), closed.Ty)

    def test_holebox_flagged(self):
        R = bind(monoidal)
        A, B = R.VarTy("A"), R.VarTy("B")
        h = R.HoleBox("h", A, B)
        assert h.is_hole is True and h.var_name == "h"
        assert isinstance(h, monoidal.Box)


class TestEquationWrapsTwoRules:
    def test_into_rules_fwd_bwd(self):
        R = bind(monoidal)
        X = monoidal.Ty("X")
        a, b = monoidal.Box("a", X, X), monoidal.Box("b", X, X)
        eq = R.equation(a, b, name="ab")
        fwd, bwd = eq.into_rules()
        assert (fwd.lhs, fwd.rhs) == (a, b)
        assert (bwd.lhs, bwd.rhs) == (b, a)

    def test_equation_class_not_function_alias(self):
        assert Equation is not equation


class TestEquationProve:
    def test_prove_silent_law(self):
        """A silent monoidal law (assoc, inherited) proves by congruence."""
        from ehyp.theories.monoidal import axioms
        R = bind(monoidal)
        rep = axioms.rules[0]   # assoc_compose — silent
        eq = R.equation(rep.lhs, rep.rhs, name="assoc", theory=axioms)
        eq.prove()
        assert eq.proven is True
        assert "≅" in eq.print_proof()

    def test_theory_flattens_equations(self):
        """``R.theory(eq, ...)`` flattens each Equation into its two rules."""
        R = bind(monoidal)
        X = monoidal.Ty("X")
        a, b = monoidal.Box("a", X, X), monoidal.Box("b", X, X)
        eq = R.equation(a, b, name="ab")
        th = R.theory(eq, name="t")
        assert len(th.rules) == 2          # fwd + bwd
        assert th.name == "t"
