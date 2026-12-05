"""
``carrier_as_proof_lean._doctrine_table`` — per-doctrine LeanHeader.

Per-doctrine mathlib header mapping as a plain dict (adapted from the predecessor
prototype, not published); consumed by ``_functor_doctrine.f_doctrine``.

All 18 doctrines carry a best-effort mathlib4 import line. The doctrine-specific
theorem mapping (which mathlib lemma each axiom maps to) is not implemented, and the
live Lean check is opt-in (`scripts/setup_lean.sh`). ``header_for`` falls back to
``monoidal`` for any unmapped name."""
from __future__ import annotations

from ehyp.functors.carrier_as_proof_lean._lean_cat import LeanHeader


_TABLE: dict[str, LeanHeader] = {
    "monoidal": LeanHeader(
        imports=("Mathlib.CategoryTheory.Monoidal.Category",),
        namespace="EhypMonoidal",
        opens=("CategoryTheory", "MonoidalCategory"),
    ),
    "symmetric": LeanHeader(
        imports=("Mathlib.CategoryTheory.Monoidal.Braided",),
        namespace="EhypSymmetric",
        opens=("CategoryTheory", "MonoidalCategory", "BraidedCategory"),
    ),
    "cartesian": LeanHeader(
        imports=("Mathlib.CategoryTheory.Limits.Shapes.BinaryProducts",),
        namespace="EhypCartesian",
        opens=("CategoryTheory", "Limits"),
    ),
    "markov": LeanHeader(
        imports=("Mathlib.CategoryTheory.Monoidal.Category",),
        namespace="EhypMarkov",
        opens=("CategoryTheory", "MonoidalCategory"),
    ),
    "compact_closed": LeanHeader(
        imports=("Mathlib.CategoryTheory.Monoidal.Rigid.Basic",),
        namespace="EhypCompactClosed",
        opens=("CategoryTheory", "MonoidalCategory"),
    ),
    "frobenius": LeanHeader(
        imports=("Mathlib.CategoryTheory.Monoidal.FrobeniusAlgebra",),
        namespace="EhypFrobenius",
        opens=("CategoryTheory", "MonoidalCategory"),
    ),
    "zx": LeanHeader(
        imports=("Mathlib.CategoryTheory.Monoidal.Braided",),
        namespace="EhypZX",
        opens=("CategoryTheory", "MonoidalCategory"),
    ),
    # The remaining doctrines (best-effort mathlib4 import lines, mirroring the
    # established patterns: braided/balanced → Monoidal.Braided; rigid/pivotal/ribbon
    # → Monoidal.Rigid.Basic like compact_closed; hypergraph/ssfa → FrobeniusAlgebra
    # like frobenius; closed → Closed.Monoidal; traced/hopf → Monoidal.Category base).
    # ``header_for`` still falls back to monoidal for anything unmapped.
    "braided": LeanHeader(
        imports=("Mathlib.CategoryTheory.Monoidal.Braided",),
        namespace="EhypBraided",
        opens=("CategoryTheory", "MonoidalCategory", "BraidedCategory"),
    ),
    "balanced": LeanHeader(
        imports=("Mathlib.CategoryTheory.Monoidal.Braided",),
        namespace="EhypBalanced",
        opens=("CategoryTheory", "MonoidalCategory", "BraidedCategory"),
    ),
    "traced": LeanHeader(
        imports=("Mathlib.CategoryTheory.Monoidal.Category",),
        namespace="EhypTraced",
        opens=("CategoryTheory", "MonoidalCategory"),
    ),
    "closed": LeanHeader(
        imports=("Mathlib.CategoryTheory.Closed.Monoidal",),
        namespace="EhypClosed",
        opens=("CategoryTheory", "MonoidalCategory", "MonoidalClosed"),
    ),
    "rigid": LeanHeader(
        imports=("Mathlib.CategoryTheory.Monoidal.Rigid.Basic",),
        namespace="EhypRigid",
        opens=("CategoryTheory", "MonoidalCategory"),
    ),
    "pivotal": LeanHeader(
        imports=("Mathlib.CategoryTheory.Monoidal.Rigid.Basic",),
        namespace="EhypPivotal",
        opens=("CategoryTheory", "MonoidalCategory"),
    ),
    "ribbon": LeanHeader(
        imports=("Mathlib.CategoryTheory.Monoidal.Rigid.Basic",
                 "Mathlib.CategoryTheory.Monoidal.Braided"),
        namespace="EhypRibbon",
        opens=("CategoryTheory", "MonoidalCategory", "BraidedCategory"),
    ),
    "hypergraph": LeanHeader(
        imports=("Mathlib.CategoryTheory.Monoidal.FrobeniusAlgebra",),
        namespace="EhypHypergraph",
        opens=("CategoryTheory", "MonoidalCategory"),
    ),
    "ssfa": LeanHeader(
        imports=("Mathlib.CategoryTheory.Monoidal.FrobeniusAlgebra",),
        namespace="EhypSSFA",
        opens=("CategoryTheory", "MonoidalCategory"),
    ),
    "hopf": LeanHeader(
        imports=("Mathlib.CategoryTheory.Monoidal.Category",),
        namespace="EhypHopf",
        opens=("CategoryTheory", "MonoidalCategory"),
    ),
    "interacting_s_hopf": LeanHeader(
        imports=("Mathlib.CategoryTheory.Monoidal.Category",),
        namespace="EhypInteractingSHopf",
        opens=("CategoryTheory", "MonoidalCategory"),
    ),
}


def header_for(name: str) -> LeanHeader:
    """Lookup with a safe ``monoidal`` fallback for unknown doctrines."""
    return _TABLE.get(name, _TABLE["monoidal"])


__all__ = ["header_for"]
