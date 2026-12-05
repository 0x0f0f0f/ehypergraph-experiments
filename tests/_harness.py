"""
``tests/_harness.py`` — the shared integration-notebook harness.

Imports are lazy: ``Carrier`` and the functors are reached for only at call time,
so this module imports cleanly even when an engine component fails to import.

API:
    Outcome       — verdict + deterministic counts + proof; one engine call's result.
    prove(...)    — the atomic engine call: builds a Carrier, saturates, returns
                    Outcome. Delegated to by the ``Theorem`` matrix seam
                    (``tests/_theorem.py``) and called directly by mechanism unit
                    tests.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Optional, Tuple


# ---------------------------------------------------------------------------
# Dataclasses
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Outcome:
    """The result of one ``prove()`` call.

    Fields:
      ``verdict``    : the equivalence verdict (or `None` when undecided).
      ``rounds``     : deterministic count of saturation rounds the engine ran.
      ``matches``    : deterministic count of total rule matches fired.
      ``proof``      : the ``core.Proof`` (self-rendering: ``.verify()``/``.steps``/
                       ``.draw()``/``_repr_markdown_``), enriched with the source
                       diagrams below. ``None`` when unproved / proofs off.
      ``elapsed_ms`` : wall time — INFORMATIONAL only, never asserted.
    """
    verdict: Optional[bool]
    rounds: int
    matches: int
    proof: Any = None
    elapsed_ms: float = 0.0
    # Saturated carrier + the goal's two output wires — so callers can AUTO-EXTRACT
    # per-step diagrams (``functors.carrier_diagram.extract_diagram``) or hand the
    # proof to the Lean bridge. Informational; not asserted. ``carrier`` is the
    # fully-saturated e-graph the proof was read from.
    carrier: Any = None
    lhs_wire: Optional[int] = None
    rhs_wire: Optional[int] = None


# ---------------------------------------------------------------------------
# Lazy-import helpers — only reach for `Carrier`/functors at call time
# ---------------------------------------------------------------------------

class CarrierUnwired(NotImplementedError):
    """Raised when ``prove()`` is called but ``ehyp.core.Carrier`` (or one of its
    methods) is not implemented. Integration notebooks translate it to
    ``pytest.xfail(strict=True, reason="carrier-unwired")``."""


def _load_carrier():
    """Lazy import of ``ehyp.core.Carrier``. Raises ``CarrierUnwired`` if
    it cannot be imported."""
    try:
        from ehyp.core import Carrier  # type: ignore
    except (ImportError, AttributeError) as e:
        raise CarrierUnwired(f"Carrier not available: {e}") from e
    return Carrier


# ---------------------------------------------------------------------------
# prove() — one-mode engine call
# ---------------------------------------------------------------------------

def prove(
    lhs,
    rhs,
    theory,
    *,
    doctrine=None,
    enrichment=None,
    fuel: int = 64,
    proofs: bool = True,
) -> Outcome:
    """Build a ``Carrier`` under ``(doctrine, enrichment)``, intern ``lhs``/``rhs``,
    saturate for up to ``fuel`` rounds, return ``Outcome``.

    ``doctrine`` is the carrier's ``Enrichment``. When omitted it is derived from
    ``lhs``'s discopy doctrine via ``functors.enrichment_for``.

    Raises ``CarrierUnwired`` if the carrier is not available; integration-notebook
    wrappers translate that to an ``xfail(strict=True)`` marker.
    """
    Carrier = _load_carrier()
    if doctrine is None:
        from ehyp.functors import enrichment_for
        doctrine = enrichment_for(lhs)
    try:
        carrier = Carrier(theory, enrichment=doctrine, proofs=proofs)
        # Arm the matcher so the explicit-firing arm fires (coarity-1 and
        # coarity>1). Best-effort: a theory the lowerer can't handle is skipped
        # (the goal then proves by canonizer/congruence only). Rule-pattern cells
        # are program cells (marked at lower_theory) and excluded from the scan,
        # so arming does not introduce rule self-matches.
        try:
            from ehyp.functors import compile_matcher, lower_theory
            compile_matcher(carrier, lower_theory(carrier, theory))
        except (ValueError, KeyError, AttributeError, TypeError, IndexError):
            pass
        # The two sides of the goal must share their boundary variables — an
        # equation L ≅ R is a statement about the same interface. A shared
        # ``wire_env`` anchors both sides to the same boundary wires so REBUILD's
        # congruence can connect them (a silent law then proves with zero rule
        # firings).
        # Share the boundary by POSITION: the i-th input wire is one wire shared
        # by lhs and rhs and DISTINCT from the j-th. Name-keying would collide on
        # repeated types (`X⊗X`) — weakening a multi-input theorem to its
        # diagonal — and cannot key PRO (integer) objects (ZX). See
        # diagram_carrier.lower's ``share_by``.
        # Lower both sides to their full output frames (not just wire 0). The two
        # sides share ``goal_env`` so their boundary wires coincide. ``lower`` is
        # what ``carrier.intern`` calls internally — we use it directly to keep
        # every output wire, so a multi-output theorem is checked on all its legs
        # (comparing output 0 only would leave the other legs unchecked).
        # ...except for a term-tracer goal (every box an ``OpBox`` — e.g. ``a+a``),
        # where a repeated variable handle means the same wire (idempotence-style
        # goals). Occurrence-keying there would split ``a+a`` into ``+(w0,w1)`` with
        # ``w0≠w1`` so a repeated-variable rule (``x+x→x``) could never match — the
        # goal-side twin of the rule-side diagonal collapse. Provenance-key the
        # goal the same way ``diagram_carrier.lower_rule`` keys rules.
        from ehyp.functors.diagram_carrier import (
            _is_tracer_authored, lower as _lower,
        )
        goal_share = (
            "varty" if (_is_tracer_authored(lhs) and _is_tracer_authored(rhs))
            else "occurrence"
        )
        goal_env: dict = {}
        lhs_frame = _lower(carrier, lhs, wire_env=goal_env, share_by=goal_share)
        rhs_frame = _lower(carrier, rhs, wire_env=goal_env, share_by=goal_share)

        # Goal-directed short-circuit: a prover stops the moment LHS ≡ RHS (frame
        # leg-wise), so a divergent assoc/AC theory does not run to a non-fixpoint
        # blow-up once the goal already holds. Same leg-wise `boundary_equiv`
        # predicate the verdict uses below.
        def _goal_met() -> bool:
            return lhs_frame.shape[0] == rhs_frame.shape[0] and all(
                carrier.boundary_equiv(int(lhs_frame[i]), int(rhs_frame[i]))
                for i in range(lhs_frame.shape[0])
            )
        sat_result = carrier.saturate(fuel=fuel, until=_goal_met)
        if len(sat_result) == 3:
            rounds, matches, _fp = sat_result
        else:
            rounds, matches = sat_result
        # Cocommutativity-aware verdict, leg-wise over the whole output frame:
        # the two sides are equal iff they have the same number of outputs and
        # every position agrees under ``boundary_equiv``. For spider (Frobenius/
        # ZX) doctrines ``boundary_equiv`` matches output legs of congruent
        # cocommutative spiders (so `frob` proves despite a leg permutation); for
        # every other doctrine it is exactly ``equiv`` (no spiders) so each output
        # wire must agree positionally — `id ≠ swap` stays strict.
        verdict = (lhs_frame.shape[0] == rhs_frame.shape[0]) and all(
            carrier.boundary_equiv(int(lhs_frame[i]), int(rhs_frame[i]))
            for i in range(lhs_frame.shape[0])
        )
        # The proof certificate is per-class; record it on the first output pair
        # (every output pair is now asserted equal, so any is a valid witness).
        lhs_wire = int(lhs_frame[0]) if lhs_frame.shape[0] > 0 else None
        rhs_wire = int(rhs_frame[0]) if rhs_frame.shape[0] > 0 else None
        proof = (carrier.explain(lhs_wire, rhs_wire)
                 if (proofs and verdict and lhs_wire is not None) else None)
        # Enrich the Proof with its source diagrams + theory so ``proof.draw()``
        # renders the reduction chain (the ingredients live here, at the
        # caller-facing prove — a bare carrier.explain has only wires).
        if proof is not None:
            proof.lhs_diagram = lhs
            proof.rhs_diagram = rhs
            proof.theory = theory
            proof.enrichment = doctrine
    except CarrierUnwired:
        raise
    except NotImplementedError as e:
        # Any Carrier method still unimplemented → translate to CarrierUnwired
        # for integration-notebook xfail consumption.
        raise CarrierUnwired(f"Carrier method unwired: {e}") from e
    return Outcome(verdict=verdict, rounds=rounds, matches=matches, proof=proof,
                   carrier=carrier, lhs_wire=lhs_wire, rhs_wire=rhs_wire)


# ---------------------------------------------------------------------------
# @unwired — the one RED-rail decorator (`ARCHITECTURE.md §6`)
# ---------------------------------------------------------------------------

# Exceptions that mean "not implemented"; anything else from the body is
# a real failure and bubbles up.
_UNWIRED_EXCEPTIONS: Tuple[type[BaseException], ...] = (
    CarrierUnwired,
    NotImplementedError,
    ImportError,
    ModuleNotFoundError,
    AttributeError,
    # Old factory-style enrichment calls (e.g. SYMMETRIC(absorb=())) raise
    # TypeError; counted as not-implemented.
    TypeError,
    # A doctrine notebook asserting a verdict the matcher cannot yet reach
    # raises AssertionError. When the engine supports the case the test
    # XPASSes → strict xfail → CI red → remove the wrapper.
    AssertionError,
)


def unwired(*, category: str):
    """Mark a red-by-design test that should xfail-strict while a component is
    missing. Wraps the test body in
    ``pytest.mark.xfail(strict=True, raises=_UNWIRED_EXCEPTIONS, reason=category)``,
    so the rail flips automatically once the component exists and the
    test stops raising — XPASS becomes a hard failure that forces the
    wrapper to be removed (`ARCHITECTURE.md §6`).

    ``category`` is the structured xfail reason used by the conftest
    aggregator: ``carrier-unwired``, ``matcher-unwired``,
    ``egg-emitter-unwired``, ``egglog-emitter-unwired``,
    ``foresight-emitter-unwired``, ``diagram-carrier-unwired``,
    ``carrier-diagram-unwired``, ``lean-emitter-unwired``, ``lean-skipped``.
    """
    import pytest

    return pytest.mark.xfail(
        strict=True,
        raises=_UNWIRED_EXCEPTIONS,
        reason=category,
    )


__all__ = [
    "Outcome", "CarrierUnwired",
    "prove", "unwired",
]
