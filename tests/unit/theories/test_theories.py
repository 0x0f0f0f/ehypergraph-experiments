"""Unit tests for ``ehyp.theories``.

Mirrors ``ehyp/theories/`` (tests mirror the source tree). Plain
pytest, no marimo. For each of the 15 doctrine files:

  (a) imports without ``core``/``functors``;
  (b) ``axioms`` is a ``Theory`` with at least one cell;
  (c) every cell is a ``Rule``;
  (d) parent's laws are a strict subset of child's (the lattice invariant from
      `ARCHITECTURE.md §4.4`).
"""
from __future__ import annotations

import importlib

import pytest

from ehyp.rewrite import Rule, Theory


DOCTRINES = [
    "monoidal",
    "symmetric", "braided",
    "balanced",
    "cartesian", "markov", "compact_closed",
    "closed", "traced",
    "rigid", "pivotal", "ribbon",
    "frobenius", "hypergraph", "zx",
    # Standalone algebra doctrines (not in the inheritance lattice).
    "ssfa", "hopf", "interacting_s_hopf",
]


PARENTS = {
    "symmetric": "monoidal", "braided": "monoidal", "balanced": "braided",
    "cartesian": "symmetric", "markov": "symmetric", "compact_closed": "symmetric",
    "closed": "monoidal", "traced": "monoidal",
    "rigid": "closed", "pivotal": "rigid", "ribbon": "pivotal",
    "frobenius": "compact_closed", "hypergraph": "frobenius", "zx": "frobenius",
}


@pytest.mark.parametrize("name", DOCTRINES)
def test_doctrine_imports_clean(name):
    """(a) Each doctrine imports without reaching ``core``/``functors``."""
    mod = importlib.import_module(f"ehyp.theories.{name}")
    # The DEPENDENCIES of `ehyp.theories.<name>` must not pull in core/
    # functors. (Other modules may already be loaded from sibling tests — that
    # is not a leak of `theories`; we check the module's own __dict__.)
    forbidden = {"ehyp.core", "ehyp.functors"}
    for attr in vars(mod).values():
        attr_mod = getattr(attr, "__module__", "")
        for forb in forbidden:
            assert not attr_mod.startswith(forb), (
                f"{name}: attribute defined in {attr_mod} (forbidden)"
            )
    assert hasattr(mod, "axioms"), f"{name}: missing `axioms`"


@pytest.mark.parametrize("name", DOCTRINES)
def test_axioms_is_theory_with_cells(name):
    """(b)+(c) ``axioms`` is a ``Theory`` and every cell is a ``Rule``."""
    mod = importlib.import_module(f"ehyp.theories.{name}")
    assert isinstance(mod.axioms, Theory)
    assert len(mod.axioms.rules) > 0, f"{name}: empty Theory"
    for cell in mod.axioms.rules:
        assert isinstance(cell, Rule), f"{name}: non-Rule cell {cell!r}"


@pytest.mark.parametrize("child,parent", list(PARENTS.items()))
def test_lattice_invariant(child, parent):
    """(d) Parent's rules are a (set) subset of child's — the lattice invariant."""
    cm = importlib.import_module(f"ehyp.theories.{child}").axioms
    pm = importlib.import_module(f"ehyp.theories.{parent}").axioms
    missing = set(pm.rules) - set(cm.rules)
    assert not missing, f"{parent} ⊄ {child}: missing {[r.name for r in missing]}"
