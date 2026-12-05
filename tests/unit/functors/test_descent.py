"""Unit tests for Enrichment Descent — re-proving a goal at a LOWER
enrichment rung so absorbed ``*`` steps de-absorb into explicit generator firings."""
from __future__ import annotations

import importlib

import ehyp.functors  # noqa: F401  (installs the descend backend on core.Proof)
from ehyp.functors import enrichment_for
from ehyp.functors.proof_render import _explicit_rung
from ehyp.rewrite._equation import Equation


def _proved(doctrine_module: str):
    ax = importlib.import_module(doctrine_module).axioms
    rep = ax.rules[0]
    return Equation(rep.lhs, rep.rhs, name=rep.name, theory=ax).prove(
        enrichment=enrichment_for(rep.lhs))


def test_explicit_rung_strips_absorbing_structure():
    from ehyp.core import FROBENIUS
    lower = _explicit_rung(FROBENIUS)
    # the de-absorbed rung has NO fusion/duals/trace absorption ⇒ (far) fewer canonizers
    assert len(lower.canonizers) < len(FROBENIUS.canonizers)
    # ...but it is still a valid enrichment (leg symmetry / sign structure preserved)
    assert lower.W.symmetric == FROBENIUS.W.symmetric


def test_descend_returns_a_verifying_proof():
    eq = _proved("ehyp.theories.frobenius")
    assert eq.proven and eq.proof is not None
    descended = eq.proof.descend()
    # descent yields a proof (expanded at the lower rung, or the trusted certificate)
    # and it still verifies independently.
    assert descended.verify() is True


def test_descend_is_generic_across_doctrines():
    # the SAME Proof.descend path works for another doctrine (no doctrine branch).
    eq = _proved("ehyp.theories.zx")
    assert eq.proven
    assert eq.proof.descend().verify() is True
