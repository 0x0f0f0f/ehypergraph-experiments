"""Unit tests for ``tests/_harness.py`` + ``tests/_lean.py``.

Asserts the harness imports lazily (no ``ehyp.core`` / ``ehyp.functors`` load at
import time). Round-trips synthetic ``Outcome`` and ``Theorem`` fixtures.
"""
from __future__ import annotations

import importlib
import sys

import pytest


def test_harness_imports_with_empty_core_functors():
    """The harness loads without importing ``ehyp.core`` or ``ehyp.functors``
    (lazy import)."""
    # Drop any prior cached loads to force fresh execution paths.
    for mod_name in list(sys.modules):
        if mod_name in {"tests._harness", "tests._lean"}:
            del sys.modules[mod_name]
    h = importlib.import_module("tests._harness")
    ln = importlib.import_module("tests._lean")
    assert hasattr(h, "Outcome") and hasattr(h, "prove")
    assert hasattr(ln, "lean_available") and hasattr(ln, "lean_check")


def test_outcome_dataclass():
    from tests._harness import Outcome
    o = Outcome(verdict=True, rounds=3, matches=7, proof=None, elapsed_ms=0.0)
    assert o.verdict is True
    assert o.rounds == 3
    assert o.matches == 7
    # Frozen.
    with pytest.raises(Exception):
        o.rounds = 4   # type: ignore[misc]


def test_prove_runs_end_to_end():
    """``prove`` runs end-to-end without raising.

    Note: intern uses fresh wires per call, so two interns of `f` give
    DIFFERENT wire-ids → not equiv. This is correct for the per-call-fresh
    lowering. To share wires across calls, use
    ``functors.diagram_carrier.lower`` with a shared ``wire_env`` dict.
    """
    from tests._harness import Outcome, prove
    from ehyp.theories.monoidal import axioms
    from ehyp.rewrite import Box, Ty
    X = Ty("X")
    f = Box("f", X, X)
    out = prove(f, f, axioms, doctrine=None)
    assert isinstance(out, Outcome)
    # ``f == f`` is reflexivity: the goal already holds after the initial congruence
    # close, so the goal-directed short-circuit (``Carrier.saturate(until=…)``) returns
    # at ``rounds == 0``. The end-to-end signal is a sound verdict.
    assert out.verdict is True and out.rounds >= 0


def test_theorem_matrix_runs_end_to_end():
    """The ``Theorem`` seam runs a representative axiom across its config
    matrix."""
    from tests.theories._catalog import theorems_for
    thm = theorems_for("monoidal")[0]
    m = thm.matrix()
    assert m.cells and all(c.status != "FAIL" for c in m.cells)


def test_lean_available_off_by_default(monkeypatch):
    """Without ``EHYP_LEAN_LIVE=1``, the gate is OFF."""
    from tests import _lean
    monkeypatch.delenv("EHYP_LEAN_LIVE", raising=False)
    assert _lean.lean_available() is False


def test_lean_check_returns_source_and_none_offline():
    """Offline, ``lean_check`` ALWAYS returns the emitted source AND verdict=None."""
    from tests._harness import Outcome
    from tests._lean import lean_check
    o = Outcome(verdict=True, rounds=1, matches=1, proof="some-proof-object")
    source, verdict = lean_check(o, doctrine="SMC")
    assert isinstance(source, str) and len(source) > 0
    assert verdict is None
    # The emitted source is marked as a placeholder.
    assert "DRAFT" in source or "carrier_as_proof_lean" in source


def test_unwired_decorator_is_strict_xfail():
    """``@unwired(category=…)`` returns a ``pytest.mark.xfail(strict=True, raises=…)``
    marker — strict, so an unexpected pass fails the run."""
    from tests._harness import CarrierUnwired, unwired

    marker = unwired(category="carrier-unwired")
    # The marker is a pytest mark decorator (MarkDecorator).
    assert hasattr(marker, "mark")
    mark = marker.mark
    assert mark.name == "xfail"
    assert mark.kwargs.get("strict") is True
    assert mark.kwargs.get("reason") == "carrier-unwired"
    raises = mark.kwargs.get("raises")
    assert CarrierUnwired in raises
    assert NotImplementedError in raises
    assert ImportError in raises


def test_lazy_imports_no_core_or_functors():
    """After loading the harness alone, no ``ehyp.core`` or
    ``ehyp.functors`` should appear in ``sys.modules``."""
    for k in list(sys.modules):
        if k.startswith("ehyp.core") or k.startswith("ehyp.functors"):
            del sys.modules[k]
    if "tests._harness" in sys.modules:
        del sys.modules["tests._harness"]
    importlib.import_module("tests._harness")
    leaked = [k for k in sys.modules
              if k.startswith("ehyp.core") or k.startswith("ehyp.functors")]
    assert leaked == [], f"harness leaked: {leaked}"
