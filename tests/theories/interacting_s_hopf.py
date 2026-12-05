# /// script
# requires-python = ">=3.12"
# dependencies = [
#   "marimo",
#   "discopy",
#   "ehyp",
# ]
# ///
"""``interacting_s_hopf`` doctrine integration notebook.

Witnesses two special symmetric Frobenius algebras (colours 1/2) interacting as a
bialgebra — the monoid of one + the comonoid of the other form a Hopf algebra (the
algebraic skeleton of the ZX / interacting-Hopf calculus).

The theory is partial (four equations; see ``ehyp.theories.interacting_s_hopf``).
The colour-change isomorphism `d`/`d_inv` is an inverse pair (`d;d_inv == id ==
d_inv;d`, fires) and the unit/counit transposes (`u1_tr`, `u2_tr`) prove through
the matcher (the generator-hole patterns match instances via type-erasure). Cite:
``[chyp/interacting_s_hopf.chyp]``; ``[bonchi-sobocinski-zanasi]`` interacting
Hopf algebras.
"""
from __future__ import annotations

import marimo

_AXIOMS_MODULE = "ehyp.theories.interacting_s_hopf"

__generated_with = "0.23.9"
app = marimo.App(width="medium")


def _prove_eq(eq_attr: str):
    """Prove a named equation of this doctrine through the matcher."""
    import importlib

    from ehyp.functors import enrichment_for
    from tests._harness import prove
    m = importlib.import_module(_AXIOMS_MODULE)
    eq = getattr(m, eq_attr)
    return prove(eq.lhs, eq.rhs, m.axioms,
                 doctrine=enrichment_for(eq.lhs), fuel=24, proofs=False)


def test_colour_change_inverse():
    """`d;d_inv == id == d_inv;d` — the colour-change iso is an inverse pair (fires)."""
    fwd = _prove_eq("D_D_INV")
    bwd = _prove_eq("D_INV_D")
    assert fwd.verdict is True and fwd.matches > 0
    assert bwd.verdict is True and bwd.matches > 0


def test_unit_transpose():
    """`u1` transpose via the colour-2 cap == `v1` (the unit/counit transpose laws)."""
    assert _prove_eq("U1_TR").verdict is True
    assert _prove_eq("U2_TR").verdict is True


@app.cell
def _():
    import marimo as mo
    return (mo,)


@app.cell
def _intro(mo):
    intro = mo.md(
        "# Interacting special Frobenius / Hopf doctrine\n\n"
        "Two special symmetric Frobenius algebras (colours 1/2) interacting as a "
        "bialgebra — the algebraic skeleton of the interacting-Hopf / ZX calculus. "
        "The colour-change `d`/`d_inv` is an inverse pair; the laws fire through the "
        "matcher. Cite: `[chyp/interacting_s_hopf.chyp]`; "
        "`[bonchi-sobocinski-zanasi]`."
    )
    return (intro,)


@app.cell
def _setup():
    import importlib
    axioms = importlib.import_module(_AXIOMS_MODULE).axioms
    return (axioms,)


@app.cell
def _display(mo):
    out = _prove_eq("D_D_INV")
    disp = mo.md(
        f"### Result — `d;d_inv == id` fires\n\n"
        f"{'✓ **proved**' if out.verdict else '✗'} by firing "
        f"**{out.matches}** rule-match(es) over {out.rounds} round(s)."
    )
    return (disp,)


if __name__ == "__main__":
    app.run()
