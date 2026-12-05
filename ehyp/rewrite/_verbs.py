"""
``ehyp.rewrite._verbs`` — verbs are arrows in the lazy Metalanguage category.

# === SYNTAX VERB CATEGORY — METALANGUAGE = SEQUENT CALCULUS ===
# The lazy syntax category is already deferred by construction — a
# ``discopy.Diagram`` does not evaluate until a Functor runs over it, so there is no
# ``Deferred[X]`` free-monad wrapper. Verbs are ``discopy.monoidal.Box``
# subclasses; a verb chain is a ``discopy.Diagram`` composed via ``>>`` (LAZY,
# drawable, inert); ``Metalanguage.eval`` is the lone crossing to eager Carrier
# evaluation (a plain callable — not a Functor, no PYTHON_CATEGORY wrapping).
#
# ``R.saturate(...) >> R.explain(...) >> R.extract()`` builds NOTHING beyond an
# AST: no Carrier, no enrichment, no UF. Only ``R.eval(chain)`` crosses.
#
# Cite: SEMANTICS §6 (the deduction calculus; judgmental DTT reading);
#       ARCHITECTURE.md §1 boundary 1 (syntax-is-discopy).
"""
from __future__ import annotations

from typing import Any

import discopy.monoidal as mon

# ─── Verb-typed objects (the "judgments" the verbs move between) ─────────────
TheoryT = mon.Ty("Theory")
CarrierT = mon.Ty("Carrier")
DiagramT = mon.Ty("Diagram")
ProofT = mon.Ty("Proof")
LeanSrcT = mon.Ty("LeanSrc")
LeanVerdictT = mon.Ty("LeanVerdict")
BoolT = mon.Ty("Bool")


class VerbBox(mon.Box):
    """A verb = a ``discopy.monoidal.Box`` carrying its arguments in ``.data``.
    Subclasses fix ``dom``/``cod`` (the judgment types); ``.data`` is the
    operational payload read by ``Metalanguage.eval``. Pure AST — constructing
    one touches no Carrier."""

    def __init__(self, name: str, dom, cod, **data: Any) -> None:
        super().__init__(name, dom, cod, data=data)


class Saturate(VerbBox):
    """Build a Carrier from ``theory`` under ``enrichment``, lower ``lhs``/``rhs``
    sharing their boundary, saturate ``fuel`` rounds. ``dom = Ty()`` (a source —
    its inputs are constants in ``.data``); ``cod = CarrierT``."""

    def __init__(self, theory, lhs, rhs, *, enrichment=None, fuel: int = 64) -> None:
        super().__init__(
            "saturate", mon.Ty(), CarrierT,
            theory=theory, lhs=lhs, rhs=rhs, enrichment=enrichment, fuel=fuel,
        )


class Explain(VerbBox):
    """``CarrierT → ProofT``: extract the proof certificate for the goal."""

    def __init__(self) -> None:
        super().__init__("explain", CarrierT, ProofT)


class Extract(VerbBox):
    """``ProofT → DiagramT``: read the (min-cost) representative diagram."""

    def __init__(self, cost: Any = None) -> None:
        super().__init__("extract", ProofT, DiagramT, cost=cost)


class LeanEmit(VerbBox):
    """``ProofT → LeanSrcT``: emit Lean source for the proof."""

    def __init__(self) -> None:
        super().__init__("lean_emit", ProofT, LeanSrcT)


class LeanCheck(VerbBox):
    """``LeanSrcT → LeanVerdictT``: run the optional live Lean check (or None)."""

    def __init__(self) -> None:
        super().__init__("lean_check", LeanSrcT, LeanVerdictT)


class Verify(VerbBox):
    """``ProofT → BoolT``: store-free proof replay (`verify_proof`)."""

    def __init__(self, theory: Any = None) -> None:
        super().__init__("verify", ProofT, BoolT, theory=theory)


class Minimize(VerbBox):
    """``CarrierT → DiagramT``: extract the cost-minimal representative."""

    def __init__(self, cost: Any = None) -> None:
        super().__init__("minimize", CarrierT, DiagramT, cost=cost)


__all__ = [
    "TheoryT", "CarrierT", "DiagramT", "ProofT", "LeanSrcT", "LeanVerdictT",
    "BoolT",
    "VerbBox", "Saturate", "Explain", "Extract", "LeanEmit", "LeanCheck",
    "Verify", "Minimize",
]
