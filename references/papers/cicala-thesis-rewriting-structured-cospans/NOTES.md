---
type: paper
key: cicala-2019-thesis-rewriting-cospans
title: "Rewriting Structured Cospans: A Syntax For Open Systems"
authors: [Cicala]
year: 2019
venue: "PhD thesis, University of California Riverside (advisor: John C. Baez)"
arxiv: "1906.05443"
url: "https://arxiv.org/abs/1906.05443"
slug: cicala-thesis-rewriting-structured-cospans
summary: >
  Cicala's PhD thesis introducing DPO rewriting on structured cospans as a syntax for
  compositional open systems. Develops two rewriting styles: fine rewriting (tracks
  intermediate steps, organized in a double category L_FineRewrite) and bold rewriting
  (connected-component equivalence classes, bicategory L_BoldRewrite, a bicategory of
  relations). Key results: L_StrCsp is a topos (enabling DPO rewriting), the fine
  rewrite double category satisfies the interchange law, bold rewriting applied to
  ZX-calculus gives a symmetric monoidal double category witnessing rewrites as squares.
consult_for: >
  When understanding the FULL structured cospan + DPO rewriting theory beyond what the
  2020 paper covers — especially the double-category fine/bold rewriting distinction and
  the ZX-calculus example. Also for the closed-system decomposition chapter. Prefer
  [cicala-2020-rewriting-structured-cospans] for the condensed DPO adhesivity result;
  use this for the broader categorical context and ZX application.
---
# Rewriting Structured Cospans: A Syntax For Open Systems (PhD Thesis)

**arXiv:** 1906.05443 · **Author:** Daniel Cicala (2019) · **Advisor:** John C. Baez, UCR · **Source:** see `SOURCE.md`

## TL;DR

Cicala's PhD thesis: develops a syntax for compositional open systems using **structured cospans** (Baez–Courser) and **DPO rewriting**. Two rewriting styles: **fine rewriting** (tracks intermediate steps; double category ${}^L\mathbf{FineRewrite}$) and **bold rewriting** (equivalence classes; double bicategory ${}^L\mathbf{BoldRewrite}$, a bicategory of relations). Key structural result: ${}^L\mathbf{StrCsp}$ is a topos (enabling local Church–Rosser and concurrency). Applied to ZX-calculus via bold rewriting. Broader and more expository than the 2020 condensed paper.

## Relationship to `[cicala-2020-rewriting-structured-cospans]` (2001.09029)

- **This thesis (1906.05443, 2019):** full dissertation; two rewriting styles; ZX-calculus; closed-system decomposition; 150+ pages with comprehensive introductions.
- **The 2020 paper (2001.09029):** condensed, peer-reviewed; focuses on DPO adhesivity (`L_StrCsp` adhesive/topos under adjunction conditions) and the grammar-language result (Thm 4.16). Drops fine/bold distinction, ZX application, thesis-only chapters.
- **Citation practice:** cite `[cicala-2020-rewriting-structured-cospans]` for DPO foundations; cite `[cicala-2019-thesis-rewriting-cospans]` for fine/bold rewriting or ZX application.

## When to consult this paper

- Understanding the fine vs. bold rewriting distinction for structured cospans (not in the 2020 paper).
- If DPO rewriting on e-hypergraphs (Tiurin et al.) is pursued with interface-preserving rewriting: the double-category treatment here is foundational.
- ZX-calculus and dagger compact symmetric monoidal structure over rewrites.
- Closed-system decomposition chapter (Chapter 5).

## Key contributions

1. **${}^L\mathbf{StrCsp}$ is a topos** (Theorem 8): For any adjunction $L \dashv R$ between topoi, the category of structured cospans is a topos. This is the structural keystone — enables DPO rewriting with its local Church–Rosser and concurrency properties.

2. **Fine rewriting** (Chapter 3): A fine rewrite rule is a span of structured cospans $L_a \to x \leftarrow L_a'$ etc. (up to isomorphism on the apex). Double category ${}^L\mathbf{FineRewrite}$: objects = interface types, horizontal arrows = structured cospans, squares = fine rewrites. Satisfies the interchange law (§3.1, proof is the technical core). Has a compact closed bicategory extraction.

3. **Bold rewriting** (Chapter 4): Connected-component equivalence classes of fine rewrite rules (identifies all spans with apex morphism between them). Double category ${}^L\mathbf{BoldRewrite}$. Key property: ${}^L\mathbf{BoldRewrite}$ is a **bicategory of relations** — bold rewrites compose like relations, not functions. ZX-calculus application: fine rewriting gives a symmetric monoidal double category witnessing ZX diagram equations as squares.

4. **Closed-system decomposition** (Chapter 5): Decomposes closed systems (empty interface) via structured cospans; obtains a structurally inductive view of rewriting.

## Method summary

**Structured cospan** starting data: an adjunction $L : \mathbf{A} \rightleftharpoons \mathbf{X} : R$ where $\mathbf{A}$ has interface types and $\mathbf{X}$ has system types. A structured cospan is $La \xrightarrow{f} x \xleftarrow{g} Lb$ with $x \in \mathbf{X}$ the system and $La, Lb$ the interfaces.

**Composition:** pushout over the shared interface (standard cospan composition). ${}^L\mathbf{Csp}$: compact closed category with objects = interface types, morphisms = structured cospans.

**Rewriting:** DPO in the topos ${}^L\mathbf{StrCsp}$. A rewrite rule = span $\ell \leftarrow k \rightarrow r$ in ${}^L\mathbf{StrCsp}$. Applied via double pushout diagram.

**Fine rule** (tracks intermediate apex): a span of structured cospans $L_a \to x \leftarrow L_a'$ where marked arrows are monic, up to apex isomorphism that makes diagrams commute.

**Bold rule** (forgets intermediate steps): the connected component of a fine rule; two fine rules are equivalent if there is an apex morphism $y \to y'$ making diagrams commute.

## Assumptions & limitations

- $L : \mathbf{A} \to \mathbf{X}$ must be a left adjoint between topoi (not just adhesive categories).
- Fine rewriting tracks too much information for most practical purposes; bold rewriting loses exactness of intermediate steps (they become a bicategory of relations rather than a double category of functions).
- The thesis intentionally does not prove local Church–Rosser or concurrency — those are deferred to future work / Corradini et al.'s DPO theory.

## Open questions / things to verify

- Whether the fine/bold distinction maps cleanly to the e-hyp engine notion of rule application (an e-matching rule firing, not a span of structured cospans).
- ZX-calculus application: does the bold rewriting's bicategory of relations give something useful for recording ZX rewrites (`theories/zx.py`) in the e-hyp engine?
- The thesis mentions that constructing ${}^L\mathbf{StrCsp}$ is functorial in $L$ (Theorem 9) — this suggests DPO rewriting is natural in the functor $L$, which may matter for adapter design.

## Chapter map

- **Ch 0** (Introduction): motivation from open systems theory, monoidal categories, structured cospans syntax.
- **Ch 1**: Structured cospans, ${}^L\mathbf{Csp}$ (compact closed cat), ${}^L\mathbf{StrCsp}$ (topos), double categories, spans.
- **Ch 2**: DPO rewriting theory in topoi (adhesive cats background).
- **Ch 3**: Fine rewriting, ${}^L\mathbf{FineRewrite}$ double category + bicategory.
- **Ch 4**: Bold rewriting, ${}^L\mathbf{BoldRewrite}$, ZX-calculus application.
- **Ch 5**: Closed system decomposition.

## References to follow up

- `[cicala-2020-rewriting-structured-cospans]` — condensed 2020 paper from this thesis.
- Baez & Courser, "Structured Cospans" — original introduction of structured cospans.
- `[tiurin-2024-e-hypergraphs]` — E-hypergraphs; the DPO theory here is foundational for that line of work.
- Coecke & Duncan — ZX-calculus (the application domain of Chapter 4).

## File map

- `alphaxiv.md` — full readable text (entire thesis, 9850 lines)
- `src/thesis-arxiv.tex` — LaTeX source (figures are includegraphics PDF, not TikZ)
- `SOURCE.md` — provenance and relationship to 2001.09029
- `arxiv-id.txt` — for re-fetching
