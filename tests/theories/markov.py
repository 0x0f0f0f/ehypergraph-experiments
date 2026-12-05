# /// script
# requires-python = ">=3.12"
# dependencies = [
#   "marimo",
#   "discopy",
#   "ehyp",
# ]
# ///
"""``markov`` doctrine integration notebook.

Witnesses the markov doctrine: semicartesian — discard natural, copy not natural.

The representative law is silent in the cospan substrate and proves by pure
congruence closure (zero rule firings) in both the explicit and the absorbed
configuration. Discard naturality proves by construction (discard lowers as a frame
drop); the copy comonoid and merge monoid laws fire through the matcher, and copy
naturality stays unprovable. Cell bodies delegate to ``tests._notebook`` helpers.
"""
from __future__ import annotations

import marimo

from tests._notebook import (
    doctrine_draw_md,
    doctrine_intro_md,
    doctrine_theorem_doc_md,
    load_axioms,
    representative_theorem,
)

_AXIOMS_MODULE = "ehyp.theories.markov"
_TITLE = "Markov doctrine"
_BLURB = "semicartesian — discard natural, copy NOT natural"
_HAS_ABSORPTION = True

__generated_with = "0.23.9"
app = marimo.App(width="medium")

def test_representative_explicit():
    """Representative cell — explicit-rewrites mode."""
    return representative_theorem(_AXIOMS_MODULE, absorbed=False)


def test_representative_absorbed():
    """Representative cell — absorbed-by-carrier mode
    (the two-mode adequacy ablation: explicit firing vs absorbed by the carrier)."""
    return representative_theorem(_AXIOMS_MODULE, absorbed=True)


def test_discard_naturality():
    """f;ε_B = ε_A — discard naturality, the semicartesian/affine axiom, proved
    by construction under MARKOV: discard lowers as a frame drop, so both sides
    collapse to the empty frame (``f`` is interned but discarded). Zero firings.
    Cite: `[cho-jacobs-2019]`."""
    import discopy.markov as mk

    from ehyp.core import MARKOV
    from tests._harness import prove
    A, B = mk.Ty("A"), mk.Ty("B")
    f = mk.Box("f", A, B)
    out = prove(f >> mk.Discard(B), mk.Discard(A), load_axioms(_AXIOMS_MODULE),
                doctrine=MARKOV, fuel=16)
    assert out.verdict is True and out.matches == 0


def test_comonoid_coassoc_fires():
    """`Δ;(Δ⊗id) == Δ;(id⊗Δ)` — copy coassociativity (the comonoid law markov shares
    with cartesian). Fires through the matcher (matches>0). Markov copy is a
    genuine comonoid (coassoc holds) even though it is not natural (test below).
    Cite: `[cho-jacobs-2019]` Markov categories."""
    import discopy.markov as mk

    from ehyp.core import MARKOV
    from tests._harness import prove
    A = mk.Ty("A")
    lhs = mk.Copy(A) >> (mk.Copy(A) @ mk.Id(A))
    rhs = mk.Copy(A) >> (mk.Id(A) @ mk.Copy(A))
    out = prove(lhs, rhs, load_axioms(_AXIOMS_MODULE), doctrine=MARKOV, fuel=16, proofs=False)
    assert out.verdict is True and out.matches > 0


def test_comonoid_cocommutativity_fires():
    """`Δ;σ == Δ` — copy cocommutativity (the second comonoid law markov shares
    with cartesian). Fires through the matcher (matches>0) without collapsing copy:
    the swap permutes the two output legs, and asserting ``Δ;σ ≅ Δ`` does not force
    the legs to equal the input — so it does not collapse copy to a fork and
    `copy_not_natural` (below) stays False. Markov's achievable comonoid is exactly
    {coassoc, cocommutativity, discard_nat}; the counit is the Fox boundary and is
    excluded (see ``ehyp/theories/markov.py``). Cite: `[cho-jacobs-2019]`."""
    import discopy.markov as mk

    from ehyp.core import MARKOV
    from tests._harness import prove
    A = mk.Ty("A")
    out = prove(mk.Copy(A) >> mk.Swap(A, A), mk.Copy(A),
                load_axioms(_AXIOMS_MODULE), doctrine=MARKOV, fuel=16, proofs=False)
    assert out.verdict is True and out.matches > 0


def test_merge_monoid_fires():
    """The merge commutative monoid (μ = Δ†): associativity `(μ⊗id);μ == (id⊗μ);μ`,
    commutativity `σ;μ == μ`, left-unitality `(u⊗id);μ == id`. All fire through the
    matcher (matches>0) — the formal dual of the copy comonoid. Adding the monoid's
    own laws gives a second independent (co)monoid, not a Frobenius/bialgebra
    interaction. Cite: `[discopy/markov.py]` module docstring (associativity +
    commutativity + unitality asserted); `[discopy/test/syntax/markov.py]`."""
    import discopy.markov as mk

    from ehyp.core import MARKOV
    from tests._harness import prove
    A = mk.Ty("A")
    M = mk.Merge(A)
    U = mk.Merge(A, n=0)
    ax = load_axioms(_AXIOMS_MODULE)
    a = prove((M @ mk.Id(A)) >> M, (mk.Id(A) @ M) >> M, ax, doctrine=MARKOV, fuel=24, proofs=False)
    c = prove(mk.Swap(A, A) >> M, M, ax, doctrine=MARKOV, fuel=24, proofs=False)
    u = prove((U @ mk.Id(A)) >> M, mk.Id(A), ax, doctrine=MARKOV, fuel=24, proofs=False)
    assert a.verdict is True and a.matches > 0
    assert c.verdict is True and c.matches > 0
    assert u.verdict is True and u.matches > 0


def test_copy_not_natural():
    """f;Δ ≠ Δ;(f⊗f) under MARKOV — the SOUNDNESS BOUNDARY. In a Markov
    category copy is a comonoid but is NOT natural (this is exactly what
    separates a stochastic map from a deterministic one). The DETERMINISM is a
    per-doctrine KNOB, not a hardcoded assumption: MARKOV sets ``absorb_copy=False``
    (copy stays a genuine cell, NOT a frame-fork) AND ``hashcons=False`` (the
    FD-merge congruence is off — two ``f`` cells with the same ``(op, src)`` are
    DISTINCT samples, not a function's single value). Both keep the two sides
    distinct — the verdict must be ``False``. The full comonoid + cocommutativity
    (above) all hold WITHOUT collapsing this. (Under CARTESIAN, ``absorb_copy=True``
    forks copy and the same goal proves; see
    ``tests/theories/cartesian.py::test_copy_naturality``.) Cite: `[fox-1976]`,
    `[cho-jacobs-2019]`, `[fritz-2020]`."""
    import discopy.markov as mk

    from ehyp.core import MARKOV
    from tests._harness import prove
    A = mk.Ty("A")
    f = mk.Box("f", A, A)
    lhs = f >> mk.Copy(A)
    rhs = mk.Copy(A) >> (f @ f)
    out = prove(lhs, rhs, load_axioms(_AXIOMS_MODULE),
                doctrine=MARKOV, fuel=16, proofs=False)
    assert out.verdict is False

@app.cell
def _():
    import marimo as mo
    return (mo,)


@app.cell
def _intro(mo):
    intro = mo.md(doctrine_intro_md(
        title=_TITLE, axioms_module=_AXIOMS_MODULE,
        discopy_blurb=_BLURB, has_absorption=_HAS_ABSORPTION,
    ))
    return (intro,)


@app.cell
def _setup():
    axioms = load_axioms(_AXIOMS_MODULE)
    return (axioms,)


@app.cell
def _draw(axioms, mo):
    draw_disp = mo.md(doctrine_draw_md(axioms))
    return (draw_disp,)


@app.cell
def _starting(axioms):
    representative = axioms.rules[0]
    lhs_start = representative.lhs
    rhs_start = representative.rhs
    return (lhs_start, representative, rhs_start)


@app.cell
def _theorem_doc(mo, representative):
    thm_doc = mo.md(doctrine_theorem_doc_md(representative.name))
    return (thm_doc,)


@app.cell
def _display(mo):
    from tests._notebook import doctrine_result_md
    disp = mo.md(doctrine_result_md(_AXIOMS_MODULE))
    return (disp,)


if __name__ == "__main__":
    app.run()
