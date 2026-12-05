"""
``carrier_as_proof_lean._bridge`` — ``ReplayChain`` → Lean ``ProofTree``.

The Lean ``calc`` block is fed EXCLUSIVELY by the destructive-replay reduction
(``functors.proof_replay.forward_replay``): each step's ``after_diagram`` is a REAL,
faithfully-typed discopy diagram reconstructed by reapplying the rewrite in place, NOT
extracted from the additive e-graph. The approach (replay the proof on ``source`` to
recover each step's before/after, render as a ``calc``) is adapted from the predecessor
prototype (not published); here it is driven by the general matcher, so multi-box rules
get true intermediates.

Mapping: every replay step is a destructive rewrite (``rw [rule]``); the canonizer
finish (spider fusion) maps to a ``rw`` too (the absorbed law). The doctrine-header
lemmas (``_doctrine_table``) and the rule names are faithful.
"""
from __future__ import annotations

from ehyp.functors.carrier_as_proof_lean._functor_proof import (
    ProofStep as LeanProofStep,
    ProofTree as LeanProofTree,
)


def replay_to_lean(chain) -> LeanProofTree:
    """Convert a ``functors.proof_replay.ReplayChain`` into a Lean-side ``ProofTree``.

    The ``"start"`` step is the calc head; each later ``ReplayStep`` is one calc line
    whose target is the reconstructed diagram and whose tactic matches the step KIND:
      * ``"rule"``       → ``rule_apply`` → ``rw [name]`` (the explicit firing);
      * ``"structural"`` → ``structural`` → a mathlib coherence tactic (the absorbed
        law is trivial — discharged by ``simp``/``coherence``).
    An empty chain renders as a single ``rfl``."""
    steps_in = list(getattr(chain, "steps", ()) or ())
    if not steps_in:
        return LeanProofTree(start_diagram=getattr(chain, "reached", None), steps=())
    start = steps_in[0].diagram
    lean_kind = {"rule": "rule_apply", "structural": "structural"}
    lean_steps = tuple(
        LeanProofStep(kind=lean_kind.get(s.kind, "rule_apply"),
                      after_diagram=s.diagram, rule_name=s.label)
        for s in steps_in[1:]
    )
    return LeanProofTree(start_diagram=start, steps=lean_steps)


__all__ = ["replay_to_lean"]
