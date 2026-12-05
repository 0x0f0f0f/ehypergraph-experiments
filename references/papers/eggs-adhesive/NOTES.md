---
type: paper
key: biondo-2025-eggs-adhesive
title: "EGGs are adhesive!"
authors: [Biondo, Castelnovo, Gadducci]
year: 2025
venue: "arXiv preprint"
arxiv: "2503.13678"
url: "https://arxiv.org/abs/2503.13678"
slug: eggs-adhesive
summary: >
  Shows that e-graphs (EGGs) — acyclic term graphs with a congruence-closed node
  equivalence — form an M-adhesive category EG for a suitable class M of
  monomorphisms. Equality-saturation steps become DPO rules whose left-hand side
  is an identity (always in M), so the M-adhesive framework yields concurrency,
  confluence, and parallelism results directly.
consult_for: >
  Grounding DPO rewriting on e-graphs categorically (not implemented in the e-hyp engine):
  the M-adhesive setting EG for rule application, commutation of concurrent
  updates, negative application conditions, and the concrete node-equivalenced
  complement to Tiurin et al.'s e-hypergraphs.
---

# EGGs are adhesive!

**Cite as:** Biondo et al. (2025), *EGGs are adhesive!* · **arXiv:** [2503.13678](https://arxiv.org/abs/2503.13678) · **Source:** see `SOURCE.md`

> **Companion to equivalence hypergraphs.**
> This paper is the companion/complement to Tiurin et al. 2406.15882 (`references/papers/e-hypergraphs/`).
> Both papers characterize e-graphs categorically via DPO rewriting on hypergraphs with equivalence.
> They take different routes: Tiurin et al. use SMC enrichment over semilattices; this paper uses
> M-adhesive category theory on concrete node-equivalenced hypergraphs. They explicitly compare
> in the conclusions and flag the two approaches as "related yet quite different."
> Read together with `papers/e-hypergraphs/` whenever DPO rewriting on e-graphs is in scope.

## TL;DR

E-graphs (EGGs), defined as acyclic term graphs with a congruence-closed node equivalence, form an
M-adhesive category (denoted `EG`) for a suitable class M of monomorphisms. Equality-saturation
rewriting steps are DPO rules whose left-hand side is an identity (hence always in M), and the
M-adhesive framework then gives concurrency, confluence, and parallelism results directly.

## When to consult this paper

- When implementing **DPO rewriting on e-graphs** (not implemented in the e-hyp engine): the category `EG`
  and its M-class `T_Sigma` are the precise categorical setting for rule application.
- When asking whether **two concurrent EGG updates commute** (parallelism / confluence): the Van
  Kampen condition from M-adhesivity answers this.
- When comparing with `papers/e-hypergraphs/` (Tiurin et al.): this paper provides the
  "down-to-earth" concrete node-equivalenced route vs. the SMC-enrichment route.
- When working on **negative application conditions** for EGG rules (e.g., preventing repeated
  equality-saturation steps from re-firing): Section 6 spells out the NAC construction.
- When considering **hierarchical EGGs** (future direction): Section 7 explicitly says the
  machinery generalizes to hierarchical hypergraphs, relevant to sandboxing / encapsulation.

## Key contributions

1. **Hypergraphs with equivalence (EqHyp) are Pb-adhesive.** EqHyp is defined as hypergraphs
   `(E, V, Q, s, t, q)` where `q: V ↠ Q` is the quotient (eclass) map. The class `Pb` of
   regular monos whose `(V → Q)` square is a pullback makes EqHyp Pb-adhesive (Corollary 4.15).

2. **Term graphs with equivalence (EqTG_Sigma) are T-adhesive.** A term graph with equivalence
   additionally requires the target map `t` to be mono. The class `T` of all-injective morphisms
   where `(V_G → Q_G → Q_H ← V_H)` is a pullback makes EqTG_Sigma T-adhesive (Corollary 4.25).

3. **E-hypergraphs (GEqHyp / `egg`) are ePb-adhesive.** An e-hypergraph adds the congruence
   closure condition: if two hyperedges have equivalent sources (under `q*∘s`), their targets
   must also be equivalent (under `q*∘t`). This is the algebraic encoding of EGG's closure under
   operator application (Corollary 5.5 / 5.9).

4. **E-term graphs (EG, a.k.a. EGGs proper) are T_Sigma-adhesive.** The main theorem
   (Corollary 5.15). EGG optimisation steps are DPO rules `L ← L → R` with identity left-hand
   side (always in M), regular-mono right-hand side (Pb_Sigma). Rules may carry negative
   application conditions to prevent re-firing.

5. **Explicit comparison with Tiurin et al. (e-hypergraphs, 2406.15882).** The authors note
   both approaches use string diagrams / hypergraphs for EGGs, but Tiurin et al. work in SMC
   enriched over semilattices (more general, lifts to non-Set base), while this paper works with
   concrete node equivalences (directly matches the Detlefs-Nelson-Saxe / egg presentation).
   Only this paper guarantees M-adhesivity, which is needed to apply the full DPO toolbox.

## Method

### Category hierarchy

The paper builds a tower of categories (Section 5, Remark 5.12), each a full subcategory:

```
EG ↪ GEqHyp_Sigma ↪ GEqHyp ↪ EqHyp
  ↪ EqTG_Sigma    ↪ EqHyp_Sigma
       ↪ TG_Sigma ↪ Hyp_Sigma ↪ Hyp
```

### Key definitions (from `src/finalArxiv.tex`)

**Hypergraph with equivalence** (Definition 4.1):
```latex
\mathcal{G} = (E_\mathcal{G}, V_{\mathcal{G}}, Q_\mathcal{G}, s_\mathcal{G}, t_\mathcal{G}, q_\mathcal{G})
```
where `q_G: V_G ↠ Q_G` is the quotient (eclass) map (surjection). A morphism is a triple
`(h_E, h_V, h_Q)` commuting with s, t, and q. Morphisms are uniquely determined by their first
two components (since q is epi).

**E-hypergraph** (Definition 5.1 in v1 / Definition in `\egg` subsection of LaTeX):
```latex
\mathcal{G} = (E, V, Q, s, t, q) \text{ is an e-hypergraph if }
q^\star \circ t \circ \pi_1 = q^\star \circ t \circ \pi_2
```
where `(S, pi_1, pi_2)` is the kernel pair of `q* ∘ s`. In plain terms: if two hyperedges have
the same eclass-sequence of sources, they have the same eclass-sequence of targets — congruence
closure encoded categorically.

**Class Pb** (Definition 4.10): regular monos `(h_E, h_V, h_Q)` in EqHyp such that the square
```
V_G --q_G--> Q_G
|h_V|        |h_Q|
V_H --q_H--> Q_H
```
is a pullback. Intuitively: the mono respects the equivalence structure, injecting eclasses faithfully.

**DPO rules for EGGs** (Section 6): spans `L ← L → R` with identity left component (hence
always in M). The right-hand side is a regular mono (adds nodes + edges, links them via new
eclass memberships) but may not be in Pb_Sigma (it extends equivalences). NACs prevent re-firing.

### Adhesivity criterion used

The key lifting criterion is Proposition 2.4 (from Castelnovo-Gadducci-Miculan TCS 2024):
functors preserving pushouts/pullbacks lift adhesivity along comma/slice constructions. The proof
strategy throughout is: express the category as a comma category (e.g. `Hyp ≅ id_Set ↓ prod*`),
invoke closure properties of adhesive categories under these constructions.

### Characterization of monos (Corollary 4.19, key for implementation)

In EqHyp_Sigma:
- `(h_E, h_V, h_Q)` is **mono** iff `h_E` and `h_V` are injective (Q component is forced by the epi q).
- `(h_E, h_V, h_Q)` is **regular mono** iff all three components are injective.

## Assumptions & limitations

- **Acyclicity is separate.** The adhesivity results hold for all hypergraphs (including cyclic ones).
  Acyclicity is discussed informally (Section 6) but not built into the categorical structure — it
  must be maintained as an invariant by the implementation.
- **Right-hand side not in Pb_Sigma.** EGG rules are "left-linear" (identity LHS) but their RHS
  is a regular mono, not a Pb_Sigma arrow. This means full adhesive rewriting theory (parallelism
  of two rules with non-identity LHS) requires further work; the paper defers this to future work
  on left-linear rewriting in M-adhesive categories (Baldan-Castelnovo-Corradini-Gadducci 2024).
- **Set-based only.** Works over Set. Tiurin et al. (e-hypergraphs) generalise to arbitrary base
  categories (e.g. enriched/higher-categorical settings).
- **No implementation.** Purely theoretical; no algorithm or data structure is proposed.

## Open questions / things to verify

- How do the two adhesive structures (Pb_Sigma from this paper vs. the EDPOI structure from
  Tiurin et al.) relate concretely when both are applied to the same EGG?
- The paper defers: can parallelism/causality of EGG updates be derived from T_Sigma-adhesivity?
  This is the key DPO payoff a DPO extension of the e-hyp engine would want.
- Hierarchical EGGs (Section 7 future work): does the machinery extend to Ghica–Zanasi
  hierarchical hypergraphs? Relevant to encapsulation/sandboxing.
- The NAC construction (Section 6) — does it interact cleanly with seminaive-style incremental
  evaluation?

## References to follow up

- **Tiurin et al. 2406.15882** — "Equivalence Hypergraphs: DPO Rewriting for Monoidal E-Graphs"
  (`papers/e-hypergraphs/`): the sibling paper using SMC enrichment. Read together.
- **Castelnovo, Gadducci, Miculan, TCS 2024** — "A simple criterion for M,N-adhesivity": the
  key lifting criterion used throughout (ref [10] in the paper).
- **Baldan, Castelnovo, Corradini, Gadducci, CONCUR 2024** — "Left-linear rewriting in adhesive
  categories" (ref [3]): the open problem for non-identity LHS rules.
- **Bonchi et al., JACM 2022** — "String Diagram Rewrite Theory I" (`papers/bonchi-string-diagrams-i/`):
  the Frobenius/DPOI framework this paper sits adjacent to.
- **Detlefs, Nelson, Saxe, JACM 2005** — original "Simplify" e-graph paper (ref [13]).

## File map

- `alphaxiv.md` — readable full text (NOTES.md base)
- `paper.html` — arXiv HTML (sparse; not the primary math source)
- `src/finalArxiv.tex` — LaTeX source: all definitions, TikZ diagrams, proofs (2995 lines)
- `src/hypergraph.tikzdefs`, `src/hypergraph.tikzstyles`, `src/tikzit.sty` — TikZ diagram styles
- `SOURCE.md` — provenance
- `arxiv-id.txt` — for re-fetching
- `metadata.atom` — arXiv API metadata
