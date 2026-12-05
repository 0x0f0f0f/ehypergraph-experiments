# /// script
# requires-python = ">=3.12"
# dependencies = [
#   "marimo",
#   "discopy",
#   "ehyp",
# ]
# ///
"""``cartesian`` doctrine integration notebook.

Witnesses the cartesian doctrine: symmetric + natural copy/discard (Fox's theorem).

The representative law is silent in the cospan substrate and proves by pure
congruence closure (zero rule firings) in both the explicit and the absorbed
configuration; the comonoid laws and discard naturality prove by construction
(copy lowers as a frame fork, discard as a frame drop). Cell bodies delegate to
``tests._notebook`` helpers.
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

_AXIOMS_MODULE = "ehyp.theories.cartesian"
_TITLE = "Cartesian doctrine"
_BLURB = "symmetric + natural copy/discard (Fox's theorem)"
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


def test_comonoid_counit():
    """Δ;(ε⊗id) = id — left counit, proved by construction under CARTESIAN:
    copy lowers as a frame fork, discard as a frame drop, so the composite is
    the identity frame. Zero cells, zero firings. Cite: `[fox-1976]`."""
    import discopy.markov as mk

    from ehyp.core import CARTESIAN
    from tests._harness import prove
    A = mk.Ty("A")
    lhs = mk.Copy(A) >> (mk.Discard(A) @ mk.Id(A))
    out = prove(lhs, mk.Id(A), load_axioms(_AXIOMS_MODULE),
                doctrine=CARTESIAN, fuel=16)
    assert out.verdict is True and out.matches == 0


def test_comonoid_coassoc():
    """(Δ⊗id);Δ = (id⊗Δ);Δ — coassociativity, by construction (both sides fork
    one wire into three identical frame slots)."""
    import discopy.markov as mk

    from ehyp.core import CARTESIAN
    from tests._harness import prove
    A = mk.Ty("A")
    lhs = mk.Copy(A) >> (mk.Copy(A) @ mk.Id(A))
    rhs = mk.Copy(A) >> (mk.Id(A) @ mk.Copy(A))
    out = prove(lhs, rhs, load_axioms(_AXIOMS_MODULE),
                doctrine=CARTESIAN, fuel=16)
    assert out.verdict is True and out.matches == 0


def test_comonoid_counit_R():
    """Δ;(id⊗ε) = id — right counit, by construction (drop the second prong of
    the fork ⇒ original frame). Mirror of ``test_comonoid_counit``."""
    import discopy.markov as mk

    from ehyp.core import CARTESIAN
    from tests._harness import prove
    A = mk.Ty("A")
    lhs = mk.Copy(A) >> (mk.Id(A) @ mk.Discard(A))
    out = prove(lhs, mk.Id(A), load_axioms(_AXIOMS_MODULE),
                doctrine=CARTESIAN, fuel=16)
    assert out.verdict is True and out.matches == 0


def test_comonoid_cocommutative():
    """Δ;σ = Δ — cocommutativity of the cartesian copy. Proved by construction
    under CARTESIAN: copy forks one wire into the same wire twice (``[w, w]``),
    and the swap (absorbed — a cartesian category is symmetric monoidal)
    permutes that frame to ``[w, w]`` again, identical to bare copy. Zero cells,
    zero firings. Needs the CARTESIAN ``absorb_swaps`` (without it, copy feeding a
    swap leaves the swap as a genuine cell). Cite:
    `[fox-1976]`; `[selinger]` (cartesian = symmetric + natural comonoid)."""
    import discopy.markov as mk

    from ehyp.core import CARTESIAN
    from tests._harness import prove
    A = mk.Ty("A")
    lhs = mk.Copy(A) >> mk.Swap(A, A)
    out = prove(lhs, mk.Copy(A), load_axioms(_AXIOMS_MODULE),
                doctrine=CARTESIAN, fuel=16)
    assert out.verdict is True and out.matches == 0


def test_discard_naturality():
    """f;ε = ε — discard naturality (Cartesian is affine), by construction:
    discard lowers as a frame DROP, so both sides collapse to the empty frame.
    Cartesian sets ``absorb_discard`` too (it subsumes Markov)."""
    import discopy.markov as mk

    from ehyp.core import CARTESIAN
    from tests._harness import prove
    A, B = mk.Ty("A"), mk.Ty("B")
    f = mk.Box("f", A, B)
    out = prove(f >> mk.Discard(B), mk.Discard(A), load_axioms(_AXIOMS_MODULE),
                doctrine=CARTESIAN, fuel=16)
    assert out.verdict is True and out.matches == 0


def test_copy_naturality():
    """f;Δ = Δ;(f⊗f) — copy naturality, proved by CONGRUENCE under CARTESIAN:
    the RHS interns ``f`` twice with the same ``(op, src=[a])`` so REBUILD's
    functional-dependency closure merges the two outputs (zero rule firings).
    This is the Cartesian-specific law (FAILS under MARKOV — see
    ``tests/theories/markov.py::test_copy_not_natural``)."""
    import discopy.markov as mk

    from ehyp.core import CARTESIAN
    from tests._harness import prove
    A = mk.Ty("A")
    f = mk.Box("f", A, A)
    lhs = f >> mk.Copy(A)
    rhs = mk.Copy(A) >> (f @ f)
    out = prove(lhs, rhs, load_axioms(_AXIOMS_MODULE),
                doctrine=CARTESIAN, fuel=16)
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
