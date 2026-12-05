"""
Operator-symbol tables shared by the AST-quoting authoring path
(:mod:`ehyp.rewrite` ``rulestr``/``_parse_expr``) and the Pythonic
tracer (:mod:`ehyp.rewrite._trace`). One vocabulary, one place.
"""
from __future__ import annotations


BINOP_SYM = {
    "Add": "+", "Sub": "-", "Mult": "*", "MatMult": "@",
    "Div": "/", "FloorDiv": "//", "Mod": "%", "Pow": "**",
    "BitAnd": "&", "BitOr": "|", "BitXor": "^",
    "LShift": "<<", "RShift": ">>",
}
"""Python ``ast`` binary-op class name → display symbol used as the ``OpBox`` head."""

UNARYOP_SYM = {"USub": "neg", "UAdd": "pos", "Invert": "~", "Not": "not"}
"""Python ``ast`` unary-op class name → display symbol used as the ``OpBox`` head."""


__all__ = ["BINOP_SYM", "UNARYOP_SYM"]
