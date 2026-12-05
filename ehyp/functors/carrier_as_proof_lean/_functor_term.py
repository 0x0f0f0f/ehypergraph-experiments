"""
``carrier_as_proof_lean._functor_term`` — ``F_term : Diagram → LeanTerm``.

Strict monoidal functor preserving ``>>`` and ``@``. The composition is
emitted left-to-right (diagrammatic order, matching discopy's ``>>``)."""
from __future__ import annotations

from discopy.monoidal import Box, Diagram

from ehyp.functors.carrier_as_proof_lean._functor_type import f_type
from ehyp.functors.carrier_as_proof_lean._lean_cat import LeanTerm
from ehyp.functors.carrier_as_proof_lean._signature import Signature


def _box_to_term(box: Box, sig: Signature) -> LeanTerm:
    return LeanTerm(
        kind="box", name=sig.name_of_box(box),
        dom=f_type(box.dom, sig),
        cod=f_type(box.cod, sig),
    )


def _id_term(ty, sig: Signature) -> LeanTerm:
    lty = f_type(ty, sig)
    return LeanTerm(kind="id", dom=lty, cod=lty)


def f_term(diagram: Diagram, sig: Signature) -> LeanTerm:
    """The term functor.

    Functor laws (verified in tests):
      * ``f_term(id_X) = LeanTerm(kind="id", dom=cod=F_type(X))``
      * ``f_term(f >> g) = f_term(f) >> f_term(g)``
      * ``f_term(f @ g) = f_term(f) @ f_term(g)``
    """
    if not diagram.boxes:
        return _id_term(diagram.dom, sig)

    # Walk left-to-right via layers when available; fall back to bare
    # boxes (no surrounding identities) when discopy's ``inside`` is not
    # present on this particular diagram class.
    try:
        layers = list(diagram.inside)
    except AttributeError:
        layers = None

    if layers:
        result: LeanTerm | None = None
        for layer in layers:
            left_ty, box, right_ty = layer
            slab_dom = f_type(left_ty, sig) @ f_type(box.dom, sig) @ f_type(right_ty, sig)
            slab_cod = f_type(left_ty, sig) @ f_type(box.cod, sig) @ f_type(right_ty, sig)
            slab = LeanTerm(
                kind="tensor", dom=slab_dom, cod=slab_cod,
                components=(
                    _id_term(left_ty, sig),
                    _box_to_term(box, sig),
                    _id_term(right_ty, sig),
                ),
            )
            result = slab if result is None else result >> slab
        assert result is not None
        return result

    # No layered structure available — straight box composition.
    result = _box_to_term(diagram.boxes[0], sig)
    for box in diagram.boxes[1:]:
        result = result >> _box_to_term(box, sig)
    return result


__all__ = ["f_term"]
