"""
``ehyp.functors._enrichment_for`` — the doctrine → default ``Enrichment``
resolver: the lowering functor derives the enrichment from the diagram's
discopy category.

The default enrichment per doctrine cannot live in ``ehyp.theories.*``
(the dependency DAG forbids ``theories`` importing ``core``, where ``Enrichment``
lives). It lives here, at the functor boundary, which legitimately imports both
``core`` and ``discopy``. ``Doctrine → Enrichment`` derivation is open, so the
mapping is a fixed table of the standard choices.

Cite: SEMANTICS §2.0 (the enrichment coordinates), §2.2;
      `[zucker §3]` (the absorption choices); `[fox-1976]`/`[cho-jacobs-2019]`/
      `[carboni-walters-1987]`/`[coecke-duncan-2011]` per doctrine.
"""
from __future__ import annotations

from ehyp.core import (
    BRAIDED,
    CARTESIAN,
    COMPACT_CLOSED,
    FROBENIUS,
    MARKOV,
    MONOIDAL,
    PIVOTAL,
    RIBBON,
    RIGID,
    SYMMETRIC,
    ZX,
    Enrichment,
)

# Keyed by the discopy module that owns the doctrine's generators. The richest
# match wins (e.g. ``discopy.quantum.zx`` before ``discopy.quantum``). Each entry
# is the standard 5-coord enrichment for that doctrine.
_BY_MODULE: dict[str, Enrichment] = {
    "discopy.monoidal": MONOIDAL,
    "discopy.symmetric": SYMMETRIC,     # absorb_swaps + absorb_trace
    "discopy.traced": SYMMETRIC,        # symmetric trace = feedback (absorb_trace)
    "discopy.markov": MARKOV,           # affine: discard natural, copy NOT
    "discopy.cartesian": CARTESIAN,     # Fox: copy + discard natural
    "discopy.compact": COMPACT_CLOSED,  # symmetric + snakes
    "discopy.rigid": RIGID,             # planar duals + snakes
    "discopy.pivotal": PIVOTAL,
    "discopy.ribbon": RIBBON,           # OUT: braid + twist genuine cells
    "discopy.braided": BRAIDED,         # OUT: σ²≠1
    "discopy.frobenius": FROBENIUS,     # spider fusion (RED)
    "discopy.quantum.zx": ZX,           # Z/X phase spiders + Hadamard
}


def _module_name_of(obj) -> str:
    """Best-effort discopy module name for a category / diagram / box / string."""
    if isinstance(obj, str):
        return obj
    # A discopy.Category carries its arrow factory's module on ``.ar``.
    ar = getattr(obj, "ar", None)
    if ar is not None and hasattr(ar, "__module__"):
        return ar.__module__
    return getattr(type(obj), "__module__", "") or ""


def enrichment_for(doctrine, *, default: Enrichment = MONOIDAL) -> Enrichment:
    """Return the default ``Enrichment`` for a discopy ``doctrine``.

    ``doctrine`` may be a discopy ``Category``, a ``Diagram``/``Box`` (its module
    identifies the doctrine), or a module-name string. Falls back to ``default``
    (planar ``MONOIDAL``) for an unknown doctrine — sound, since MONOIDAL absorbs
    nothing (a strictly weaker, never-unsound default).

    This is the single source of the doctrine→enrichment mapping; the universal
    ``lower`` and ``Carrier`` defaults consult it, so the enrichment is derived from
    the discopy category of the input.
    """
    mod = _module_name_of(doctrine)
    # Longest module-prefix match (so ``discopy.quantum.zx`` beats a hypothetical
    # ``discopy.quantum``).
    best: Enrichment | None = None
    best_len = -1
    for key, enr in _BY_MODULE.items():
        if (mod == key or mod.startswith(key + ".")) and len(key) > best_len:
            best, best_len = enr, len(key)
    return best if best is not None else default


__all__ = ["enrichment_for"]
