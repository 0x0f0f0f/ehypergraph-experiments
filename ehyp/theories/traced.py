"""
``traced`` — intended: monoidal + a trace ``Tr_X(f : A⊗X → B⊗X) : A → B``.

Status: stub. ``axioms`` is the monoidal theory unchanged; no trace axiom is stated
(the trace takes a morphism argument, and the authoring surface has no higher-order
``Tr_X(f)`` hole). Yanking and vanishing are checked only at the test level
(``tests/theories/traced.py``), on ``discopy.symmetric`` diagrams under the
``SYMMETRIC`` enrichment, which absorbs the trace as a feedback loop.

Authored with ``bind(discopy.traced)``.

Cite: ``[joyal-street-verity-1996]``; mathlib ``CategoryTheory.Traced``.
"""
from __future__ import annotations

import discopy.traced as tr

from ehyp.rewrite import Theory, bind
from ehyp.theories.monoidal import axioms as _monoidal_axioms

R = bind(tr)

# Not yet stated: the trace axioms (vanishing, superposing, yanking, sliding), which
# need a higher-order trace encoding (a ``Tr_X(f)`` morphism hole). Yanking and
# vanishing hold only through the SYMMETRIC enrichment's trace absorption.

axioms: Theory = _monoidal_axioms | R.theory(name="traced")

__all__ = ["axioms", "R"]
