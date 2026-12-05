"""Scope-uniqueness (alpha_rename is a no-op, Julia-style).

`alpha_rename` no longer mutates the diagram to gensym VarTys (that crashed on
VarTy-typed coarity>1 generators and was redundant). It is an idempotent no-op that
just flags ``_renamed``. Scope-uniqueness of pattern variables across rules is a
property of LOWERING — ``diagram_carrier.lower_rule`` uses a FRESH per-rule
``wire_env`` so two rules' ``?x`` get DISTINCT wires — and of the walk's wire-keyed
pattern names, exactly as Metatheory.jl keeps patterns a separate scope-unique AST.
"""
from __future__ import annotations

from ehyp.core import Carrier, MONOIDAL
from ehyp.functors import lower_theory
from ehyp.functors.carrier_matcher import walk_theory_cell
from ehyp.rewrite import (
    Id, OpBox, Ty, VarTy, alpha_rename, equation, rulestr, theory,
)


def _comm_rule(name: str = "comm"):
    """``x + y ≅ y + x`` — the canonical commutativity equation."""
    return rulestr("x + y", "y + x", name=name)


# ─── tests ────────────────────────────────────────────────────────────────


def test_renaming_is_idempotent():
    t = theory(_comm_rule())
    once = alpha_rename(t)
    twice = alpha_rename(once)
    assert once == twice
    # Same object back the second time (the early-out path).
    assert twice is once


def test_renamed_flag():
    t = theory(_comm_rule())
    assert t._renamed is False
    renamed = alpha_rename(t)
    assert renamed._renamed is True
    # Original unchanged (frozen dataclass).
    assert t._renamed is False


def test_alpha_rename_is_noop_on_diagrams():
    """The renamer does NOT gensym-mutate the diagram — the dom var names are
    UNCHANGED (no ``?x__r0__lhs__p0``). It only flags ``_renamed``."""
    t = theory(_comm_rule())
    r = alpha_rename(t)
    names = {str(ob.name) for ob in r.rules[0].lhs.dom.inside}
    assert names == {"?x", "?y"}, f"diagram should be unmutated, got {names}"


def test_two_rules_same_var_are_scope_unique_at_lowering():
    """Cross-rule scope-uniqueness comes from LOWERING (fresh per-rule wire_env),
    not from renaming the term: two rules both using ``?x``/``?y`` lower to DISTINCT
    wires, so the walk's pattern variable names are disjoint across the rules."""
    c = Carrier(enrichment=MONOIDAL)
    gid = lower_theory(c, theory(_comm_rule("r0"), _comm_rule("r1")))
    rules = walk_theory_cell(c, gid).rules
    r0_vars = {nm for cj in rules[0].lhs_conjuncts for nm in cj.var_names}
    r1_vars = {nm for cj in rules[1].lhs_conjuncts for nm in cj.var_names}
    assert r0_vars and r1_vars
    assert r0_vars.isdisjoint(r1_vars), f"cross-rule alias: {r0_vars} ∩ {r1_vars}"


def test_lhs_rhs_share_var_within_rule_at_lowering():
    """A var on both sides of ONE rule shares its wire (lower_rule's shared
    per-rule env): comm's lhs ``+(x,y)`` and rhs ``+(y,x)`` bind the SAME x,y wires,
    so the walk's lhs and rhs leaf-var names intersect."""
    c = Carrier(enrichment=MONOIDAL)
    gid = lower_theory(c, theory(_comm_rule()))
    rw = walk_theory_cell(c, gid).rules[0]
    lhs_vars = {nm for cj in rw.lhs_conjuncts for nm in cj.var_names}
    rhs_vars = {nm for cj in rw.rhs_conjuncts for nm in cj.var_names}
    assert lhs_vars & rhs_vars, (
        f"lhs/rhs lost shared binding: lhs={lhs_vars} rhs={rhs_vars}"
    )


def test_empty_theory():
    t = theory()
    r = alpha_rename(t)
    assert r._renamed is True
    assert r.rules == ()


def test_non_var_objects_untouched():
    """A rule whose dom contains non-var objects must keep them verbatim."""
    sort_a = Ty("A")
    boundary = VarTy("x") @ sort_a @ VarTy("y")
    op = OpBox("op", boundary, boundary)
    eq = equation(Id(boundary) >> op, Id(boundary) >> op, name="mixed")
    t = theory(eq)
    r = alpha_rename(t)
    # The non-var "A" object must be unchanged.
    obs = [str(ob.name) for ob in r.rules[0].lhs.dom.inside]
    assert "A" in obs, f"non-var lost: {obs}"
