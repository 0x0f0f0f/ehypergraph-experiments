"""
``ribbon`` — intended: pivotal + balanced (braid, twist and duals, coherently).

Status: stub. ``axioms`` is the pivotal theory unchanged: no braid laws, no twist
laws, and no ribbon coherence ``θ_{A^l} = (θ_A)^l`` (that needs a dual functor on
boxes, which the authoring surface cannot express). ``THETA_A``/``THETA_AL`` are
exported ``HoleBox`` twist placeholders that no axiom mentions.

Authored with ``bind(discopy.ribbon)``. Carrier ``Enrichment`` ``RIBBON`` (OUT tier):
braid and twist would be genuine cells; only the planar snake is absorbed at lowering.

Cite: ``[selinger]``; mathlib ``CategoryTheory.Ribbon``.
"""
from __future__ import annotations

import discopy.ribbon as rb

from ehyp.rewrite import Theory, bind
from ehyp.theories.pivotal import axioms as _pivotal_axioms

R = bind(rb)

# Concrete object — the dual ``A.l`` escapes the ``VarTy`` subclass.
A = rb.Ty("A")

THETA_A = R.HoleBox("twist", A, A)
THETA_AL = R.HoleBox("twist", A.l, A.l)

# The coherence law ``θ_{A^l} == (θ_A)^l`` needs a dual functor on boxes, which the
# authoring surface does not express; braid/twist laws are not stated either, so
# ``axioms`` is pivotal unchanged.

axioms: Theory = _pivotal_axioms | R.theory(name="ribbon")

__all__ = ["axioms", "R", "THETA_A", "THETA_AL"]
