"""
``zx`` — ZX-calculus: Z/X colour spiders + Hadamard, after van der Wetering's Fig. 1.

Status: partial. Scalar-free: every rule holds only up to a non-zero scalar (Hopf,
bialgebra and state-copy drop their scalar factors). ``explicit_axioms`` contains H²=id,
colour-change (both directions), Hopf, bialgebra and state-copy. State-copy is stated
for phase 0 only, and Hopf/bialgebra for phaseless spiders. ``PI_COMMUTE`` is defined
and exported but is in neither ``explicit_axioms`` nor ``axioms``: it fires only when a
caller adds it to a theory. Euler decomposition of H and the general π-copy rule are
not stated.

Which laws are absorbed and which fire is the carrier enrichment's choice:

* ``ZX`` (the default for ``discopy.quantum.zx``) — colour rides the union-find sign
  and H is the sign-flip edge, so H²=id and colour-change are definitional; spider
  fusion is the ``SpiderFusion`` canonizer.
* ``ZX_EXPLICIT`` — H is a box; spider fusion is absorbed, everything else in
  ``explicit_axioms`` fires as a rule.
* ``ZX_ABSORBED`` — H is a box; spider fusion, the state/effect-degenerate π-commute
  (``PiCommute``) and the cross-colour cap/cup snake (``SnakeYank``) are absorbed by
  canonizers. Colour-change is NOT absorbed here either: it fires as a rule.

Absorbed by ``SpiderFusion`` in all three: spider fusion ``Z(α);Z(β) = Z(α+β)``
(same colour) and the identity rule ``Z(1,1,0) = id``.

Bialgebra matches, proves and replays (a coarity-2 root frame with a cross-op
producer). State-copy also replays: its two identical parallel states hashcons to one
e-class, and extraction's monogamy lift (``functors/carrier_diagram.py``) splits the
shared producer back into two output ports.

Cite: ``[vandewetering-2020-zx-calculus]``, ``[coecke-duncan-2011]``, ``[backens-2014]``;
pyzx (github.com/zxcalc/pyzx) for the rule instances.
"""
from __future__ import annotations

import discopy.quantum.zx as zx

from ehyp.rewrite import PhaseVar, Theory, bind
from ehyp.theories.frobenius import axioms as _frobenius_axioms

_A = PhaseVar("a")
"""The shared phase VARIABLE for the phase-carrying rules (colour-change, π-commute): the
LHS binds a spider's phase to it and the RHS carries or negates it, so ONE rule fires at
every phase instead of a per-phase family — the egglog ``primitive-value + rewrite``
shape."""

R = bind(zx)

W = zx.PRO(1)
"""The qubit wire."""

H = zx.H
"""Hadamard."""

H_INVOL = R.equation(zx.H >> zx.H, zx.Id(W), name="hadamard_involutive")
"""H² == id."""

COLOR_CHANGE = R.equation(
    zx.H >> zx.Z(1, 1, _A) >> zx.H, zx.X(1, 1, _A), name="color_change",
)
"""H;Z(α);H == X(α) at arbitrary α and arbitrary arity — a phase-variable rule (α bound on
the LHS, preserved on the RHS) fired by the variadic colour-change path of the matcher
(``functors/carrier_matcher/_variadic.py``): ``Hⁿ;Z(n,m,α);Hᵐ = X(n,m,α)`` for every
``(n,m)``, on both ``ZX_EXPLICIT`` and ``ZX_ABSORBED``. This is van der Wetering rule (h)
as a rewrite, not a canonizer (an earlier colour-change canonizer was removed)."""

COLOR_CHANGE_X = R.equation(
    zx.H >> zx.X(1, 1, _A) >> zx.H, zx.Z(1, 1, _A), name="color_change_x",
)
"""The reverse colour-change: ``H;X(α);H == Z(α)`` — same variadic matcher, both directions
needed for annihilation proofs mixing Z- and X-phases (van der Wetering §5, W4)."""

PI_COMMUTE = R.equation(
    zx.Z(1, 1, _A) >> zx.X(1, 1, 0.5), zx.X(1, 1, 0.5) >> zx.Z(1, 1, -_A),
    name="pi_commute",
)
"""π-commute (van der Wetering rule (π)), ``(1,1)`` case only: ``Z(α);X(π) == X(π);Z(-α)``.
A phase-variable rule with RHS phase arithmetic (``-α`` is a ``PhaseExpr`` built by
``-_A``). NOT included in ``explicit_axioms`` or ``axioms``; a theory that includes it
fires it on ``ZX_EXPLICIT`` (see ``tests/unit/functors/test_proof_extraction.py``). The
``PiCommute`` canonizer covers ``ZX_ABSORBED``'s degenerate state/effect shapes (a bare
``(0,1)``/``(1,0)`` neighbour of a total-arity-2 π-cell), which the matcher's
output-rooted LHS cannot yet express."""

HOPF = R.equation(
    zx.Z(1, 2, 0) >> zx.X(2, 1, 0),
    zx.Z(1, 0, 0) >> zx.X(0, 1, 0),
    name="hopf",
)
"""Hopf — two parallel wires between opposite-colour phaseless spiders disconnect (up to
a scalar)."""

BIALGEBRA = R.equation(
    zx.X(2, 1, 0) >> zx.Z(1, 2, 0),
    (zx.Z(1, 2, 0) @ zx.Z(1, 2, 0))
    >> (zx.Id(W) @ zx.SWAP @ zx.Id(W))
    >> (zx.X(2, 1, 0) @ zx.X(2, 1, 0)),
    name="bialgebra",
)
"""Bialgebra (b) — the cross-colour interaction: an X-merge then a Z-split equals two
Z-splits crossed into two X-merges (phaseless, up to a scalar). A coarity-2 root frame
with a cross-op producer; matched, proved and replayed by the one matcher."""

COPY = R.equation(
    zx.X(0, 1, 0) >> zx.Z(1, 2, 0),
    zx.X(0, 1, 0) @ zx.X(0, 1, 0),
    name="copy",
)
"""State-copy (c), phase 0 only — a phaseless X state copied through a Z split becomes two
X states (up to a scalar). The van der Wetering rule also covers the π state; that case
is not stated. Matches, proves and replays: the two identical parallel states hashcons
to one e-class, and extraction's monogamy lift splits that shared state producer back
into two output ports."""

# The explicit van der Wetering Fig. 1 rules (H², colour-change, Hopf, bialgebra,
# state-copy). Spider fusion is the carrier's ``SpiderFusion`` canonizer — NOT listed
# here. Use this theory for ``ZX_EXPLICIT`` / ``ZX_ABSORBED`` proofs. Adding the frobenius
# spider *laws* on top breaks additive goal-directed saturation on some branches (the
# explicit fusion rules fight the canonizer).
explicit_axioms: Theory = R.theory(
    H_INVOL, HOPF, BIALGEBRA, COPY, COLOR_CHANGE, COLOR_CHANGE_X, name="zx",
)

# Adds the frobenius rung, for the default ``ZX`` carrier (H as the sign-flip edge).
axioms: Theory = _frobenius_axioms | explicit_axioms

__all__ = [
    "axioms", "explicit_axioms", "R", "H", "W", "H_INVOL", "COLOR_CHANGE",
    "COLOR_CHANGE_X", "PI_COMMUTE", "HOPF", "BIALGEBRA", "COPY",
]
