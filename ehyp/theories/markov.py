"""
``markov`` — semicartesian: symmetric + a comonoid where only ``discard`` is natural
(copy is NOT natural — what separates stochastic Markov categories from cartesian ones).

Status: partial, deliberately. The comonoid counit ``Δ;(ε⊗id) = id`` is a Markov law
but is omitted (see the comment above ``axioms``); the comonoid laws stated are
coassociativity and cocommutativity, plus discard naturality for the named hole ``f``.
The module also carries monoid laws for discopy's ``Merge`` (see below), which are not
part of the Markov structure.

Authored with ``bind(discopy.markov)`` and real ``markov.Copy``/``markov.Discard``.
Same generators as ``cartesian``; the difference is the enrichment (``MARKOV``: discard
absorbed as a frame drop, copy a genuine cell, hashcons FD-merge off) and the absent
``copy_nat`` axiom.

Cite: ``[cho-jacobs-2019]``, ``[fritz-2020]``; mathlib
``CategoryTheory.MarkovCategory``.
"""
from __future__ import annotations

import discopy.markov as mk

from ehyp.rewrite import Theory, bind
from ehyp.theories.symmetric import axioms as _symmetric_axioms

R = bind(mk)

A, B = R.VarTy("A"), R.VarTy("B")

COPY_A = mk.Copy(A)
DISCARD_A = mk.Discard(A)

f = R.HoleBox("f", A, B)

DISCARD_NAT = R.equation(
    f >> mk.Discard(B),
    mk.Discard(A),
    name="discard_nat",
)
"""f;ε_B == ε_A — discard is natural (the semicartesian axiom)."""

# Comonoid laws for copy at each object: coassociativity and cocommutativity. Copy
# naturality is absent by design, and so is the counit (see the comment above ``axioms``).

COMONOID_COASSOC = R.equation(
    mk.Copy(A) >> (mk.Copy(A) @ mk.Id(A)),
    mk.Copy(A) >> (mk.Id(A) @ mk.Copy(A)),
    name="comonoid_coassoc",
)
"""(Δ⊗id);Δ == (id⊗Δ);Δ — copy is coassociative."""

COMONOID_COCOMM = R.equation(
    mk.Copy(A) >> mk.Swap(A, A),
    mk.Copy(A),
    name="comonoid_cocomm",
)
"""Δ;σ == Δ — copy is cocommutative. Fires through the matcher without collapsing copy
to a fork: the swap only permutes the two output legs, so no leg is identified with the
input, and ``copy_not_natural`` (tests/theories/markov.py) stays False. The predecessor
prototype (not published) also proved exactly coassociativity + cocommutativity for
markov, without the counit."""

# The MERGE commutative monoid (μ = Δ† : A⊗A → A). Not part of the Markov structure:
# discopy.markov ships ``Merge`` as the dagger of ``Copy`` (its module docstring asserts
# associativity, commutativity and unitality), so these laws give diagrams that use
# ``Merge`` their monoid equations and exercise the matcher on a second, independent
# structure. No Copy↔Merge interaction (Frobenius/bialgebra) is stated, and only the
# left unit is. Adding them leaves ``copy_not_natural`` False.
MERGE_A = mk.Merge(A)
MERGE_UNIT = mk.Merge(A, n=0)  # the monoid unit  I → A  (= Copy(A, n=0)† = create)

MERGE_ASSOC = R.equation(
    (MERGE_A @ mk.Id(A)) >> MERGE_A,
    (mk.Id(A) @ MERGE_A) >> MERGE_A,
    name="merge_assoc",
)
"""(μ⊗id);μ == (id⊗μ);μ — Merge is associative (the monoid law dual to coassoc).
Cite: `[discopy/markov.py]` module docstring; `[discopy/test/syntax/markov.py]`."""

MERGE_COMM = R.equation(
    mk.Swap(A, A) >> MERGE_A,
    MERGE_A,
    name="merge_comm",
)
"""σ;μ == μ — Merge is commutative (dual to cocommutativity)."""

MERGE_UNIT_L = R.equation(
    (MERGE_UNIT @ mk.Id(A)) >> MERGE_A,
    mk.Id(A),
    name="merge_unit_l",
)
"""(u⊗id);μ == id — left unitality of the Merge monoid. Unlike the copy counit it does
not identify a copy leg with the copy input, so it does not collapse copy to a fork."""

# WHY THE COUNIT IS OMITTED. ``Δ;(ε⊗id) = id`` is a true Markov-category law, but the
# carrier merges each output wire of a rewrite separately (per-leg wire merging; see
# ``docs/SEMANTICS.md``, Status and known issues, issue 1). Firing the two counits
# (``Δ;(ε⊗id)=id`` and ``Δ;(id⊗ε)=id``) therefore identifies EACH copy leg with the
# input wire, so Δ becomes a fork and copy naturality ``f;Δ = Δ;(f⊗f)`` becomes provable
# — cartesian semantics, which Markov must exclude (Fox's theorem). The counit really
# says "this leg equals the input only when the other leg is discarded", a conditional
# that a per-wire merge cannot represent. Neither MARKOV's ``absorb_copy=False`` (copy
# stays a cell rather than a frame fork) nor its ``hashcons=False`` (no FD-merge of
# same-input cells) blocks this; the predecessor prototype (not published) omitted the
# counit for the same reason.

axioms: Theory = _symmetric_axioms | R.theory(
    DISCARD_NAT, COMONOID_COASSOC, COMONOID_COCOMM,
    MERGE_ASSOC, MERGE_COMM, MERGE_UNIT_L, name="markov",
)

__all__ = [
    "axioms", "R", "COPY_A", "DISCARD_A",
    "DISCARD_NAT", "COMONOID_COASSOC", "COMONOID_COCOMM",
    "MERGE_ASSOC", "MERGE_COMM", "MERGE_UNIT_L",
]
