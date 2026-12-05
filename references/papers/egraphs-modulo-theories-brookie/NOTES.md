---
type: paper
key: brookie-2026-egraphs-modulo-theories
title: "E-graphs modulo theories"
authors: [Brookie]
year: 2026
venue: "EGRAPHS 2026"
url: "https://pldi26.sigplan.org/details/egraphs-2026-papers/6/E-graphs-modulo-theories"
slug: egraphs-modulo-theories-brookie
summary: >
  Develops "E-graphs modulo theories" to tame combinatorial explosion for theories with associative and
  commutative (AC) operators, connecting the design to the word problem — which for AC is solvable by
  Buchberger's algorithm (Gröbner bases) — as the foundation for plugging fast, theory-specific
  normalization into e-graphs.
consult_for: >
  The theory-solver view of the AC/canonizer rung (word problem ⇒ Buchberger/Gröbner) — the abstract,
  complexity-grounded companion to Zucker's Omelets/EMT and to our canonizer ladder (AC → … → Gröbner).
---

# E-graphs modulo theories

**Cite as:** Brookie (2026), *E-graphs modulo theories* · **EGRAPHS 2026** · **Source:** see `SOURCE.md`

> **Provenance caveat.** Entry from the EGRAPHS 2026 program abstract only — no attachment on the
> conference site and no arXiv preprint when this note was written. Note: this is distinct from
> [zucker-2025-omelets-onions] ("Omelets Need Onions", slug `omelets-onions`);
> this Brookie entry lives at slug `egraphs-modulo-theories-brookie`.

## Abstract (verbatim, from the program page)

> We develop the notion of E-graphs modulo theories to handle well-known cases of combinatorial explosion
> when running equality saturation for theories including associative and commutative (AC) operators. We
> connect this to the well-studied word problem, which can be solved for AC with Buchberger's algorithm;
> this gives a foundation for integrating fast theory-specific methods into E-graphs.

## When to consult this paper (for e-hyp engine)

- **The word-problem framing of the canonizer ladder.** The canonizer ladder in
  `ehyp/core/_canonizer.py` (AC → spider → snake → LinAlg → Polynomial; the last two not implemented)
  amounts to "solve the theory's word problem inside the e-graph"; this paper grounds the AC rung in
  Buchberger/Gröbner and the classical word-problem complexity results. Complements Zucker's *Omelets
  Need Onions* [zucker-2025-omelets-onions] (the semantic-e-id / generalised-UF recipe) with the
  decision-procedure/complexity angle.
- Relevant to any decision about which theory rungs get a native normalizer vs. explicit rules.

## Open questions / things to verify (once the full text is available)

- The exact EMT interface proposed (vs. Zucker's `create/eq/fresh/canon/assert_eq`).
- Which theories beyond AC are covered, and where Buchberger is invoked in the saturation loop.

## References to follow up

- Zucker (2025), *Omelets Need Onions* [zucker-2025-omelets-onions].
- Rosin, Ullrich & Hack (2026), *Associativity and Commutativity in Equality Saturation*
  [rosin-2026-ac-equality-saturation]; Delmas (2026), semi-persistent native-AC engine
  [delmas-2026-semi-persistent-egraph].

## File map

- `source-url.txt` — the EGRAPHS 2026 details page (abstract source)
- `SOURCE.md` — provenance (abstract-only)
