"""
``ehyp.functors`` — the bridges (`ARCHITECTURE.md §4.3`).

The **only** place a numpy/numba object becomes a Python/discopy object (and
back). One package per functor; this top-level package re-exports the main
verbs.

``diagram_carrier``       — lowering (numpy entry)
``carrier_diagram``       — extraction (numpy exit)
``carrier_matcher``       — interpreted theory matcher (late-bound plug)
``carrier_as_proof_lean`` — Lean source export of proofs
``carrier_egglog``        — egglog source emitter (the only external-engine emitter)
"""

from ehyp.functors._enrichment_for import enrichment_for
from ehyp.functors.diagram_carrier import lower, lower_rule, lower_theory
from ehyp.functors.carrier_matcher import (
    compile_matcher,
    make_congruence_checker,
    make_ruleapp_checker,
    saturate_with_theory,
)
from ehyp.functors.carrier_diagram import extract_diagram, extract_to_diagram
from ehyp.functors.proof_replay import (
    ReplayChain,
    ReplayStep,
    forward_replay,
    saturate_destructive,
)
from ehyp.functors.carrier_egglog import (
    check_egglog_available,
    emit_egglog,
    run_egglog,
)

# Install the discopy render backend on core.Proof (the late-bound plug — core
# never imports functors). After this, Proof.draw()/.replay()/mimebundle work.
from ehyp.functors import proof_render as _proof_render

_proof_render.install()

# Install the store-coupled verify-hook builder on core.Proof so
# Proof.verify() auto-supplies independent checkers (check_congruence / check_ruleapp)
# from its carrier — verification is not the same authority as the verdict.
from ehyp.core.proof import set_verify_backend as _set_verify_backend
from ehyp.functors.carrier_matcher import verify_hooks_for as _verify_hooks_for

_set_verify_backend(_verify_hooks_for)

__all__ = [
    "enrichment_for",
    "lower", "lower_rule", "lower_theory",
    "compile_matcher", "saturate_with_theory", "make_ruleapp_checker",
    "make_congruence_checker",
    "extract_diagram", "extract_to_diagram",
    "forward_replay", "saturate_destructive", "ReplayChain", "ReplayStep",
    "emit_egglog", "run_egglog", "check_egglog_available",
]
