"""
``ehyp.core._mutability`` — ``@immutable_option`` decorator.

# === SEMANTICS §14.1 PROGRAM/DATUM/PROOF INVALIDATION TOGGLE ===
# Every mutable ``Carrier`` operation gets one central kwarg, ``immutable: bool
# = False``. Default False = mutate in place (PROGRAM and DATUM are the same
# row in the same step — the additive engine's normal mode). True = shallow-
# copy the carrier first; original untouched.
#
# Use cases per SEMANTICS §14.1:
#   * Meta-saturation : pass through immutable=True so PROGRAM (theory cell)
#     is not mutated by DATUM (the saturate that rewrites itself).
#   * Concurrency / multi-core : same — each worker gets a snapshot.
#   * Meta-theoretic uses (proof-of-soundness contexts) : same.
#
# Mechanism: the wrapper does ``self = copy.copy(self)`` when ``immutable=True``
# and then calls the method; otherwise it calls the method on ``self`` directly.
#
# Cite: SEMANTICS.md §14.1 (homoiconicity, PROGRAM/DATUM/PROOF).
"""
from __future__ import annotations

import copy
import inspect
from functools import wraps
from typing import Callable, TypeVar

_T = TypeVar("_T")


def immutable_option(fn: Callable[..., _T]) -> Callable[..., _T]:
    """Add an ``immutable: bool = False`` kwarg to a mutable ``Carrier`` method.

    Default ``immutable=False`` ⇒ mutate ``self`` in place (PROGRAM/DATUM in
    the same step is fine for additive engines).
    ``immutable=True``  ⇒ shallow-copy ``self`` first; the original is
    untouched (SEMANTICS §14.1 PROGRAM-role guarantee for meta-saturation /
    concurrent / multi-core / meta-theoretic uses).

    The shallow copy is intentional: numpy buffers inside the store are
    shared by reference. If the wrapped method only **appends** to those
    buffers (the additive case), the copy's appends do not touch the
    original. If the wrapped method ever **rewrites** existing rows in
    place (destructive WRITE), the caller must pass ``immutable=True`` and the
    Carrier must deep-copy the affected shard before mutation.
    TODO: copy-on-write of the affected shard buffers for destructive WRITE.

    The decorated method always returns whatever ``fn`` returns; when
    ``immutable=True`` the returned object may include the new carrier
    (callers must read it from the return value).
    """

    @wraps(fn)
    def wrapper(self, *args, immutable: bool = False, **kwargs):
        if immutable:
            self = copy.copy(self)
        return fn(self, *args, **kwargs)

    # Surface ``immutable`` as a keyword-only parameter so introspection
    # sees the full effective signature.
    orig_sig = inspect.signature(fn)
    new_params = list(orig_sig.parameters.values())
    new_params.append(
        inspect.Parameter(
            "immutable",
            inspect.Parameter.KEYWORD_ONLY,
            default=False,
            annotation=bool,
        )
    )
    wrapper.__signature__ = orig_sig.replace(parameters=new_params)
    return wrapper


__all__ = ["immutable_option"]
