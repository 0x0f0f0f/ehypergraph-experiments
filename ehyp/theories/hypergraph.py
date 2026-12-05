"""
``hypergraph`` — intended: frobenius with relaxed monogamy (each wire a possibly
many-to-many hyperedge).

Status: stub. ``axioms`` is the frobenius theory unchanged; nothing hypergraph-specific
is stated. The diagram category of hypergraph diagrams is the frobenius/cospan category
(``discopy.hypergraph`` is a data structure, not a diagram doctrine with a ``Ty``), so
this binds ``discopy.frobenius``. Relaxed monogamy would be an engine-level choice, but
there is no separate hypergraph enrichment: ``functors.enrichment_for`` resolves these
diagrams to ``FROBENIUS``.

Cite: ``[bonchi-2022-string-diagrams-ii]``; ``[tiurin-2024-e-hypergraphs]``.
"""
from __future__ import annotations

import discopy.frobenius as fr

from ehyp.rewrite import Theory, bind
from ehyp.theories.frobenius import axioms as _frobenius_axioms

R = bind(fr)

axioms: Theory = _frobenius_axioms | R.theory(name="hypergraph")

__all__ = ["axioms", "R"]
