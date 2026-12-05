# /// script
# requires-python = ">=3.12"
# dependencies = [
#   "marimo",
#   "discopy",
#   "ehyp",
# ]
# ///
"""``hopf`` doctrine integration notebook.

Witnesses a (non-commutative) Hopf algebra: a monoid ``(m,u)`` + comonoid
``(n,v)`` interacting via the bialgebra law, with an antipode ``s`` — all five
generators ``HoleBox`` holes on one object ``A``, authored on
``bind(discopy.symmetric)`` (the bialgebra law needs the swap).

Each Hopf axiom is proved by the matcher firing (or by silent congruence):
comonoid coassoc/counit, unit, the bialgebra law
`m;n == (n⊗n);(id⊗σ⊗id);(m⊗m)`, copy laws `u;n==u⊗u` / `m;v==v⊗v`, scalar `u;v==id_0`,
and the antipode `n;(s⊗id);m == v;u`, plus multiplication associativity. These fire
because rule patterns over the generator holes match the concrete instances (basic
e-matching with type-erased generators). Cite: ``[chyp/hopf.chyp]``;
``[street-quantum-groups]``; mathlib ``HopfAlgebra``.
"""
from __future__ import annotations

import marimo

_AXIOMS_MODULE = "ehyp.theories.hopf"

__generated_with = "0.23.9"
app = marimo.App(width="medium")


def _prove_eq(eq_attr: str):
    """Prove a named hopf equation through the matcher; return the Outcome."""
    import importlib

    from ehyp.functors import enrichment_for
    from tests._harness import prove
    m = importlib.import_module(_AXIOMS_MODULE)
    eq = getattr(m, eq_attr)
    return prove(eq.lhs, eq.rhs, m.axioms,
                 doctrine=enrichment_for(eq.lhs), fuel=24, proofs=False)


def test_monoid_assoc():
    """`(m⊗id);m == (id⊗m);m` — multiplication associativity, the monoid law. Fires
    through the matcher (matches>0); relies on spider type-erasure and
    fusion-boundary dedup."""
    out = _prove_eq("ASSOC")
    assert out.verdict is True and out.matches > 0


def test_bialgebra():
    """`m;n == (n⊗n);(id⊗σ⊗id);(m⊗m)` — the bialgebra law (fires; matches>0)."""
    out = _prove_eq("BIALG")
    assert out.verdict is True and out.matches > 0


def test_comonoid_coassoc():
    """`n;(n⊗id) == n;(id⊗n)` — comultiplication coassociativity (fires)."""
    out = _prove_eq("COASSOC")
    assert out.verdict is True and out.matches > 0


def test_unit_left_right():
    """`(u⊗id);m == id == (id⊗u);m` — the monoid unit laws (fire)."""
    assert _prove_eq("UNIT_L").verdict is True
    assert _prove_eq("UNIT_R").verdict is True


def test_counit_left_right():
    """`n;(v⊗id) == id == n;(id⊗v)` — the comonoid counit laws (fire)."""
    assert _prove_eq("COUNIT_L").verdict is True
    assert _prove_eq("COUNIT_R").verdict is True


def test_unit_copy_and_counit_copy():
    """`u;n == u⊗u` and `m;v == v⊗v` — the unit/counit copy laws (bialgebra)."""
    assert _prove_eq("UCP").verdict is True
    assert _prove_eq("VCP").verdict is True


def test_unit_counit_scalar():
    """`u;v == id_0` — the unit-counit scalar law."""
    assert _prove_eq("UV").verdict is True


def test_antipode_left_right():
    """`n;(s⊗id);m == v;u == n;(id⊗s);m` — the antipode axioms (fire)."""
    assert _prove_eq("ANTI_L").verdict is True
    assert _prove_eq("ANTI_R").verdict is True


@app.cell
def _():
    import marimo as mo
    return (mo,)


@app.cell
def _intro(mo):
    intro = mo.md(
        "# Hopf doctrine\n\n"
        "Discopy module: **discopy.symmetric** — _monoid (m,u) + comonoid (n,v) + "
        "antipode s, interacting via the bialgebra law_.\n\n"
        "Each axiom is a **firing** law: the matcher rewrites the "
        "LHS to the RHS (rule patterns over the generator holes match the concrete "
        "instances). Cite: `[chyp/hopf.chyp]`; mathlib `HopfAlgebra`."
    )
    return (intro,)


@app.cell
def _setup():
    import importlib
    axioms = importlib.import_module(_AXIOMS_MODULE).axioms
    return (axioms,)


@app.cell
def _draw(axioms, mo):
    names = ", ".join(sorted({r.name for r in axioms.rules}))
    draw_disp = mo.md(f"**{len(axioms.rules)}** directed rules · cells: ``{names}``")
    return (draw_disp,)


@app.cell
def _display(mo):
    out = _prove_eq("BIALG")
    disp = mo.md(
        f"### Result — `bialg` fires\n\n"
        f"{'✓ **proved**' if out.verdict else '✗'} by firing "
        f"**{out.matches}** rule-match(es) over {out.rounds} round(s)."
    )
    return (disp,)


if __name__ == "__main__":
    app.run()
