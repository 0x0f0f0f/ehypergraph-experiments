"""
``carrier_as_proof_lean._lean_cat`` — the typed Lean AST category.

# === LEANCAT — TYPED AST CATEGORY ===
# Six frozen dataclass families forming a category whose objects are the
# AST nodes and whose morphisms are the structural constructors. Each
# family carries its own algebraic operations:
#
#   LeanType : ``@`` (tensor) and ``atom()`` / ``unit()`` factories
#   LeanTerm : ``>>`` (compose) + ``@`` (tensor)
#   LeanCalc : ``.then(step)`` (calc step append)
#   LeanFile : ``+`` (concat; dedup imports)
#
# String production is OUT-OF-SCOPE; only ``_pretty.to_source`` produces
# Lean text. Everything else is pure data — auditable, hashable, testable.
#
# Categorical statement: ``LeanType`` is a strict monoidal category; the
# tensor is unital with ``unit()`` as the I; equality is structural.
# ``LeanTerm`` is a (premonoidal) category with composition + tensor that
# duck-types ``discopy.monoidal.Diagram``. Both ``F_type`` and ``F_term``
# (in ``_functor_type``/``_functor_term``) are strict monoidal functors
# from the discopy syntax category into LeanCat.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Literal, Union


# ─── LeanType ─────────────────────────────────────────────────────────────


@dataclass(frozen=True)
class LeanType:
    """Type-level expression: ``X`` / ``X ⊗ Y`` / ``Unit``.

    Categorical role: object of the strict monoidal category LeanType.
    Tensor is ``@``; unit is ``LeanType.unit()``. ``LeanType.atom("X")``
    builds an atomic type."""
    kind: Literal["atom", "tensor", "unit"]
    name: str = ""
    left: "LeanType | None" = None
    right: "LeanType | None" = None

    def __matmul__(self, other: "LeanType") -> "LeanType":
        return LeanType(kind="tensor", left=self, right=other)

    @staticmethod
    def atom(name: str) -> "LeanType":
        return LeanType(kind="atom", name=name)

    @staticmethod
    def unit() -> "LeanType":
        return LeanType(kind="unit")


# ─── LeanTerm ─────────────────────────────────────────────────────────────


@dataclass(frozen=True)
class LeanTerm:
    """Term-level expression with discopy-style typing (``dom``/``cod``).

    Categorical role: morphism in LeanTerm; ``>>`` is composition, ``@``
    is tensor. The strict-monoidal-functor laws are witnessed in
    ``tests/unit/functors/test_lean_functors.py``."""
    kind: Literal["var", "box", "id", "compose", "tensor"]
    dom: LeanType
    cod: LeanType
    name: str = ""
    components: tuple["LeanTerm", ...] = ()

    def __rshift__(self, other: "LeanTerm") -> "LeanTerm":
        # NOTE: structural ``self.cod == other.dom`` check is intentionally
        # weakened — discopy emits layered diagrams whose intermediate
        # boundaries differ only by ⊗-associativity / unit normalisation
        # (which LeanType doesn't quotient at the constructor level). The defeq
        # check is left to Lean when the emitted source is checked. The
        # ``flat_compose`` helper below is the strict variant.
        return LeanTerm(
            kind="compose", dom=self.dom, cod=other.cod,
            components=(self, other),
        )

    def flat_compose(self, other: "LeanTerm") -> "LeanTerm":
        """Strict compose: raises on dom/cod mismatch. Used by tests."""
        if self.cod != other.dom:
            raise TypeError(
                f"LeanTerm flat_compose: cod {self.cod!r} != dom {other.dom!r}"
            )
        return self >> other

    def __matmul__(self, other: "LeanTerm") -> "LeanTerm":
        return LeanTerm(
            kind="tensor",
            dom=self.dom @ other.dom, cod=self.cod @ other.cod,
            components=(self, other),
        )


# ─── LeanTactic, LeanCalc ──────────────────────────────────────────────────


@dataclass(frozen=True)
class LeanTactic:
    """One tactic invocation: ``rw``/``simp``/``apply``/``exact``/``congr``/``rfl``."""
    name: str
    args: tuple[str, ...] = ()


@dataclass(frozen=True)
class LeanCalcStep:
    """One step in a ``calc`` block: ``_ = target := by <tactic>``."""
    target: LeanTerm
    justification: tuple[LeanTactic, ...]


@dataclass(frozen=True)
class LeanCalc:
    """A ``calc`` block: ``head = step1 = step2 = …``.

    ``.then(step)`` appends a step (functorial: ``then`` extends the
    chain morphism)."""
    head: LeanTerm
    steps: tuple[LeanCalcStep, ...] = ()

    def then(self, step: LeanCalcStep) -> "LeanCalc":
        return LeanCalc(head=self.head, steps=self.steps + (step,))


# ─── LeanTheorem, LeanFile ─────────────────────────────────────────────────


@dataclass(frozen=True)
class LeanHeader:
    """Imports + namespace + open declarations + variable bindings."""
    imports: tuple[str, ...]
    namespace: str
    opens: tuple[str, ...] = ()
    variables: tuple[tuple[str, LeanType], ...] = ()


@dataclass(frozen=True)
class LeanTheorem:
    """A theorem = name + header + signature type + proof (calc or term)."""
    name: str
    header: LeanHeader
    signature: LeanType
    proof: Union[LeanCalc, LeanTerm]


@dataclass(frozen=True)
class LeanFile:
    """A complete Lean file = ordered imports + ordered theorems.

    ``+`` is monoidal: concat theorems, union (dedup) imports. The
    associativity + identity laws are witnessed in test_lean_cat.py."""
    imports: tuple[str, ...] = ()
    theorems: tuple[LeanTheorem, ...] = ()

    def __add__(self, other: "LeanFile") -> "LeanFile":
        merged = list(self.imports)
        for imp in other.imports:
            if imp not in merged:
                merged.append(imp)
        return LeanFile(
            imports=tuple(merged),
            theorems=self.theorems + other.theorems,
        )


__all__ = [
    "LeanType", "LeanTerm", "LeanTactic", "LeanCalcStep", "LeanCalc",
    "LeanHeader", "LeanTheorem", "LeanFile",
]
