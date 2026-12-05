"""
``ehyp.theories`` — doctrine presentations, authored with ``ehyp.rewrite``
(``bind(<discopy module>)``) over real discopy diagrams.

One file per discopy module, built incrementally by importing the previous rung
(``ARCHITECTURE.md §4.4``). Each module exports ``axioms: Theory`` plus named per-cell
constants, and imports only discopy and ``ehyp.rewrite`` (no ``core``/``functors``).

Two things decide which laws actually hold when a theory is used:

* **Explicit axioms** — the equations listed in ``axioms``; they fire as rewrite rules.
* **The carrier's enrichment** — chosen per doctrine by ``functors.enrichment_for``. It
  absorbs some laws at lowering (swaps, copy/discard, trace) or through canonizers (spider
  fusion, snake yanking, ZX π-commute), so they hold with zero rule firings. With the
  canonizers cleared (explicit mode), or under a weaker enrichment such as ``MONOIDAL``,
  a canonizer-supplied law holds only if it is also a listed axiom.

Several presentations below are therefore partial as stand-alone axiom sets; each module
docstring carries a ``Status:`` line (complete / partial / stub) and says what is missing.

Box holes: ``R.HoleBox("f", A, B)`` lowers to a generator whose op symbol is its name.
The matcher treats wires as pattern variables but box heads as constants, so a law
stated over the hole ``f`` (e.g. a naturality square) fires on boxes named ``f``, not on
arbitrary morphisms; the tests instantiate such laws with same-named boxes.
"""
