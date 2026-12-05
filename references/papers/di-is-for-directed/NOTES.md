---
type: paper
key: laretto-loregian-veltri-2026-di-is-for-directed
title: "Di- is for Directed: First-Order Directed Type Theory via Dinaturality (preprint: Directed equality with dinaturality)"
authors: [Laretto, Loregian, Veltri]
year: 2024
venue: "arXiv preprint v1 (Sep 2024); POPL 2026"
arxiv: "2409.10237"
url: "https://arxiv.org/abs/2409.10237"
slug: di-is-for-directed
summary: >
  Directed type theory whose types are interpreted as (1-)categories and
  directed equality by hom-functors. Central engine: dinaturality. Gives a
  J-rule-style elimination for directed equality with syntactic polarity
  restrictions (no symmetry derivable). Characterizes directed equality as
  a left relative adjoint between dinatural-transformation (para)categories.
  Quantifiers as ends/coends; formal Yoneda, coYoneda, Fubini, Kan
  extension adjointness, presheaf exponentials. Main theorems formalised
  in Agda.
consult_for: >
  docs/SEMANTICS.md §2 (Rosetta reading alongside twisted type theory, via the
  dinaturality lens), §6 (the directed J / Hom-elimination), and the variance
  coordinate G of the enrichment (polarity is a formal statement of the sign).
---

# Directed equality with dinaturality (preprint of "Di- is for Directed")

**arXiv:** 2409.10237 · **Authors:** Laretto, Loregian, Veltri · **Source:** see SOURCE.md

## TL;DR

Types = (1-)categories; directed equality = hom-functor. **Dinaturality**
is the structural principle that licenses an elimination rule analogous
to MLTT's `J` — but with syntactic **polarity** restrictions (positive /
negative / both occurrences of variables) that block symmetry. Directed
equality $=$ left relative adjoint between para-categories of dinatural
transformations. Quantifiers $=$ ends/coends. Formalised in Agda.

## When to consult

- docs/SEMANTICS.md §2 — the cleanest "directed equality $\ne$ symmetric
  equality" semantics outside twisted type theory; cite alongside
  `[chu-north-2026-twisted-type-theory]`, `[neumann-2025-judgmental-dtt]`,
  `[altenkirch-neumann-2024-synthetic-1-cats-dtt]`.
- docs/SEMANTICS.md §6 — the **directed J / Hom-elim** rule, which the spec
  sketches but does not formalise; this paper has typed introduction +
  elimination + computation rules. The spec's Hom-elim corresponds to the
  directed J here.
- Variance dial $G$: "polarity" here is operationalised as syntactic
  occurrence-counting (pos/neg/both). The $\pm$ of our sign coordinate maps
  to this polarity.
- Open question: the adjoint characterisation of directed equality is a
  research-grade hint for the **categorical semantics** of REBUILD as a
  reflector.

## Key contributions

1. **Directed-J / Hom-elim with polarity preconditions.** Symmetry is
   not derivable; transitivity, congruence, transport are.
2. **Directed equality as left relative adjoint** to a contraction
   functor between dinatural-transformation para-categories — pinning
   down the universal property.
3. **End/coend = quantifier.** Universal quantifier as end,
   existential as coend; both adjoint to weakening (precisely the way
   $\forall \dashv \mathrm{weak} \dashv \exists$ in classical FOL).
4. **Worked syntactic proofs of Yoneda, coYoneda, Fubini, Kan
   extensions, presheaf exponentials.**
5. **Agda formalisation** of main theorems — the engineering plausibility
   proof.

## Method (sketch)

Calculus has **judgments** with **polarity contexts**: every variable
in scope is annotated $+$, $-$, or $\pm$ (both). Dinaturality is the
condition $\sigma(f(x), y) = \sigma(x, g(y))$ requiring an explicit
square commute; only terms whose free variables respect polarity admit
the elimination.

For an inhabitant $p : \mathrm{Hom}_A(a, b)$ with $a : A^{op}$, $b : A$
(polarities $-, +$ respectively), the J-rule eliminates over $p$ by
providing the result on $\mathrm{refl}_a$ — **but only if** the goal's
polarity is compatible (variables free in $a$ may not appear positively
in the result; etc.). This blocks the derivation of $b = a$ from
$a = b$, i.e. blocks symmetry.

## Connection to our enrichment $E = (G, h, n, Q)$

The variance group $G$ in our enrichment is _operationalised_ here as a
syntactic polarity. $G = \{+1, -1\}$ corresponds to a 1-bit polarity
annotation; $G = \{+1\}$ (no inverses) corresponds to "positive only"
contexts, which blocks the directed-J's "transport along inverse" reading.

This is the reference to cite for "variance = directedness" being not just a
slogan but a formal property of the type theory's polarity discipline.

## File map

- `alphaxiv.md` — readable full text
- `paper.html` — arXiv HTML (small render — Agda code dominant)
- `metadata.atom` — arXiv metadata
- `arxiv-id.txt`
