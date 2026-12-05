"""
``carrier_as_proof_lean._pretty`` — ``to_source : AST → str``.

The ONLY place in the package that emits Lean text. Every other module
produces AST nodes; this one walks them once."""
from __future__ import annotations

from ehyp.functors.carrier_as_proof_lean._lean_cat import (
    LeanCalc, LeanCalcStep, LeanFile, LeanTactic, LeanTerm, LeanTheorem,
    LeanType,
)


def _type_to_source(t: LeanType) -> str:
    if t.kind == "atom":
        return t.name or "X"
    if t.kind == "unit":
        return "Unit"
    if t.kind == "tensor":
        assert t.left is not None and t.right is not None
        return f"({_type_to_source(t.left)} ⊗ {_type_to_source(t.right)})"
    raise TypeError(t)


def _term_to_source(term: LeanTerm) -> str:
    if term.kind == "id":
        return f"𝟙[{_type_to_source(term.dom)}]"
    if term.kind == "box":
        return term.name or "f"
    if term.kind == "var":
        return term.name or "x"
    if term.kind == "compose":
        return " ≫ ".join(_term_to_source(c) for c in term.components)
    if term.kind == "tensor":
        return "(" + " ⊗ ".join(_term_to_source(c) for c in term.components) + ")"
    raise TypeError(term)


def _tactic_to_source(t: LeanTactic) -> str:
    if t.args:
        return f"{t.name} {' '.join(t.args)}"
    return t.name


def _calc_step_to_source(step: LeanCalcStep) -> str:
    just = "; ".join(_tactic_to_source(t) for t in step.justification) or "rfl"
    return f"_ = {_term_to_source(step.target)} := by {just}"


def _calc_to_source(calc: LeanCalc) -> str:
    if not calc.steps:
        return f"calc {_term_to_source(calc.head)} := by rfl"
    lines = [f"calc {_term_to_source(calc.head)}"]
    for step in calc.steps:
        lines.append("  " + _calc_step_to_source(step))
    return "\n".join(lines)


def _theorem_to_source(thm: LeanTheorem) -> str:
    h = thm.header
    parts = []
    if h.opens:
        parts.append("open " + " ".join(h.opens))
    sig_ty = _type_to_source(thm.signature)
    parts.append(f"theorem {thm.name} : {sig_ty} := by")
    if isinstance(thm.proof, LeanCalc):
        # Indent the calc block.
        parts.append("\n".join("  " + line for line in _calc_to_source(thm.proof).splitlines()))
    else:
        parts.append("  " + _term_to_source(thm.proof))
    return "\n".join(parts)


def _file_to_source(f: LeanFile) -> str:
    out: list[str] = []
    for imp in f.imports:
        out.append(f"import {imp}")
    if out:
        out.append("")
    for thm in f.theorems:
        out.append(_theorem_to_source(thm))
        out.append("")
    return "\n".join(out).rstrip() + "\n"


def to_source(node) -> str:
    """Walk an AST node into Lean 4 source. Single dispatch."""
    if isinstance(node, LeanFile):
        return _file_to_source(node)
    if isinstance(node, LeanTheorem):
        return _theorem_to_source(node)
    if isinstance(node, LeanCalc):
        return _calc_to_source(node)
    if isinstance(node, LeanTerm):
        return _term_to_source(node)
    if isinstance(node, LeanType):
        return _type_to_source(node)
    raise TypeError(type(node).__name__)


__all__ = ["to_source"]
