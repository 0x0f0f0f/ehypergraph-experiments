# /// script
# requires-python = ">=3.12"
# dependencies = [
#   "marimo",
#   "discopy",
#   "ehyp",
# ]
# ///
"""``monoidal`` doctrine integration notebook.

Witnesses the monoidal doctrine: the free (pre)monoidal category — assoc, units, interchange.

The representative theorem (monoidal associativity, inherited by every doctrine)
and the named monoidal laws are silent in the cospan substrate — they prove by
pure congruence closure (REBUILD), zero rule firings. Cell bodies delegate to
``tests._notebook`` helpers so the per-doctrine narrative stays inline.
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

_AXIOMS_MODULE = "ehyp.theories.monoidal"
_TITLE = "Monoidal doctrine"
_BLURB = "the free (pre)monoidal category — assoc, units, interchange"
_HAS_ABSORPTION = False

__generated_with = "0.23.9"
app = marimo.App(width="medium")

def test_representative():
    """Representative cell — single-mode (no absorption for this doctrine)."""
    return representative_theorem(_AXIOMS_MODULE, absorbed=False)


# ─── Named monoidal laws (all silent — proved by pure congruence closure,
#     zero rule firings) ──────────────────────────────────────────────────────

def _prove(lhs, rhs):
    from ehyp.core import MONOIDAL
    from tests._harness import prove
    return prove(lhs, rhs, load_axioms(_AXIOMS_MODULE), doctrine=MONOIDAL, fuel=16)


def test_assoc_seq():
    """(a;b);c == a;(b;c) — sequential-composition associativity. **Cite:**
    `[chyp/smc.chyp:34]`, `[selinger]`, mathlib `Category.assoc`."""
    import discopy.monoidal as mon
    A, B, C, D = mon.Ty("A"), mon.Ty("B"), mon.Ty("C"), mon.Ty("D")
    a, b, c = mon.Box("a", A, B), mon.Box("b", B, C), mon.Box("c", C, D)
    out = _prove((a >> b) >> c, a >> (b >> c))
    assert out.verdict is True and out.matches == 0


def test_assoc_par():
    """(x@y)@z == x@(y@z) — tensor associativity (frame concatenation is
    associative). **Cite:** `[chyp/smc.chyp:30]`, `[bonchi-i]`."""
    import discopy.monoidal as mon
    A, B, C, D, E, F = (mon.Ty(n) for n in "ABCDEF")
    x, y, z = mon.Box("x", A, B), mon.Box("y", C, D), mon.Box("z", E, F)
    out = _prove((x @ y) @ z, x @ (y @ z))
    assert out.verdict is True and out.matches == 0


def test_ident_seq():
    """a;id == id;a == a — identity is a two-sided unit for `;`. **Cite:**
    `[chyp/smc.chyp:39]`."""
    import discopy.monoidal as mon
    A, B = mon.Ty("A"), mon.Ty("B")
    a = mon.Box("a", A, B)
    assert _prove(a >> mon.Id(B), a).verdict is True
    assert _prove(mon.Id(A) >> a, a).verdict is True


def test_ident_par():
    """a@id0 == a — the empty type is a unit for `@`. **Cite:**
    `[chyp/smc.chyp:44]`."""
    import discopy.monoidal as mon
    A, B = mon.Ty("A"), mon.Ty("B")
    a = mon.Box("a", A, B)
    out = _prove(a @ mon.Id(mon.Ty()), a)
    assert out.verdict is True and out.matches == 0


def test_interchange():
    """(p@q);(r@s) == (p;r)@(q;s) — the bifunctorial interchange law, proved by
    congruence (the two `p`/`q` applications share `(op, src)` on each side ⇒
    REBUILD merges). **Cite:** `[chyp/smc.chyp:55]`,
    `[discopy ...::test_Diagram_interchange]`."""
    import discopy.monoidal as mon
    A, B, C, D, E, F = (mon.Ty(n) for n in "ABCDEF")
    p, q = mon.Box("p", A, B), mon.Box("q", C, D)
    r, s = mon.Box("r", B, E), mon.Box("s", D, F)
    out = _prove((p @ q) >> (r @ s), (p >> r) @ (q >> s))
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
