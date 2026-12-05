# /// script
# requires-python = ">=3.12"
# dependencies = [
#   "marimo",
#   "discopy",
#   "ehyp",
# ]
# ///
"""``carrier_as_proof_lean`` integration notebook.

**Cite:** the Lean syntax is itself a category (``LeanCat``); ``[mathlib4]``, ``[leaninteract]``.

**Experimental.** The functor emits Lean source; nothing here kernel-checks an
engine proof. The live branch runs only when ``EHYP_LEAN_LIVE=1`` and
``lean_interact`` resolves, and then only asserts that Lean returns a verdict
(accept or reject); otherwise only the emitted source is checked.
"""
from __future__ import annotations

import marimo

from tests._notebook import functor_intro_md

_FUNCTOR_MODULE = "ehyp.functors.carrier_as_proof_lean"
_TITLE = "carrier_as_proof_lean — Lean source emitter (experimental)"
_CITATIONS = "the Lean syntax is itself a category (`LeanCat`); ``[mathlib4]``, ``[leaninteract]``"
_THEOREMS = (
    ("functor_laws", "the functor preserves id/∘/⊗ on LeanSyntax (the Lean syntax as a category)"),
    ("doctrine_round_trip_smc", "for SMC, the emitted Lean source has the expected import and theorem; live, Lean returns a verdict (optional)"),
    ("offline_returns_none", "offline mode returns ``verdict=None`` without raising"),
)

__generated_with = "0.23.9"
app = marimo.App(width="medium")

def test_functor_laws():
    """The functor preserves ``>>``/``@`` on LeanCat AST.

    Witnessed concretely: ``F_term(f >> g) ≡ F_term(f) >> F_term(g)``."""
    from discopy.monoidal import Box, Ty
    from ehyp.functors.carrier_as_proof_lean import Signature, f_term

    a = Ty("A"); b = Ty("B"); c = Ty("C")
    f = Box("f", a, b)
    g = Box("g", b, c)
    sig = Signature.from_diagrams(f, g)
    assert f_term(f >> g, sig) == f_term(f, sig) >> f_term(g, sig)


def test_doctrine_round_trip_smc():
    """Emit + to_source for the symmetric (SMC) doctrine.

    Live kernel branch only runs when ``EHYP_LEAN_LIVE=1``; offline
    we assert the source contains the expected Braided import + the
    theorem keyword (the source is always displayed before calling
    ``check``). Live, the test accepts either verdict."""
    from discopy.monoidal import Box, Ty
    from ehyp.functors.carrier_as_proof_lean import (
        check, emit, lean_available, to_source,
    )

    a = Ty("A")
    f = Box("f", a, a)
    file_node = emit("smc_round_trip", doctrine="symmetric", lhs=f, rhs=f)
    src = to_source(file_node)
    assert "Braided" in src
    assert "theorem smc_round_trip" in src
    if lean_available():
        verdict = check(src)
        assert isinstance(verdict, bool)


def test_offline_returns_none():
    """Without ``EHYP_LEAN_LIVE=1`` ``check`` is a no-op."""
    from ehyp.functors.carrier_as_proof_lean import check, lean_available
    if not lean_available():
        assert check("theorem t : Unit := PUnit.unit") is None


@app.cell
def _():
    import marimo as mo
    return (mo,)


@app.cell
def _intro(mo):
    intro = mo.md(functor_intro_md(
        title=_TITLE, citations=_CITATIONS, theorems=_THEOREMS,
    ))
    return (intro,)


@app.cell
def _setup(mo):
    setup_disp = mo.md("_(no shared setup: each test builds its own diagrams)_")
    return (setup_disp,)


@app.cell
def _draw(mo):
    draw_disp = mo.md("_(no category drawing for this functor)_")
    return (draw_disp,)


@app.cell
def _display(mo):
    badge = "_live Lean kernel branch runs only with `EHYP_LEAN_LIVE=1`; offline, the emitted source is checked_"
    disp = mo.md(badge)
    return (disp,)


if __name__ == "__main__":
    app.run()
