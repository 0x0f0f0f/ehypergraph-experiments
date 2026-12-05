"""Unit tests for the named-theorem display helpers (`tests/_notebook.py`).

Pure markdown builders — the notebook skeleton's display cells render their
output via ``mo.md``. No engine call, no marimo import (these run as plain pytest).
"""
from __future__ import annotations

from tests._notebook import (
    DoctrineNotebook,
    lean_source_md,
    lean_verdict_md,
    proof_steps_md,
    state_theorem_md,
)


def test_doctrine_notebook_presenter_owns_cell_bodies():
    """The presenter collapses a doctrine notebook's cells to one-liners: intro /
    draw / theorem-doc / result all render from the four constants, and the result
    cell shows the representative theorem's PROOF (not just prose counts)."""
    nb = DoctrineNotebook("ehyp.theories.frobenius", "Frobenius doctrine",
                          "special commutative Frobenius", has_absorption=True)
    assert nb.intro().startswith("# Frobenius doctrine")
    assert "axioms" in nb.draw()
    assert nb.representative.name in nb.theorem_doc()
    result = nb.result()
    assert "Result" in result and "proved" in result
    # the display cell renders the Proof itself (the reduction chain / reflexivity)
    assert ("\\equiv" in result) or ("xrightarrow" in result)


def test_state_theorem_md_has_header_statement_citation():
    md = state_theorem_md("yang_baxter", "[joyal-street]", r"$(\beta\otimes 1);\dots$")
    assert "### Theorem — `yang_baxter`" in md
    assert r"$(\beta\otimes 1);\dots$" in md
    assert "**Cite:** [joyal-street]." in md


def test_lean_source_md_is_a_lean_fence():
    md = lean_source_md("theorem foo : True := trivial\n")
    assert md.startswith("```lean\n")
    assert md.endswith("\n```")
    assert "theorem foo : True := trivial" in md
    # no trailing blank line inside the fence (rstrip)
    assert "\n\n```" not in md


def test_lean_verdict_md_three_states():
    assert lean_verdict_md(True) == "✓ **Lean: accepted**"
    assert lean_verdict_md(False) == "✗ **Lean: rejected**"
    # None (gate not run on dev — CI-only) renders the em-dash chip.
    assert "—" in lean_verdict_md(None)
    assert "not run" in lean_verdict_md(None)


def test_proof_steps_md_renders_a_proven_equation():
    """`proof_steps_md` fences the text proof of a PROVEN equation — exercised on a
    silent (congruence) representative axiom so no firing/theory is needed."""
    import importlib

    from ehyp.functors import enrichment_for
    from ehyp.rewrite._equation import Equation

    rep = importlib.import_module("ehyp.theories.cartesian").axioms.rules[0]
    eq = Equation(rep.lhs, rep.rhs, name=rep.name).prove(
        enrichment=enrichment_for(rep.lhs))
    md = proof_steps_md(eq)
    assert md.startswith("```\n") and md.endswith("\n```")
    assert rep.name in md
    assert "≅" in md          # the chyp-style lhs ≅ rhs line
