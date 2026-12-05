"""Named braided-monoidal theorems — the braid is not absorbed (σ²≠id).

Sources: `[joyal-street]` (braided categories), `[selinger]` §4, `[guiraud]`
App. C (Artin braid relations), `[delpeuch-vicary]` (braid word problem).
Transcribed from `tests/theories/braided.py`. Includes the negative soundness
guards as ``holds=False`` theorems (σ²≠id, braid≠id) — a good library states
what must NOT prove too.
"""
from __future__ import annotations

import discopy.braided as br

from ehyp.core import BRAIDED
from ehyp.theories.braided import axioms
from tests._theorem import Theorem
from tests.theories._catalog import SWEEP_FUEL

A, B, Cc = br.Ty("A"), br.Ty("B"), br.Ty("C")


def _t(name: str, lhs, rhs, ref: str, holds: bool = True) -> Theorem:
    return Theorem(exprs=[lhs, rhs], theory=axioms, home=BRAIDED, holds=holds,
                   name=f"braided/{name}", ref=ref, fuel=SWEEP_FUEL)


_f, _g = br.Box("f", A, B), br.Box("g", Cc, A)

NAMED = [
    _t("hexagon", br.Diagram.braid(A, B @ Cc),
       (br.Braid(A, B) @ br.Id(Cc)) >> (br.Id(B) @ br.Braid(A, Cc)),
       "[joyal-street]; [selinger] §4"),
    _t("yang_baxter",
       (br.Braid(A, B) @ br.Id(Cc)) >> (br.Id(B) @ br.Braid(A, Cc))
       >> (br.Braid(B, Cc) @ br.Id(A)),
       (br.Id(A) @ br.Braid(B, Cc)) >> (br.Braid(A, Cc) @ br.Id(B))
       >> (br.Id(Cc) @ br.Braid(A, B)),
       "[joyal-street] (Artin relation); [guiraud] App. C"),
    _t("braid_naturality", (_f @ _g) >> br.Braid(B, A),
       br.Braid(A, Cc) >> (_g @ _f), "[joyal-street] (naturality)"),
    # negative guards — MUST NOT prove (σ²≠id in a genuine braid; braid≠id).
    _t("sigma_sq_not_id", br.Braid(A, B) >> br.Braid(B, A), br.Id(A @ B),
       "[delpeuch-vicary] (σ²≠id, OUT tier)", holds=False),
    _t("braid_not_id", br.Braid(A, B), br.Id(A @ B),
       "[joyal-street] (a braid is not the identity)", holds=False),
]
