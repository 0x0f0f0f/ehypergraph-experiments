"""
``ehyp.core._read`` — the late-bound matcher plug.

READ_r = Hom_{ECom^conv_E}(L_r, -) (SEMANTICS.md §11). The interpreted matcher
(``functors/carrier_matcher/_ematch``) is the representable; ``core`` never imports
the functor — the matcher object is placed in ``carrier.matcher_cache`` by
``functors.carrier_matcher.compile_matcher`` and reached late-bound from
``Carrier.saturate``. Rule selection (the ``mask``) lives in the matcher, not core.

This module is the seam (the plug), not the routing: ``read`` was a two-line
delegate and now lives inline in ``Carrier.saturate``. What remains here is the
``matcher-unwired`` error — an unwired matcher for a lowered theory is a blocker to
report, never silently a fixpoint.
"""
from __future__ import annotations

from typing import Callable


class MatcherCache:
    """[DEF] Late-bound matcher plug: ``theory_gid → matcher`` filled by the functor
    layer (``functors.carrier_matcher``) with an interpreted ``run(carrier)`` matcher.
    Raising on a missing entry keeps ``matcher-unwired`` a loud blocker, not a silent
    no-op fixpoint."""

    def __init__(self) -> None:
        self._cache: dict[int, Callable] = {}

    def __getitem__(self, theory_gid: int) -> Callable:
        if theory_gid not in self._cache:
            raise NotImplementedError(
                f"matcher-unwired: no callable for theory_gid={theory_gid}. "
                "functors/carrier_matcher has not provided one yet."
            )
        return self._cache[theory_gid]

    def __setitem__(self, theory_gid: int, callable_: Callable) -> None:
        self._cache[theory_gid] = callable_

    def __contains__(self, theory_gid: int) -> bool:
        return theory_gid in self._cache


__all__ = ["MatcherCache"]
