# /// script
# requires-python = ">=3.12"
# dependencies = [
#   "marimo",
#   "discopy",
#   "ehyp",
# ]
# ///
"""``frobenius`` doctrine integration notebook.

Witnesses the frobenius doctrine: compact + markov + spider (special commutative Frobenius).

The representative law is silent in the cospan substrate and proves by pure
congruence closure (zero rule firings) in both the explicit and the absorbed
configuration. The special commutative Frobenius laws prove under the FROBENIUS
enrichment via spider fusion, the phaseless ``S(1,1)=id`` step and cocommutative
boundary equality; under MONOIDAL the same spider law fires as an explicit rule.
Cell bodies delegate to ``tests._notebook`` helpers.
"""
from __future__ import annotations

import marimo

from tests._notebook import (
    DoctrineNotebook,
    load_axioms,
    representative_theorem,
)

_AXIOMS_MODULE = "ehyp.theories.frobenius"
_TITLE = "Frobenius doctrine"
_BLURB = "compact + markov + spider (special commutative Frobenius)"
_HAS_ABSORPTION = True

# The presenter owns every presentation cell body (intro/draw/theorem/result),
# so each @app.cell below is a one-liner instead of a re-hand-rolled md builder.
nb = DoctrineNotebook(_AXIOMS_MODULE, _TITLE, _BLURB, has_absorption=_HAS_ABSORPTION)

__generated_with = "0.23.9"
app = marimo.App(width="medium")

def test_representative_explicit():
    """Representative cell — explicit-rewrites mode."""
    return representative_theorem(_AXIOMS_MODULE, absorbed=False)


def test_representative_absorbed():
    """Representative cell — absorbed-by-carrier mode
    (the two-mode adequacy ablation: explicit firing vs absorbed by the carrier)."""
    return representative_theorem(_AXIOMS_MODULE, absorbed=True)


def test_spider_fusion():
    """S(2,1);S(1,2) == S(2,2) — spider fusion, the defining law of a special
    commutative Frobenius algebra. Proved by the `SpiderFusion` canonizer
    rung: the two connected same-colour spiders fuse to one cell with the
    external legs, then the coarity-aware congruence closes it against the
    direct S(2,2). Cite: `[carboni-walters-1987]`; `[coecke-kissinger]` §8."""
    import discopy.frobenius as fr

    from ehyp.core import FROBENIUS
    from tests._harness import prove
    X = fr.Ty("X")
    m, d = fr.Spider(2, 1, X), fr.Spider(1, 2, X)
    out = prove(m >> d, fr.Spider(2, 2, X), load_axioms(_AXIOMS_MODULE),
                doctrine=FROBENIUS, fuel=16)
    assert out.verdict is True


def test_spider_assoc():
    """(μ⊗id);μ == (id⊗μ);μ — spider associativity. Both sides are a connected
    web of green spiders ⇒ fuse to the same S(3,1) (coarity 1, so the fused form
    is unambiguous)."""
    import discopy.frobenius as fr

    from ehyp.core import FROBENIUS
    from tests._harness import prove
    X = fr.Ty("X")
    m = fr.Spider(2, 1, X)
    out = prove((m @ fr.Id(X)) >> m, (fr.Id(X) @ m) >> m,
                load_axioms(_AXIOMS_MODULE), doctrine=FROBENIUS, fuel=16)
    assert out.verdict is True


def test_special_law():
    """δ;μ == id_X — the special condition of a special commutative Frobenius
    algebra (comultiply then multiply = identity). `δ;μ` fuses to a single
    S(1,1) spider, and the canonizer's phaseless-S(1,1)=id step closes it to the
    identity wire (coarity-1 — no cocommutativity gap). Cite:
    `[carboni-walters-1987]` (special); `[coecke-kissinger]` §8."""
    import discopy.frobenius as fr

    from ehyp.core import FROBENIUS
    from tests._harness import prove
    X = fr.Ty("X")
    m, d = fr.Spider(2, 1, X), fr.Spider(1, 2, X)
    out = prove(d >> m, fr.Id(X), load_axioms(_AXIOMS_MODULE),
                doctrine=FROBENIUS, fuel=16)
    assert out.verdict is True


def test_frobenius_law():
    """(δ⊗id);(id⊗μ) == (id⊗δ);(μ⊗id) — the Frobenius law (the two ways of
    sliding a spider past the (co)multiplication agree). Both sides fuse to the
    single S(2,2) spider; the cocommutativity-aware boundary equality
    (`boundary_equiv`) matches their output legs — sound because the spider is
    cocommutative (legs interchangeable). Cite: `[carboni-walters-1987]`;
    `[chyp/frobenius.chyp:24]`."""
    import discopy.frobenius as fr

    from ehyp.core import FROBENIUS
    from tests._harness import prove
    X = fr.Ty("X")
    m, d = fr.Spider(2, 1, X), fr.Spider(1, 2, X)
    lhs = (d @ fr.Id(X)) >> (fr.Id(X) @ m)
    rhs = (fr.Id(X) @ d) >> (m @ fr.Id(X))
    out = prove(lhs, rhs, load_axioms(_AXIOMS_MODULE), doctrine=FROBENIUS, fuel=16)
    assert out.verdict is True


def test_frobenius_collapse():
    """(id⊗δ);(μ⊗id) == μ;δ — frobL: both sides are the connected web that fuses
    to S(2,2). Cite: `[chyp/frobenius.chyp:34]`."""
    import discopy.frobenius as fr

    from ehyp.core import FROBENIUS
    from tests._harness import prove
    X = fr.Ty("X")
    m, d = fr.Spider(2, 1, X), fr.Spider(1, 2, X)
    lhs = (fr.Id(X) @ d) >> (m @ fr.Id(X))
    rhs = m >> d
    out = prove(lhs, rhs, load_axioms(_AXIOMS_MODULE), doctrine=FROBENIUS, fuel=16)
    assert out.verdict is True


def test_frobenius_collapse_right():
    """(δ⊗id);(id⊗μ) == μ;δ — frobR, the mirror of frobL. The OTHER way of
    sliding the (co)multiplication past a spider also collapses to the connected
    web μ;δ, which fuses to S(2,2). Same `SpiderFusion` canonizer rung +
    cocommutative `boundary_equiv` as frob/frobL. Cite: `[carboni-walters-1987]`;
    `[chyp/frobenius.chyp:34]` (frobR is the right-handed companion of frobL)."""
    import discopy.frobenius as fr

    from ehyp.core import FROBENIUS
    from tests._harness import prove
    X = fr.Ty("X")
    m, d = fr.Spider(2, 1, X), fr.Spider(1, 2, X)
    lhs = (d @ fr.Id(X)) >> (fr.Id(X) @ m)
    rhs = m >> d
    out = prove(lhs, rhs, load_axioms(_AXIOMS_MODULE), doctrine=FROBENIUS, fuel=16)
    assert out.verdict is True


def test_cup_coassoc():
    """cup;(δ⊗id) == cup;(id⊗δ) — coassociativity read off the Frobenius cup
    (cup = η;δ = S(0,2)). Splitting either leg of the cup gives the same
    connected green web S(0,3); the cocommutative `boundary_equiv` matches the 3
    output legs. (Genuine — cod is 3 wires, NOT the empty-cod scalar gap that
    sinks `cap_assoc`.) Cite: `[carboni-walters-1987]` (coassoc); `[chyp]`."""
    import discopy.frobenius as fr

    from ehyp.core import FROBENIUS
    from tests._harness import prove
    X = fr.Ty("X")
    cup, d = fr.Spider(0, 2, X), fr.Spider(1, 2, X)
    lhs = cup >> (d @ fr.Id(X))
    rhs = cup >> (fr.Id(X) @ d)
    out = prove(lhs, rhs, load_axioms(_AXIOMS_MODULE), doctrine=FROBENIUS, fuel=16)
    assert out.verdict is True


def test_spider_unit_L():
    """(η⊗id);μ == id — left unit of the Frobenius multiplication (η = S(0,1),
    μ = S(2,1)). The unit and the multiplication fuse to one connected green web
    → S(1,1) → id (the phaseless special pass). Cite: `[carboni-walters-1987]`
    (Frobenius unit); `[coecke-kissinger]` §8."""
    import discopy.frobenius as fr

    from ehyp.core import FROBENIUS
    from tests._harness import prove
    X = fr.Ty("X")
    lhs = (fr.Spider(0, 1, X) @ fr.Id(X)) >> fr.Spider(2, 1, X)
    out = prove(lhs, fr.Id(X), load_axioms(_AXIOMS_MODULE), doctrine=FROBENIUS, fuel=16)
    assert out.verdict is True


def test_spider_unit_R():
    """(id⊗η);μ == id — right unit, mirror of ``test_spider_unit_L``."""
    import discopy.frobenius as fr

    from ehyp.core import FROBENIUS
    from tests._harness import prove
    X = fr.Ty("X")
    lhs = (fr.Id(X) @ fr.Spider(0, 1, X)) >> fr.Spider(2, 1, X)
    out = prove(lhs, fr.Id(X), load_axioms(_AXIOMS_MODULE), doctrine=FROBENIUS, fuel=16)
    assert out.verdict is True


def test_spider_counit_L():
    """δ;(ε⊗id) == id — left counit of the comultiplication (ε = S(1,0),
    δ = S(1,2)). Comult + counit fuse to S(1,1) → id. Mirror, on the comonoid
    side, of the unit law. Cite: `[carboni-walters-1987]`."""
    import discopy.frobenius as fr

    from ehyp.core import FROBENIUS
    from tests._harness import prove
    X = fr.Ty("X")
    lhs = fr.Spider(1, 2, X) >> (fr.Spider(1, 0, X) @ fr.Id(X))
    out = prove(lhs, fr.Id(X), load_axioms(_AXIOMS_MODULE), doctrine=FROBENIUS, fuel=16)
    assert out.verdict is True


def test_spider_counit_R():
    """δ;(id⊗ε) == id — right counit, mirror of ``test_spider_counit_L``."""
    import discopy.frobenius as fr

    from ehyp.core import FROBENIUS
    from tests._harness import prove
    X = fr.Ty("X")
    lhs = fr.Spider(1, 2, X) >> (fr.Id(X) @ fr.Spider(1, 0, X))
    out = prove(lhs, fr.Id(X), load_axioms(_AXIOMS_MODULE), doctrine=FROBENIUS, fuel=16)
    assert out.verdict is True


def test_spider_coassoc():
    """δ;(δ⊗id) == δ;(id⊗δ) — comultiplication coassociativity (dual of
    `test_spider_assoc`). Both sides are a connected web of green spiders ⇒ fuse
    to the same S(1,3); the cocommutative `boundary_equiv` matches the 3 output
    legs. Cite: `[carboni-walters-1987]`; `[coecke-kissinger]` §8."""
    import discopy.frobenius as fr

    from ehyp.core import FROBENIUS
    from tests._harness import prove
    X = fr.Ty("X")
    d = fr.Spider(1, 2, X)
    lhs = d >> (d @ fr.Id(X))
    rhs = d >> (fr.Id(X) @ d)
    out = prove(lhs, rhs, load_axioms(_AXIOMS_MODULE), doctrine=FROBENIUS, fuel=16)
    assert out.verdict is True


def test_spider_decomposition():
    """S(2,2) == μ;δ — a spider DECOMPOSES into the generating (co)multiplication
    (every S(n,m) is a connected web of μ/δ that fuses back to S(n,m)). The
    canonizer fuses ``μ;δ`` to the single S(2,2) cell, matching the directly
    built one. Cite: `[discopy/test/syntax/frobenius.py::test_spider_decomposition]`;
    `[coecke-kissinger]` §8 (spider theorem)."""
    import discopy.frobenius as fr

    from ehyp.core import FROBENIUS
    from tests._harness import prove
    X = fr.Ty("X")
    decomp = fr.Spider(2, 1, X) >> fr.Spider(1, 2, X)
    out = prove(fr.Spider(2, 2, X), decomp, load_axioms(_AXIOMS_MODULE),
                doctrine=FROBENIUS, fuel=16)
    assert out.verdict is True


def test_mult_commutative():
    """σ;μ == μ — the multiplication is COMMUTATIVE (the "commutative" of special
    *commutative* Frobenius): swapping the two inputs of μ = S(2,1) leaves it
    unchanged. Proved by construction — the swap is absorbed (frame permutation,
    `absorb_swaps`) and μ's input legs are a cocommutative multiset. Cite:
    `[carboni-walters-1987]`."""
    import discopy.frobenius as fr

    from ehyp.core import FROBENIUS
    from tests._harness import prove
    X = fr.Ty("X")
    lhs = fr.Swap(X, X) >> fr.Spider(2, 1, X)
    out = prove(lhs, fr.Spider(2, 1, X), load_axioms(_AXIOMS_MODULE),
                doctrine=FROBENIUS, fuel=16)
    assert out.verdict is True


def test_comult_cocommutative():
    """δ;σ == δ — the comultiplication is COCOMMUTATIVE: swapping the two outputs
    of δ = S(1,2) leaves it unchanged (dual of ``test_mult_commutative``). The
    multi-output frame is checked leg-wise (both outputs are legs of the same
    cocommutative spider)."""
    import discopy.frobenius as fr

    from ehyp.core import FROBENIUS
    from tests._harness import prove
    X = fr.Ty("X")
    lhs = fr.Spider(1, 2, X) >> fr.Swap(X, X)
    out = prove(lhs, fr.Spider(1, 2, X), load_axioms(_AXIOMS_MODULE),
                doctrine=FROBENIUS, fuel=16)
    assert out.verdict is True


def test_spider_law_fires_explicitly_under_monoidal():
    """The two-mode distinction. ``special`` (``μ;δ == S(2,2)``) is an explicit
    axiom of the theory, so under MONOIDAL — where there is no ``fuse_spiders``
    canonizer to absorb it — it fires and proves the goal (``matches > 0``). Under
    FROBENIUS the same goal proves silently via the canonizer (zero firings; see
    ``test_special_law`` / ``test_spider_fusion``).

    Policy: a rule in the theory fires unless, after lowering, it reduces to
    LHS≡RHS under the canonizer. Rule-pattern lowering keeps repeated VarTy feet
    distinct (no diagonal collapse), so the spider laws are live rules here."""
    import discopy.frobenius as fr

    from ehyp.core import MONOIDAL
    from tests._harness import prove
    X = fr.Ty("X")
    m, d = fr.Spider(2, 1, X), fr.Spider(1, 2, X)
    out = prove(m >> d, fr.Spider(2, 2, X), load_axioms(_AXIOMS_MODULE),
                doctrine=MONOIDAL, fuel=16, proofs=False)
    assert out.verdict is True and out.matches > 0

@app.cell
def _():
    import marimo as mo
    return (mo,)


@app.cell
def _intro(mo):
    intro = mo.md(nb.intro())
    return (intro,)


@app.cell
def _setup():
    axioms = load_axioms(_AXIOMS_MODULE)
    return (axioms,)


@app.cell
def _draw(mo):
    draw_disp = mo.md(nb.draw())
    return (draw_disp,)


@app.cell
def _starting(axioms):
    representative = axioms.rules[0]
    lhs_start = representative.lhs
    rhs_start = representative.rhs
    return (lhs_start, representative, rhs_start)


@app.cell
def _theorem_doc(mo):
    thm_doc = mo.md(nb.theorem_doc())
    return (thm_doc,)


@app.cell
def _laws(mo):
    laws = mo.md(r"""
    ### Frobenius laws proven in this notebook (all by construction, 0 firings)

    | law | statement | mechanism |
    |-----|-----------|-----------|
    | `spider_fusion` | $S(2,1);S(1,2) = S(2,2)$ | connected web → one cell |
    | `spider_assoc` | $(\mu\otimes\mathrm{id});\mu = (\mathrm{id}\otimes\mu);\mu$ | fuse → $S(3,1)$ |
    | `spider_coassoc` | $\delta;(\delta\otimes\mathrm{id}) = \delta;(\mathrm{id}\otimes\delta)$ | fuse → $S(1,3)$ |
    | `special` | $\delta;\mu = \mathrm{id}$ | fuse → $S(1,1)\to\mathrm{id}$ |
    | `spider_unit_L/R` | $(\eta\otimes\mathrm{id});\mu = \mathrm{id}$ | fuse → $S(1,1)\to\mathrm{id}$ |
    | `spider_counit_L/R` | $\delta;(\varepsilon\otimes\mathrm{id}) = \mathrm{id}$ | fuse → $S(1,1)\to\mathrm{id}$ |
    | `frob` / `frobL` / `frobR` | the three Frobenius slides | fuse → $S(2,2)$ + cocomm. legs |
    | `cup_coassoc` | $\mathrm{cup};(\delta\otimes\mathrm{id}) = \mathrm{cup};(\mathrm{id}\otimes\delta)$ | fuse → $S(0,3)$ |
    | `spider_decomposition` | $S(2,2) = \mu;\delta$ | fuse the web back |
    | `mult_commutative` | $\sigma;\mu = \mu$ | swap absorbed + cocomm. |
    | `comult_cocommutative` | $\delta;\sigma = \delta$ | swap absorbed + cocomm. |

    The canonizer (`SpiderFusion` rung) fuses every connected same-colour web
    to one cell; the phaseless $S(1,1)=\mathrm{id}$ pass and the cocommutative
    `boundary_equiv` close the rest. `absorb_swaps` (frobenius is symmetric
    monoidal) gives the (co)commutativity laws.
    """)
    return (laws,)


@app.cell
def _display(mo):
    disp = mo.md(nb.result())
    return (disp,)


if __name__ == "__main__":
    app.run()
