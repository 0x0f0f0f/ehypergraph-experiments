"""
``carrier_as_proof_lean`` — categorical functor ``Carrier → LeanCat → source``.

# === CATEGORICAL FUNCTOR — typed AST families + 4 functors + 1 emit ===
# The package factors as a category:
#   * AST families (`_lean_cat.py`)            — LeanCat objects/morphisms
#   * F_type : Ty → LeanType                   — strict monoidal functor
#   * F_term : Diagram → LeanTerm              — strict monoidal functor
#   * F_proof : ProofTree → LeanCalc           — proof-step functor
#   * F_doctrine : str → LeanFile              — doctrine → header functor
#   * to_source : LeanCat → str                — TERMINAL pretty-printer
#   * lean_available + check                   — optional live Lean check
#
# Design rule: notebooks always display the emitted source before calling ``check`` —
# never inline the verdict without showing the source.
#
# Targets mathlib4 (github.com/leanprover-community/mathlib4). The emitted source is not
# kernel-checked in this release (ARCHITECTURE §7).
"""
from __future__ import annotations

import importlib.util
import os
from typing import Optional

from ehyp.functors.carrier_as_proof_lean._bridge import replay_to_lean
from ehyp.functors.carrier_as_proof_lean._doctrine_table import header_for
from ehyp.functors.carrier_as_proof_lean._functor_doctrine import f_doctrine
from ehyp.functors.carrier_as_proof_lean._functor_proof import (
    ProofStep, ProofTree, f_proof,
)
from ehyp.functors.carrier_as_proof_lean._functor_term import f_term
from ehyp.functors.carrier_as_proof_lean._functor_type import f_type
from ehyp.functors.carrier_as_proof_lean._lean_cat import (
    LeanCalc, LeanCalcStep, LeanFile, LeanHeader, LeanTactic, LeanTerm,
    LeanTheorem, LeanType,
)
from ehyp.functors.carrier_as_proof_lean._pretty import to_source
from ehyp.functors.carrier_as_proof_lean._signature import Signature


_LIVE_ENV = "EHYP_LEAN_LIVE"


# ─── public emit ───────────────────────────────────────────────────────────


def emit(
    theorem_name: str, *, doctrine: str,
    lhs, rhs, proof: ProofTree | None = None,
) -> LeanFile:
    """Emit a complete ``LeanFile`` for a theorem.

    Composition of the four functors:
      ``F_doctrine + (F_type, F_term, F_proof)``-driven LeanTheorem.

    ``to_source(emit(...))`` emits Lean source (not kernel-checked in this release).

    Args:
        theorem_name: identifier for the Lean theorem.
        doctrine: doctrine name (``monoidal``, ``symmetric``, …).
        lhs: discopy ``Diagram`` for the LHS.
        rhs: discopy ``Diagram`` for the RHS.
        proof: optional ``ProofTree``; falls back to a ``rfl`` calc when None.
    """
    sig = Signature.from_diagrams(lhs, rhs)
    doctrine_file = f_doctrine(doctrine)
    header = header_for(doctrine)

    lhs_term = f_term(lhs, sig)
    rhs_term = f_term(rhs, sig)
    proof_tree = proof or ProofTree(start_diagram=lhs, steps=())

    proof_calc = f_proof(proof_tree, sig)
    # Build the signature type as ``lhs.cod ⊗ Unit`` (placeholder shape) —
    # mathlib-compatible signature wiring is not implemented; this satisfies the
    # typed-AST contract only.
    signature_type = lhs_term.cod
    if rhs_term.cod != lhs_term.cod:
        signature_type = lhs_term.cod @ rhs_term.cod

    thm = LeanTheorem(
        name=theorem_name,
        header=header,
        signature=signature_type,
        proof=proof_calc,
    )
    return doctrine_file + LeanFile(theorems=(thm,))


def emit_from_replay(theorem_name: str, *, doctrine: str, chain) -> LeanFile:
    """Emit a ``LeanFile`` from a destructive-replay ``ReplayChain`` (the only path
    that feeds Lean).

    The ``calc`` block's diagrams are the chain's REAL reconstructed intermediates
    (``forward_replay`` reapplies each rewrite in place), not additive-e-graph
    extractions. ``lhs``/``rhs`` for the theorem signature are the chain's first and
    final diagrams. This is the end-to-end ``explain → forward_replay → ProofTree →
    Lean`` pipeline."""
    steps = list(getattr(chain, "steps", ()) or ())
    lhs = steps[0].diagram if steps else getattr(chain, "reached", None)
    rhs = getattr(chain, "reached", None)
    return emit(theorem_name, doctrine=doctrine, lhs=lhs, rhs=rhs,
                proof=replay_to_lean(chain))


# ─── optional live Lean check ─────────────────────────────────────────────


def lean_available() -> bool:
    """True iff ``EHYP_LEAN_LIVE=1`` AND ``lean_interact`` resolves."""
    if os.environ.get(_LIVE_ENV, "").strip().lower() not in {"1", "true", "yes"}:
        return False
    return importlib.util.find_spec("lean_interact") is not None


def check(source: str) -> Optional[bool]:
    """Hand source to the Lean kernel.

    Returns ``True``/``False`` when live, ``None`` when offline. Never raises.
    """
    if not lean_available():
        return None
    try:
        from lean_interact import AutoLeanServer, TempRequireProject  # type: ignore
    except ImportError:
        return None

    try:
        project = TempRequireProject(require="mathlib")
        server = AutoLeanServer(project=project)
        result = server.run({"cmd": source})
        messages = (
            result.get("messages")
            if isinstance(result, dict)
            else getattr(result, "messages", [])
        )
        return not any("error" in str(m).lower() for m in (messages or []))
    except Exception:
        return False


__all__ = [
    # AST families
    "LeanType", "LeanTerm", "LeanTactic", "LeanCalc", "LeanCalcStep",
    "LeanHeader", "LeanTheorem", "LeanFile",
    # Functors
    "f_type", "f_term", "f_proof", "f_doctrine",
    # Proof carrier interface
    "ProofStep", "ProofTree",
    # replay → Lean proof bridge
    "replay_to_lean",
    # Signature allocator
    "Signature",
    # Terminal pretty-printer + main emit
    "to_source", "emit", "emit_from_replay",
    # Kernel gate
    "lean_available", "check",
]
