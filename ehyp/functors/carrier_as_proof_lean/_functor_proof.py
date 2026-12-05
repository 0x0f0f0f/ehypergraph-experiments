"""
``carrier_as_proof_lean._functor_proof`` — ``F_proof : ProofTree → LeanCalc``.

Functor from a diagram-keyed proof tree into the Lean calc category. Each step
becomes one ``LeanCalcStep`` whose tactic matches the step kind.

The proof tree is built by ``_bridge.replay_to_lean`` from a destructive-replay
``ReplayChain`` (``functors.proof_replay.forward_replay``): ``start_diagram`` is the
goal LHS and each step's ``after_diagram`` is a REAL reconstructed intermediate. An
empty step list (an identity/``rfl`` proof) renders as a single-line calc.
"""
from __future__ import annotations

from dataclasses import dataclass

from discopy.monoidal import Diagram

from ehyp.functors.carrier_as_proof_lean._functor_term import f_term
from ehyp.functors.carrier_as_proof_lean._lean_cat import (
    LeanCalc, LeanCalcStep, LeanTactic,
)
from ehyp.functors.carrier_as_proof_lean._signature import Signature


@dataclass(frozen=True)
class ProofStep:
    """A single Lean-side proof step. ``kind`` ∈ {``"rule_apply"``,
    ``"congruence"``, ``"reflexivity"``}; ``after_diagram`` is the diagram reached
    after this step (a real reconstruction from ``replay_to_lean``); ``rule_name``
    names the rewrite for the ``rw`` tactic."""
    kind: str
    after_diagram: Diagram
    rule_name: str = ""


@dataclass(frozen=True)
class ProofTree:
    """A flat proof tree: starting diagram + ordered steps."""
    start_diagram: Diagram
    steps: tuple[ProofStep, ...] = ()


def _tactic_for_step(step: ProofStep) -> LeanTactic:
    if step.kind == "rule_apply":
        return LeanTactic(name="rw", args=(step.rule_name or "rule",))
    if step.kind == "structural":
        # An absorbed structural law (spider fusion, swap, snake): trivial in the
        # ambient doctrine — emitted as mathlib's coherence-style ``simp``.
        return LeanTactic(name="simp", args=())
    if step.kind == "congruence":
        return LeanTactic(name="congr", args=())
    if step.kind == "reflexivity":
        return LeanTactic(name="rfl", args=())
    raise ValueError(f"unknown proof step kind: {step.kind!r}")


def f_proof(tree: ProofTree, sig: Signature) -> LeanCalc:
    """The proof functor.

    Functor properties:
      * Identity proof tree (empty steps) → ``LeanCalc(head, steps=())``
        which renders as a single-line ``rfl``.
      * Sequential composition of proof trees ⇒ ``.then`` chains preserved.
    """
    head = f_term(tree.start_diagram, sig)
    calc = LeanCalc(head=head)
    for step in tree.steps:
        target = f_term(step.after_diagram, sig)
        calc = calc.then(LeanCalcStep(
            target=target,
            justification=(_tactic_for_step(step),),
        ))
    return calc


__all__ = ["ProofStep", "ProofTree", "f_proof"]
