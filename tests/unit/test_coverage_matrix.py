"""The coverage-matrix gate.

ONE generic engine path (``prove`` → lower → saturate → verdict → ``Proof.verify``),
swept across the whole doctrine matrix × proofs-on/off. Every cell must pass on
the same generic path — there is no doctrine branch, no enum, no ``if doctrine ==``
anywhere in the engine; the enrichment (its abstract groups + canonizers) is the only
thing that varies. This is the acceptance witness for "one algorithm, parameterised by
the abstract enrichment".
"""
from __future__ import annotations

import importlib

import pytest

from ehyp.functors import enrichment_for
from tests._harness import prove

# Every doctrine that ships a `theories.<name>.axioms` (the group-theoretic ladder from
# planar monoidal up through ZX / braided / ribbon — coarity>1, point-free throughout).
DOCTRINES = [
    "monoidal", "symmetric", "braided", "balanced", "cartesian", "markov",
    "traced", "compact_closed", "closed", "rigid", "pivotal", "ribbon",
    "hypergraph", "frobenius", "ssfa", "hopf", "interacting_s_hopf", "zx",
]


@pytest.mark.parametrize("proofs", [True, False], ids=["proofs_on", "proofs_off"])
@pytest.mark.parametrize("doctrine", DOCTRINES)
def test_generic_path_proves_every_doctrine(doctrine, proofs):
    """The representative axiom of each doctrine proves through the one generic path,
    with proofs on AND off, and (proofs on) the resulting Proof verifies independently
    (folding its (σ,v) labels via the enrichment groups)."""
    axioms = importlib.import_module(f"ehyp.theories.{doctrine}").axioms
    rep = axioms.rules[0]
    out = prove(rep.lhs, rep.rhs, axioms,
                doctrine=enrichment_for(rep.lhs), proofs=proofs)
    assert out.verdict is True, f"{doctrine}: generic path failed to prove {rep.name}"
    if proofs and out.proof is not None:
        assert out.proof.verify() is True, f"{doctrine}: proof fails independent replay"
