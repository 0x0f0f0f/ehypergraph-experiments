"""
``ehyp.functors._phase`` — the ZX phase as a carrier analysis value.

A spider's phase is a per-cell *analysis value* stored in the store's ``_val`` column
(interned opaquely — the store never imports this type). ``core`` combines values only
through the duck-typed ``+`` (fusion sums) and ``__bool__`` (zero-phase ≡ identity), so
the carrier stays value-AGNOSTIC (chyp's edge ``value: Any`` / egglog's primitive-valued
constructor argument); the ZX *meaning* of that value lives here, in the consumer layer.

Representation: a **rational** (`fractions.Fraction`) in **π-units, reduced mod 2** — the
pyzx convention (github.com/zxcalc/pyzx: `utils.FractionLike`, `graph_s.set_phase … % 2`).
discopy carries phase in FULL-TURN units (`quantum/zx.py:108` `pyzx = box.phase * 2`), so
lowering multiplies by 2 on the way in and extraction halves on the way out. Exact
rationals (no float error): ``Z(¼);Z(½) = Z(¾)`` and ``Z(7/4);Z(3/4) = Z(1/2)`` hold
exactly (pyzx `fuse_rule.add_to_phase` sums mod 2).

"phase variables" are just *data-analysis variables* — a rule may bind a cell's `Phase`
to a variable and compute arithmetic (sum, negation) in its RHS (pyzx `Poly`/`Var`).
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

_MOD = 2                       # π-units modulo 2 (a full turn), the pyzx convention.
_LIMIT = 10 ** 9               # float→rational snap denominator (dyadic gates are exact).


def _to_fraction(x) -> Fraction:
    """Coerce a phase scalar to an exact ``Fraction``. A ``Fraction`` passes through; a
    float is snapped (``limit_denominator``) so ``0.25`` → ``1/4`` without float dust; an
    int is exact. (Theories SHOULD pass ``Fraction`` for exactness — pyzx does.)"""
    if isinstance(x, Fraction):
        return x
    if isinstance(x, int):
        return Fraction(x)
    return Fraction(x).limit_denominator(_LIMIT)


@dataclass(frozen=True)
class Phase:
    """A ZX phase — a rational number of **π radians, mod 2** (pyzx units). Frozen +
    hashable so it interns as a store analysis value; ``+`` sums mod 2 (spider fusion),
    ``-`` negates mod 2 (adjoint / π-copy), ``__bool__`` is False iff the phase is 0 (a
    phaseless spider — the ``S(1,1)=id`` identity law). Immutable value type."""

    value: Fraction

    def __post_init__(self) -> None:
        # Normalise into [0, 2) so equal phases intern to ONE id (½ and 5/2 collide).
        object.__setattr__(self, "value", _to_fraction(self.value) % _MOD)

    @classmethod
    def from_turns(cls, turns) -> "Phase":
        """Build from a discopy FULL-TURN phase (``turns`` × 2π): π-units = 2 × turns."""
        return cls(_to_fraction(turns) * 2)

    @property
    def turns(self) -> Fraction:
        """The discopy full-turn phase (π-units ÷ 2) — for extraction back to discopy."""
        return self.value / 2

    def __add__(self, other: "Phase") -> "Phase":
        return Phase(self.value + other.value)

    def __neg__(self) -> "Phase":
        return Phase(-self.value)

    def __bool__(self) -> bool:
        return self.value % _MOD != 0

    def __repr__(self) -> str:
        v = self.value
        return f"Phase({v.numerator}/{v.denominator}·π)" if v else "Phase(0)"


def phase_value(box):
    """The analysis value for a lowered spider box: ``None`` for a PHASELESS spider (a
    Frobenius ``Spider``, ``box.phase is None`` → store ``_val`` = ⊥ = 0), a symbolic
    phase variable/expression passed through verbatim (a value-var rule cell), else a
    concrete ``Phase`` from the discopy full-turn phase. This is the only
    place discopy phase enters the carrier value slot."""
    from ehyp.rewrite._phasevar import is_phase_var

    ph = getattr(box, "phase", None)
    if ph is None:
        return None
    if is_phase_var(ph):
        return ph                              # a rule's phase VARIABLE — interned as-is
    return Phase.from_turns(ph)


__all__ = ["Phase", "phase_value", "_to_fraction"]
