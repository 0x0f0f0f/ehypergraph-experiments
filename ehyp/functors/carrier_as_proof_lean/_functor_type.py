"""
``carrier_as_proof_lean._functor_type`` — ``F_type : Ty → LeanType``.

Strict monoidal functor: ``F_type(a @ b) = F_type(a) @ F_type(b)``,
``F_type(Ty()) = LeanType.unit()``.
"""
from __future__ import annotations

from discopy.monoidal import Ty

from ehyp.functors.carrier_as_proof_lean._lean_cat import LeanType
from ehyp.functors.carrier_as_proof_lean._signature import Signature


def f_type(ty: Ty, sig: Signature) -> LeanType:
    """The type functor. Pure: same ``(ty, sig)`` → same ``LeanType``."""
    if len(ty.inside) == 0:
        return LeanType.unit()
    head = LeanType.atom(sig.name_of_obj(ty.inside[0]))
    for ob in ty.inside[1:]:
        head = head @ LeanType.atom(sig.name_of_obj(ob))
    return head


__all__ = ["f_type"]
