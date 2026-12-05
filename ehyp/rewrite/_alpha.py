"""
``ehyp.rewrite._alpha`` — scope-uniqueness marker (Julia-style).

# === SCOPE-UNIQUENESS WITHOUT TERM MUTATION ===
# Pattern variables across rules must not alias. We do NOT mutate the discopy
# diagram to gensym its VarTys (an earlier alpha-rename did, and crashed reconstructing
# VarTy-typed coarity>1 structural generators like Spider/Copy; it was also redundant).
#
# Instead, scope-uniqueness is a property of LOWERING + the WALK, exactly as in
# Metatheory.jl, where a pattern is a SEPARATE `Pat` AST (variables = name + idx),
# never an alpha-renamed term:
#   * ``diagram_carrier.lower_rule`` lowers each rule with a FRESH per-rule
#     ``wire_env`` ⇒ rule A's ``?x`` and rule B's ``?x`` get DISTINCT fresh wires
#     (the hashcons keys on those wires, so the two rules' cells never alias);
#   * ``carrier_matcher._walk`` reads each rule's pattern by its OWN cell wires,
#     naming variables ``?w{wire}`` — globally unique by construction.
# So renaming the term is unnecessary: the pattern is scope-unique by extraction.
#
# Nothing downstream reads scope-path variable names; proofs key on ``rule_gid``, not
# variable names.
#
# Cite: https://github.com/JuliaSymbolics/Metatheory.jl `src/Patterns.jl` (pattern-as-AST,
#       scope via idx).
"""
from __future__ import annotations

from ehyp.rewrite import Theory


def alpha_rename(theory: Theory) -> Theory:
    """Mark ``theory`` scope-resolved WITHOUT mutating its diagrams.

    A no-op on the diagrams (returns a ``_renamed=True`` copy): scope-uniqueness of
    pattern variables across rules is guaranteed by ``lower_rule``'s fresh per-rule
    ``wire_env`` + the walk's wire-keyed pattern names, not by gensym-mutating the
    term. Idempotent. See the module header + Metatheory.jl ``Pat`` analogy."""
    if theory._renamed:
        return theory
    return Theory(rules=theory.rules, name=theory.name, _renamed=True)


__all__ = ["alpha_rename"]
