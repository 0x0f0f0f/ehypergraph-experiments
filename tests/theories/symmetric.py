# /// script
# requires-python = ">=3.12"
# dependencies = [
#   "marimo",
#   "discopy",
#   "ehyp",
# ]
# ///
"""``symmetric`` doctrine integration notebook.

Witnesses the symmetric doctrine: + swap with σ²=id + swap naturality.

The representative law proves by pure congruence closure (a silent law) in both
the explicit and the absorbed configuration. ``test_swap_involution`` (σ²=id),
``test_swap_naturality`` and Yang–Baxter prove by construction under the
``SYMMETRIC`` enrichment — swaps are absorbed at lowering as frame permutations
(the Bonchi SDRT-II / chyp cospan encoding), zero rule firings.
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

_AXIOMS_MODULE = "ehyp.theories.symmetric"
_TITLE = "Symmetric doctrine"
_BLURB = "+ swap with σ²=id + swap naturality"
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


def test_swap_involution():
    """σ² = id — proved by construction under the SYMMETRIC enrichment (swaps
    absorbed at lowering as frame permutations; 0 rule firings). Cite:
    `[chyp/smc.chyp:69, "sw_sw"]`, Bonchi SDRT-II."""
    import discopy.symmetric as sym

    from ehyp.core import SYMMETRIC
    from tests._harness import prove
    A, B = sym.Ty("A"), sym.Ty("B")
    lhs = sym.Swap(A, B) >> sym.Swap(B, A)
    out = prove(lhs, sym.Id(A @ B), load_axioms(_AXIOMS_MODULE),
                doctrine=SYMMETRIC, fuel=16)
    assert out.verdict is True and out.matches == 0


def test_swap_naturality():
    """(f⊗g);σ = σ;(g⊗f) — swap naturality, by construction under SYMMETRIC.
    Cite: `[chyp/smc.chyp:73, "sw_nat"]`."""
    import discopy.symmetric as sym

    from ehyp.core import SYMMETRIC
    from tests._harness import prove
    A, B = sym.Ty("A"), sym.Ty("B")
    f, g = sym.Box("f", A, A), sym.Box("g", B, B)
    lhs = (f @ g) >> sym.Swap(A, B)
    rhs = sym.Swap(A, B) >> (g @ f)
    out = prove(lhs, rhs, load_axioms(_AXIOMS_MODULE), doctrine=SYMMETRIC, fuel=16)
    assert out.verdict is True and out.matches == 0


def test_yang_baxter():
    """(σ⊗id);(id⊗σ);(σ⊗id) == (id⊗σ);(σ⊗id);(id⊗σ) — the Yang–Baxter / 3rd
    Reidemeister move. Both sides are the same permutation of three wires
    (the reversal), so under SYMMETRIC swap-absorption they lower to the
    identical frame — proved by construction, 0 cells. Cite: `[chyp/smc.chyp:84]`."""
    import discopy.symmetric as sym

    from ehyp.core import SYMMETRIC
    from tests._harness import prove
    A, B, C = sym.Ty("A"), sym.Ty("B"), sym.Ty("C")
    lhs = ((sym.Swap(A, B) @ sym.Id(C))
           >> (sym.Id(B) @ sym.Swap(A, C))
           >> (sym.Swap(B, C) @ sym.Id(A)))
    rhs = ((sym.Id(A) @ sym.Swap(B, C))
           >> (sym.Swap(A, C) @ sym.Id(B))
           >> (sym.Id(C) @ sym.Swap(A, B)))
    out = prove(lhs, rhs, load_axioms(_AXIOMS_MODULE), doctrine=SYMMETRIC, fuel=16)
    assert out.verdict is True and out.matches == 0


def test_hexagon():
    """σ_{A,B⊗C} == (σ_{A,B}⊗id_C);(id_B⊗σ_{A,C}) — the hexagon coherence:
    swapping A past a composite B⊗C decomposes into the two elementary swaps.
    Both lower to the same frame permutation under SYMMETRIC. Cite:
    `[chyp/smc.chyp:60, "hex"]`; `[selinger]`."""
    import discopy.symmetric as sym

    from ehyp.core import SYMMETRIC
    from tests._harness import prove
    A, B, C = sym.Ty("A"), sym.Ty("B"), sym.Ty("C")
    lhs = sym.Diagram.swap(A, B @ C)
    rhs = (sym.Swap(A, B) @ sym.Id(C)) >> (sym.Id(B) @ sym.Swap(A, C))
    out = prove(lhs, rhs, load_axioms(_AXIOMS_MODULE), doctrine=SYMMETRIC, fuel=16)
    assert out.verdict is True and out.matches == 0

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
