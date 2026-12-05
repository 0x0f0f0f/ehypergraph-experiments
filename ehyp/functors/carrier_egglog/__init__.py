"""
``ehyp.functors.carrier_egglog`` — egglog source emitter.

# === EGGLOG EMITTER — source generation, no PyO3 ===
# Walks a theory's rules + a diagram pair, emits egglog source code, runs it via the
# installed `egglog` CLI as a subprocess. Used as a differential oracle: the carrier's
# verdict on (lhs == rhs) under a theory is cross-checked against egglog's verdict on
# the emitted source. Coarity-1 only.
#
# References: egglog (github.com/egraphs-good/egglog) — the language + execution model;
#             SEMANTICS §10.2 (fixpoint); [zhang-2023-egglog].

Roles: a ``Rule`` becomes a ``(rewrite lhs rhs)`` form (PROGRAM); diagrams become
egglog ``let`` bindings of constructor applications (DATUM); ``(check (= a b))`` gives
egglog's verdict (PROOF), compared against the carrier's.
"""
from ehyp.functors.carrier_egglog._emit import emit_egglog
from ehyp.functors.carrier_egglog._runner import (
    check_egglog_available,
    run_egglog,
)

__all__ = ["emit_egglog", "run_egglog", "check_egglog_available"]
