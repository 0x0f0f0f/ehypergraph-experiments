---
type: paper
key: zhang-2025-destructive-egraph-rewrites
title: "Destructive E-Graph Rewrites"
authors: [Zhang, Wang]
year: 2025
venue: "EGRAPHS '25 (workshop), Seoul"
url: "https://github.com/paulzzy/egg/raw/018d2e081b59f2594fdf07b50b24782d84beff85/egraphs2025.pdf"
slug: destructive-egraph-rewrites
summary: >
  Makes any equality-saturation rewrite destructive: e-match the LHS, then remove
  the redundant top e-node corresponding to the RHS (rather than only adding it),
  followed by a reachability garbage-collection pass. Removal is guarded by
  groundedness (the e-class must still extract at least one term). Mitigates
  "e-graph explosion": up to 3x speed-ups and solves benchmarks that otherwise
  exceed the e-node limit, in egg's math.rs suite. Key tension: explanations
  (proofs) are not supported by the destructive implementation — egg's
  explanations live in a separate e-graph and removed nodes break them.
consult_for: >
  The destructive vs additive rewrite axis: additive = no deletion, destructive =
  delete the redex guarded by groundedness + reachability-GC. Relevant to the
  e-hyp engine's additive vs destructive WRITE modes and to whether proof
  recording survives deletion (open). Read together with eggs-adhesive (DPO
  characterization) and e-hypergraphs.
---

# Destructive E-Graph Rewrites

**Cite as:** Zhang & Wang (2025), *Destructive E-Graph Rewrites* (EGRAPHS '25) · **Source:** see `SOURCE.md` (PDF at the URL above).

## TL;DR

Equality saturation is **non-destructive** by design (the e-graph keeps every equivalent term to avoid local optima), but this causes unbounded **e-graph explosion**. This paper makes a rewrite **destructive**: instead of only *adding* the RHS, e-match the LHS and **remove the redundant top e-node**, then garbage-collect unreachable e-nodes/e-classes. Removal is only performed when the e-graph stays **grounded** (at least one term still extractable). Up to **3x** speed-up; two `math.rs` benchmarks that hit the 1M-node limit complete in <0.03s.

## The algorithm (Listing 1, paraphrased)

For each LHS match, instantiate the RHS top e-node and look up its e-class; if the e-class is still
**grounded** without that e-node (a DFS finds a term avoiding it), remove the e-node from the class and the
hashcons. After all matches, drop e-classes and hashcons entries unreachable from the roots.

## Relevance to the e-hyp engine (design hypotheses)

1. **Destructive = deleting DPO; additive = non-deleting DPO.** This paper's "remove the redundant e-node, GC the unreachable" is the **pushout-complement (delete) + GC** half of a DPO rule with a *deleting* left leg. Biondo et al. (`[biondo-2025-eggs-adhesive]`) prove additive eqsat steps are DPO rules whose **LHS is an identity** (always monic, no deletion); so *additive vs destructive is one DPO axis* — the LHS leg is an identity (additive) or a deleting mono (destructive). Tiurin/Ghica (`[tiurin-2024-e-hypergraphs]`) give the additive side as `G' ↦ G' + R` *inside an e-box* (DPOI, non-destructive).

2. **Two safety side-conditions.** `grounded` (e-class still extractable) and `reachable` (GC) are the **preconditions** a destructive write must check — they are not needed for additive writes (append-only is always grounded).

3. **Explanations under destructive rewriting (open).** The paper states destructive rewrites **do not support explanations** ("explanations use a separate e-graph... removed nodes break them"; future work). The e-hyp engine has a destructive mode (`saturate_destructive` in `functors/proof_replay.py`: reduce to a normal form with size-reducing rules) and keeps proof steps as cells separate from the membership e-nodes (`core/proof.py`). Whether that separation supports destructive rewriting *with* a recorded transcript in general is unverified: a destructive GC must not delete a node still referenced by a proof witness.

## Cross-references

- `[biondo-2025-eggs-adhesive]` — the M-adhesive DPO characterization (additive = identity-LHS DPO).
- `[tiurin-2024-e-hypergraphs]` — the additive `+R`-in-an-e-box (DPOI) side; the e-box.
- `[willsey-2021-egg]` / `[flatt-2022-small-proofs-congruence]` — the baseline egg + the explanation (separate-e-graph) mechanism this paper conflicts with.
