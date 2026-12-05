"""
``ssfa`` — special symmetric Frobenius algebra: a Frobenius algebra with two extra
conditions, ``spec : n;m = id`` and ``symm : sw;cap = cap`` (both implied by "the
Killing form equals the counit", ``[chyp/ssfa.chyp]``).

Status: partial as an axiom set. It adds ``spec`` and the symmetry of the pairing
(``symm_cap``) and copairing (``symm_cup``) to the ``frobenius`` rung, so it inherits
that rung's gaps: no unit/counit laws, one Frobenius side, no (co)commutativity
axiom. Under the ``FROBENIUS`` enrichment the ``SpiderFusion`` canonizer supplies all of
these, ``spec`` included (``Δ;μ`` fuses to ``S(1,1)``, which is the identity); the
axioms here make the SSFA presentation explicit.

Authored with ``bind(discopy.frobenius)``: the (co)multiplication is the real
``frobenius.Spider`` and the Frobenius cap/cup are built from it (``cap = μ;ε``,
``cup = η;δ``). Concrete object ``A`` (the Frobenius cup/cap carry duals).

Cite: ``[chyp/ssfa.chyp]``; ``[carboni-walters-1987]`` (special commutative);
``[coecke-kissinger]`` §5.
"""
from __future__ import annotations

import discopy.frobenius as fr

from ehyp.rewrite import Theory, bind
from ehyp.theories.frobenius import axioms as _frobenius_axioms

R = bind(fr)

A = fr.Ty("A")
sw = fr.Swap(A, A)

# The Frobenius pairing cap = μ;ε : A⊗A → I  and copairing cup = η;δ : I → A⊗A.
cap = fr.Spider(2, 1, A) >> fr.Spider(1, 0, A)
cup = fr.Spider(0, 1, A) >> fr.Spider(1, 2, A)

SSFA_SPECIAL = R.equation(
    fr.Spider(1, 2, A) >> fr.Spider(2, 1, A),
    fr.Id(A),
    name="ssfa_special",
)
"""n;m == id (special: comultiply-then-multiply is the identity)."""

SYMM_CAP = R.equation(
    sw >> (fr.Spider(2, 1, A) >> fr.Spider(1, 0, A)),
    fr.Spider(2, 1, A) >> fr.Spider(1, 0, A),
    name="symm_cap",
)
"""sw;cap == cap — the pairing is symmetric."""

SYMM_CUP = R.equation(
    (fr.Spider(0, 1, A) >> fr.Spider(1, 2, A)) >> sw,
    fr.Spider(0, 1, A) >> fr.Spider(1, 2, A),
    name="symm_cup",
)
"""cup;sw == cup — the copairing is symmetric."""

axioms: Theory = _frobenius_axioms | R.theory(
    SSFA_SPECIAL, SYMM_CAP, SYMM_CUP, name="ssfa",
)

__all__ = ["axioms", "R", "cap", "cup", "SSFA_SPECIAL", "SYMM_CAP", "SYMM_CUP"]
