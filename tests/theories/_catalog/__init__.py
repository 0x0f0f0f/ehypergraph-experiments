"""
``tests/theories/_catalog`` — the registered ``Theorem`` corpus.

Two layers, merged by :func:`catalog`:

  * the **axiom seed** (:func:`theorems_for`) — every doctrine's rule set,
    de-directed into equations, each a ``Theorem`` whose home is that doctrine and
    whose ground truth is ``holds=True`` (an axiom is a theorem of its doctrine).
  * the **named library** — richer theorems read from the reference sources,
    one module per doctrine (``_catalog/<doctrine>.py`` exposing
    ``NAMED : list[Theorem]``). These carry ``ref=`` citations and, where a theorem
    holds in one doctrine but not a weaker one, ``holds``/``overrides``.

The unit matrix (``tests/unit/theories/test_matrix.py``) explodes
``catalog() × Theorem.configs()``; known failures are xfailed via
``tests/theories/_xfail.py``.
"""
from __future__ import annotations

import importlib

import ehyp.core as C

from tests._theorem import Theorem

# doctrine module → home Enrichment (None ⇒ derive via enrichment_for at run).
_ENRICH = {
    "monoidal": C.MONOIDAL,
    "symmetric": C.SYMMETRIC,
    "cartesian": C.CARTESIAN,
    "markov": C.MARKOV,
    "compact_closed": C.COMPACT_CLOSED,
    "rigid": C.RIGID,
    "pivotal": C.PIVOTAL,
    "ribbon": C.RIBBON,
    "frobenius": C.FROBENIUS,
    "zx": C.ZX,
    "braided": C.BRAIDED,
}

DOCTRINES = [
    "monoidal", "symmetric", "cartesian", "markov", "compact_closed", "rigid",
    "pivotal", "ribbon", "frobenius", "zx", "braided", "balanced", "closed",
    "traced", "hopf", "hypergraph", "ssfa", "interacting_s_hopf",
]

# sweep fuel for catalog cells — modest, so a divergent (braided/OUT) cell fails
# fast into an xfail rather than burning the suite.
_SWEEP_FUEL = 32
SWEEP_FUEL = _SWEEP_FUEL


def enrichment_for_module(module: str):
    """The home Enrichment for a doctrine module (None ⇒ derive at run)."""
    return _ENRICH.get(module)


def theorems_for(module: str) -> list[Theorem]:
    """Every axiom-equation of ``ehyp.theories.<module>`` as a Theorem."""
    axioms = importlib.import_module(f"ehyp.theories.{module}").axioms
    home = _ENRICH.get(module)
    seen: set[str] = set()
    out: list[Theorem] = []
    for r in axioms.rules:
        base = r.name.removesuffix("_fwd").removesuffix("_bwd")
        if base in seen:
            continue
        seen.add(base)
        out.append(Theorem(
            exprs=[r.lhs, r.rhs], theory=axioms, home=home, holds=True,
            name=f"{module}/{base}",
            ref=f"ehyp/theories/{module}.py",
            desc=f"A {module}-doctrine axiom.",
            fuel=_SWEEP_FUEL,
        ))
    return out


def _named(module: str) -> list[Theorem]:
    """The reference-sourced named library for a doctrine (empty if none yet)."""
    try:
        mod = importlib.import_module(f"tests.theories._catalog.{module}")
    except ModuleNotFoundError:
        return []
    return list(getattr(mod, "NAMED", []))


def catalog() -> list[Theorem]:
    """The full corpus: axiom seed + named library, across every doctrine.

    De-duplicated by ``name`` (a named entry may deliberately restate an axiom;
    the first wins) so the pytest matrix never sees two nodes with the same id."""
    out: list[Theorem] = []
    seen: set[str] = set()
    for m in DOCTRINES:
        entries: list[Theorem] = []
        try:
            entries.extend(theorems_for(m))
        except (ImportError, AttributeError):
            continue
        entries.extend(_named(m))
        for t in entries:
            if t.name in seen:
                continue
            seen.add(t.name)
            out.append(t)
    return out


__all__ = ["catalog", "theorems_for", "enrichment_for_module",
           "DOCTRINES", "SWEEP_FUEL"]
