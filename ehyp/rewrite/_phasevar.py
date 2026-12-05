"""
``ehyp.rewrite._phasevar`` — a phase variable for rules.

A rule may bind a spider's phase to a *data-analysis variable* and use it (possibly
with arithmetic) in the RHS — the idiomatic "primitive-value + rewrite" pattern
(egglog ``BigRat`` / pyzx ``Poly``/``Var``). This is what lets the ZX interaction laws
be RULES fired by the one matcher instead of hand-coded canonizers:

    colour-change   H;Z(α);H → X(α)          α PRESERVED
    π-commute       … X(π);Z(α) … → … Z(-α) …   α NEGATED
    cap/cup yank    … → Z(α);X(β) …           α, β CARRIED

``PhaseVar('a')`` is placed as a discopy-zx spider phase (discopy accepts any object as
``.data``); the lowering functor interns it as the cell's analysis value. On the LHS it
means "match ANY phase and bind it to ``a``"; on the RHS it is an EXPRESSION over the
bound LHS variables, evaluated by the WRITE to the derived cell's phase. ``-a`` and
``a + b`` build ``PhaseExpr`` nodes so the RHS arithmetic is data, not code.
"""
from __future__ import annotations

from dataclasses import dataclass


class _PhaseTerm:
    """Common base — supports the phase arithmetic a rule RHS needs (negation for the
    π-copy adjoint, sum for carried phases) so ``-a`` / ``a + b`` are first-class."""

    def __neg__(self) -> "PhaseExpr":
        return PhaseExpr("neg", (self,))

    def __add__(self, other) -> "PhaseExpr":
        return PhaseExpr("add", (self, _coerce(other)))

    # discopy may scale a phase during construction (pyzx unit conversion); a symbolic
    # phase absorbs an integer scale as a no-op factor node so diagram building survives.
    def __mul__(self, other) -> "_PhaseTerm":
        return self

    __rmul__ = __mul__

    def __radd__(self, other) -> "PhaseExpr":
        return PhaseExpr("add", (_coerce(other), self))


@dataclass(frozen=True)
class PhaseVar(_PhaseTerm):
    """A named phase variable — the LHS binds it, the RHS reads/computes it."""

    name: str

    def __repr__(self) -> str:
        return f"?φ{self.name}"


@dataclass(frozen=True)
class PhaseExpr(_PhaseTerm):
    """A phase EXPRESSION over ``PhaseVar``s: ``op`` ∈ {neg, add} on ``args``. Evaluated
    by the WRITE against the LHS variable bindings to the derived cell's phase."""

    op: str
    args: tuple

    def __repr__(self) -> str:
        if self.op == "neg":
            return f"-{self.args[0]!r}"
        return f"({self.args[0]!r} + {self.args[1]!r})"


def _coerce(x) -> _PhaseTerm:
    return x if isinstance(x, _PhaseTerm) else _ConstPhase(x)


@dataclass(frozen=True)
class _ConstPhase(_PhaseTerm):
    """A concrete phase literal appearing inside a phase expression (e.g. ``a + ½``)."""

    turns: object


def is_phase_var(value) -> bool:
    """True iff ``value`` is a symbolic phase term (variable or expression) — the marker
    the lowering, matcher and WRITE test to route a rule cell down the value-var path."""
    return isinstance(value, _PhaseTerm)


def free_vars(term) -> tuple[str, ...]:
    """The ``PhaseVar`` names appearing in ``term`` (order-preserving, de-duplicated)."""
    out: list[str] = []

    def walk(t) -> None:
        if isinstance(t, PhaseVar):
            if t.name not in out:
                out.append(t.name)
        elif isinstance(t, PhaseExpr):
            for a in t.args:
                walk(a)

    walk(term)
    return tuple(out)


def eval_phase(term, env: dict):
    """Evaluate a phase ``term`` against ``env: {var_name -> Phase}`` → a ``Phase``.
    A bare ``PhaseVar`` reads its binding; ``neg``/``add`` fold via the value's own
    ``-``/``+`` (mod 2); a ``_ConstPhase`` builds a literal ``Phase``. Used by the WRITE
    to compute a value-var rule's derived RHS phase."""
    from ehyp.functors._phase import Phase

    if isinstance(term, PhaseVar):
        return env[term.name]
    if isinstance(term, _ConstPhase):
        return Phase.from_turns(term.turns)
    if isinstance(term, PhaseExpr):
        if term.op == "neg":
            return -eval_phase(term.args[0], env)
        return eval_phase(term.args[0], env) + eval_phase(term.args[1], env)
    raise TypeError(f"not a phase term: {term!r}")


__all__ = ["PhaseVar", "PhaseExpr", "is_phase_var", "free_vars", "eval_phase"]
