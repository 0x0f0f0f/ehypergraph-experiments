"""
``tests/_lean.py`` — thin test-side wrapper around
:mod:`ehyp.functors.carrier_as_proof_lean` (`ARCHITECTURE.md §4.3.d`).

The functor owns both verbs (emit + check); this module exposes
:func:`lean_check` for notebooks that want a single call returning the
source and the kernel verdict in one shot. The source is always emitted so the
notebook can display it before the verdict, regardless of whether the live
gate is on.
"""
from __future__ import annotations

from typing import Any, Optional, Tuple

from discopy.monoidal import Id, Ty

from ehyp.functors.carrier_as_proof_lean import (
    check, emit, lean_available, to_source,
)


def _doctrine_name(doctrine: Any) -> str:
    """Coerce the doctrine handle into a string name for the Lean emitter."""
    if isinstance(doctrine, str):
        return doctrine.lower()
    name = getattr(doctrine, "name", None) or getattr(doctrine, "__name__", None)
    return str(name).lower() if name else "monoidal"


def lean_check(outcome, *, doctrine) -> Tuple[str, Optional[bool]]:
    """Return ``(emitted Lean source, kernel verdict | None)`` in one call.

    Notebooks display the source before consulting the verdict.

    Experimental: the harness ``Outcome`` is not yet threaded into the Lean
    export, so this emits a *placeholder* theorem (``Id(Ty()) = Id(Ty())``)
    marked ``DRAFT``. The kernel verdict therefore says nothing about the
    outcome's proof."""
    placeholder = Id(Ty())
    file_node = emit(
        "harness_placeholder",
        doctrine=_doctrine_name(doctrine),
        lhs=placeholder, rhs=placeholder,
    )
    source = to_source(file_node)
    # Always include a DRAFT marker so the harness unit test can spot the
    # placeholder explicitly.
    if "DRAFT" not in source:
        source = "-- DRAFT placeholder theorem (proof export not implemented)\n" + source
    return source, check(source)


__all__ = ["lean_available", "lean_check"]
