"""
``carrier_as_proof_lean._functor_doctrine`` — ``F_doctrine : str → LeanFile``.

Trivially functorial: looks up the per-doctrine header and yields an
empty LeanFile whose ``imports`` come from the header. Theorems are added
by composition with the term/proof functors' outputs."""
from __future__ import annotations

from ehyp.functors.carrier_as_proof_lean._doctrine_table import header_for
from ehyp.functors.carrier_as_proof_lean._lean_cat import LeanFile


def f_doctrine(doctrine_name: str) -> LeanFile:
    """Map a doctrine name → an initial ``LeanFile`` carrying its header
    imports. Subsequent ``+`` with theorem files accumulates."""
    header = header_for(doctrine_name)
    return LeanFile(imports=header.imports)


__all__ = ["f_doctrine"]
