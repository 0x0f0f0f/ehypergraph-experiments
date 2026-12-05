---
type: paper
key: altenkirch-neumann-2024-synthetic-1-cats-dtt
title: "Synthetic 1-Categories in Directed Type Theory"
authors: [Altenkirch, Neumann]
year: 2024
venue: "arXiv preprint (Oct 2024)"
arxiv: "2410.19520"
url: "https://arxiv.org/abs/2410.19520"
slug: synthetic-1-cats-dtt
summary: >
  Directed type theory of the category model — types are (synthetic)
  categories. Modalities for variance + a powerful directed-J rule
  capable of proving results about arbitrary hom-type terms. Expressed
  in generalized algebraic theories (GATs) → admits a syntactic model
  by construction. Stepping stone toward directed higher observational
  type theory.
consult_for: >
  Reading the carrier as a synthetic category rather than a model of one
  (`docs/SEMANTICS.md` §3); the directed-J via modal variance
  (`docs/SEMANTICS.md` §6.4); directed higher observational type theory
  as a possible future target.
---

# Synthetic 1-Categories in Directed Type Theory

**arXiv:** 2410.19520 · **Authors:** Altenkirch, Neumann · **Source:** see SOURCE.md

## TL;DR

DTT where every type **is** a category (objects + a hom-functor). Modal
variance discipline + directed-J that handles arbitrary hom-type terms
(not just `refl`). All in generalized algebraic theories (GAT) → automatic
syntactic model. Stepping stone toward directed-HOTT.

## When to consult

- **Carrier as synthetic category.** The columnar carrier can be read
  as a synthetic category — its objects are wires (0-cells), its
  hom-cells live one grade up (`docs/SEMANTICS.md` §3). This paper
  supplies the type-theoretic reading.
- **Directed J.** Powerful enough to eliminate over arbitrary
  $p : \mathrm{Hom}_A(a, b)$, not just $\mathrm{refl}_a$ — the strength
  a directed congruence / Hom-elimination rule needs
  (`docs/SEMANTICS.md` §6.4).
- **Open direction.** Directed higher observational type theory is a
  candidate type theory for the carrier's higher grades.

## Key contributions

1. **Categorical-model DTT.** Types $A : \mathcal{U}$ interpret as
   objects $A \in \mathbf{Cat}$ w/ explicit hom-functor.
2. **Modal variance.** Variables tagged $+, -, *$ — modal-style; the
   modality dictates how morphisms transport.
3. **Powerful directed-J.** Eliminates over arbitrary hom-terms, not
   just reflexive identities — the strength a directed congruence rule needs.
4. **GAT presentation.** Auto-existence of syntactic model.

## Connection to the e-hyp engine calculus

Reading (not a proved correspondence): the carrier $G$ stores the
syntactic model of a directed type theory whose closed types are the
generators (objects + boxes + step cells).

## File map

- `alphaxiv.md`, `paper.html`, `metadata.atom`, `arxiv-id.txt`
