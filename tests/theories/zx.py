# /// script
# requires-python = ">=3.12"
# dependencies = [
#   "marimo",
#   "discopy",
#   "ehyp",
# ]
# ///
"""``zx`` doctrine integration notebook.

Witnesses the zx doctrine: frobenius + Z/X colored spiders + Hadamard (H²=id).

The representative law is silent in the cospan substrate and proves by pure
congruence closure (zero rule firings) in both the explicit and the absorbed
configuration. Spider fusion (with phase addition), identity removal,
cocommutativity and the Hadamard involution prove under the ZX enrichment; the
negative controls check that wrong phase sums, different colours and phased
``Z(1,1,α)`` do not prove. Cell bodies delegate to ``tests._notebook`` helpers.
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

_AXIOMS_MODULE = "ehyp.theories.zx"
_TITLE = "ZX doctrine"
_BLURB = "frobenius + Z/X colored spiders + Hadamard (H²=id)"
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


def test_spider_fusion_Z():
    """Z(2,1,α);Z(1,2,β) == Z(2,2,α+β) — the ZX green spider-fusion rule, the
    headline law of the ZX-calculus. The `SpiderFusion` canonizer rung fuses
    connected same-colour spiders and adds their phases; the cocommutative
    boundary equality matches the legs. Uses ``discopy.quantum.zx``. Cite:
    `[coecke-duncan-2011]`, `[backens-2014]`."""
    import discopy.quantum.zx as zx

    from ehyp.core import ZX
    from tests._harness import prove
    lhs = zx.Z(2, 1, 0.25) >> zx.Z(1, 2, 0.5)
    out = prove(lhs, zx.Z(2, 2, 0.75), load_axioms(_AXIOMS_MODULE),
                doctrine=ZX, fuel=16)
    assert out.verdict is True


def test_spider_fusion_X():
    """X(2,1,α);X(1,2,β) == X(2,2,α+β) — the dual (red) spider fusion."""
    import discopy.quantum.zx as zx

    from ehyp.core import ZX
    from tests._harness import prove
    lhs = zx.X(2, 1, 0.5) >> zx.X(1, 2, 0.25)
    out = prove(lhs, zx.X(2, 2, 0.75), load_axioms(_AXIOMS_MODULE),
                doctrine=ZX, fuel=16)
    assert out.verdict is True


def test_phase_sum_is_checked():
    """Fusion adds phases exactly — a wrong total does NOT prove (guards that the
    phase is real, not ignored). Z(α);Z(β) ≠ Z(α+β+ε)."""
    import discopy.quantum.zx as zx

    from ehyp.core import ZX
    from tests._harness import prove
    lhs = zx.Z(2, 1, 0.25) >> zx.Z(1, 2, 0.5)
    out = prove(lhs, zx.Z(2, 2, 0.99), load_axioms(_AXIOMS_MODULE),
                doctrine=ZX, fuel=16, proofs=False)
    assert out.verdict is False


def test_colours_do_not_fuse():
    """Z and X are different colours and must NOT fuse: Z;X ≠ Z(2,2). Guards the
    colour discipline (the Z/X distinction is the whole content of ZX)."""
    import discopy.quantum.zx as zx

    from ehyp.core import ZX
    from tests._harness import prove
    lhs = zx.Z(2, 1, 0.0) >> zx.X(1, 2, 0.0)
    out = prove(lhs, zx.Z(2, 2, 0.0), load_axioms(_AXIOMS_MODULE),
                doctrine=ZX, fuel=16, proofs=False)
    assert out.verdict is False


def test_identity_removal():
    """Z(1,1,0) == id — a phaseless 1-in/1-out spider is the identity wire (the
    pyzx `remove_id` / identity-removal rule). Proved by the spider canonizer's
    phaseless-S(1,1)=id pass, which also runs on a lone spider. The
    phase guard keeps `Z(1,1,α≠0) ≠ id` (`test_identity_removal_phase_guard`).
    Cite: `[coecke-duncan-2011]`; `[pyzx/tests/test_remove_id_rule.py]`;
    `[carboni-walters-1987]` (special: phaseless S(1,1)=id)."""
    import discopy.quantum.zx as zx

    from ehyp.core import ZX
    from tests._harness import prove
    out = prove(zx.Z(1, 1, 0.0), zx.Id(zx.PRO(1)), load_axioms(_AXIOMS_MODULE),
                doctrine=ZX, fuel=16)
    assert out.verdict is True


def test_identity_removal_phase_guard():
    """Z(1,1,α) with α≠0 is NOT the identity — guards the phaseless special pass
    against over-collapsing a genuinely-phased spider (soundness)."""
    import discopy.quantum.zx as zx

    from ehyp.core import ZX
    from tests._harness import prove
    out = prove(zx.Z(1, 1, 0.5), zx.Id(zx.PRO(1)), load_axioms(_AXIOMS_MODULE),
                doctrine=ZX, fuel=16, proofs=False)
    assert out.verdict is False


def test_spider_cocommutative():
    """Z(1,2);σ == Z(1,2) and σ;Z(2,1) == Z(2,1) — a Z spider is cocommutative:
    permuting its legs (a swap on the outputs, or on the inputs) leaves it
    unchanged. Proved by construction: the swap is absorbed (frame permutation —
    ZX is symmetric monoidal, `absorb_swaps`) and the
    cocommutative spider canonizer treats the legs as a multiset, so the
    permuted spider is the same cell. This is the "commutative" half of *special
    commutative Frobenius* that the Z/X spiders satisfy. Cite:
    `[coecke-duncan-2011]`; `[carboni-walters-1987]`."""
    import discopy.quantum.zx as zx

    from ehyp.core import ZX
    from tests._harness import prove
    W = zx.PRO(1)
    out_out = prove(zx.Z(1, 2, 0.0) >> zx.Swap(W, W), zx.Z(1, 2, 0.0),
                    load_axioms(_AXIOMS_MODULE), doctrine=ZX, fuel=16)
    out_in = prove(zx.Swap(W, W) >> zx.Z(2, 1, 0.0), zx.Z(2, 1, 0.0),
                   load_axioms(_AXIOMS_MODULE), doctrine=ZX, fuel=16)
    assert out_out.verdict is True and out_in.verdict is True


def test_hadamard_involution():
    """H;H == id — the Hadamard is self-inverse. Proved by the ℤ/2 sign-fold on
    the enriched UF: H is lowered as a signed UF edge (sign 1), so two H's XOR to
    sign 0 = identity. The sign-aware `eq` keeps `H ≠ id` (sign 1) distinct.
    Cite: `[coecke-duncan-2011]`; `[zucker §3.2]` (label fold)."""
    import discopy.quantum.zx as zx

    from ehyp.core import ZX
    from tests._harness import prove
    W = zx.PRO(1)
    out = prove(zx.H >> zx.H, zx.Id(W), load_axioms(_AXIOMS_MODULE),
                doctrine=ZX, fuel=16)
    assert out.verdict is True


def test_hadamard_not_identity():
    """H ≠ id — guards that the sign-fold does not over-identify: a single
    Hadamard is sign 1, NOT equal to the identity (sign 0)."""
    import discopy.quantum.zx as zx

    from ehyp.core import ZX
    from tests._harness import prove
    W = zx.PRO(1)
    out = prove(zx.H, zx.Id(W), load_axioms(_AXIOMS_MODULE),
                doctrine=ZX, fuel=16, proofs=False)
    assert out.verdict is False


def test_hadamard_triple():
    """H;H;H == H — the ℤ/2 grading: three Hadamards (sign 1) equal one (sign 1),
    and ≠ id. Witnesses the sign-fold is a genuine ℤ/2 quotient, not collapse."""
    import discopy.quantum.zx as zx

    from ehyp.core import ZX
    from tests._harness import prove
    out = prove(zx.H >> zx.H >> zx.H, zx.H, load_axioms(_AXIOMS_MODULE),
                doctrine=ZX, fuel=16)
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
