# /// script
# requires-python = ">=3.12"
# dependencies = [
#   "marimo",
#   "discopy",
#   "ehyp",
# ]
# ///
"""``ssfa`` doctrine integration notebook.

Special symmetric Frobenius algebra. The headline laws prove under the FROBENIUS
enrichment: **special** ``δ;μ = id`` (the spider canonizer fuses ``δ;μ`` to
``S(1,1)`` then the phaseless-``S(1,1)=id`` step closes it), and the symmetry of
the Frobenius copairing **symm_cup** ``cup;sw = cup`` (cocommutative-leg boundary
equality, `Carrier.boundary_equiv`). Both by construction — zero rule firings.
"""
from __future__ import annotations

import marimo

from tests._notebook import doctrine_intro_md, load_axioms

_AXIOMS_MODULE = "ehyp.theories.ssfa"
_TITLE = "Special symmetric Frobenius algebra (SSFA)"
_BLURB = "frobenius + special (δ;μ=id) + symmetric pairing"
_HAS_ABSORPTION = True

__generated_with = "0.23.9"
app = marimo.App(width="medium")


def test_special():
    """δ;μ == id — the special condition. δ;μ fuses (spider canonizer) to S(1,1),
    then phaseless-S(1,1)=id closes it. Cite: `[carboni-walters-1987]`;
    `[chyp/ssfa.chyp]`."""
    import discopy.frobenius as fr

    from ehyp.core import FROBENIUS
    from tests._harness import prove
    A = fr.Ty("A")
    out = prove(fr.Spider(1, 2, A) >> fr.Spider(2, 1, A), fr.Id(A),
                load_axioms(_AXIOMS_MODULE), doctrine=FROBENIUS, fuel=16)
    assert out.verdict is True


def test_symm_cup():
    """cup;sw == cup — the Frobenius copairing (cup = η;δ) is symmetric. Genuine
    (non-empty cod): both sides fuse to S(0,2) and the swap-absorbed legs match
    via the cocommutative boundary equality. Cite: `[chyp/ssfa.chyp]`.

    (The dual ``symm_cap`` — ``sw;cap = cap`` — has empty cod (a scalar
    I-morphism); the verdict compares output boundaries only, so a scalar
    equality is not checked and the law is omitted.)"""
    import discopy.frobenius as fr

    from ehyp.core import FROBENIUS
    from tests._harness import prove
    A = fr.Ty("A")
    cup = fr.Spider(0, 1, A) >> fr.Spider(1, 2, A)
    out = prove(cup >> fr.Swap(A, A), cup, load_axioms(_AXIOMS_MODULE),
                doctrine=FROBENIUS, fuel=16)
    assert out.verdict is True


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
def _laws(mo):
    laws = mo.md(r"""
    ### SSFA laws (proved by construction under FROBENIUS)

    | law | statement | mechanism |
    |-----|-----------|-----------|
    | `special` | $\delta;\mu = \mathrm{id}$ | spider fusion → $S(1,1)$ → id |
    | `symm_cup` | $\mathrm{cup};\sigma = \mathrm{cup}$ | swap-absorb + cocommutative boundary |

    (`symm_cap` $\sigma;\mathrm{cap}=\mathrm{cap}$ is a scalar I-morphism; the
    boundary-based verdict cannot compare scalars, so it is omitted.)
    """)
    return (laws,)


if __name__ == "__main__":
    app.run()
