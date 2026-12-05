---
type: paper
key: neumann-2025-judgmental-dtt
title: "A Judgmental Construction of Directed Type Theory"
authors: [Neumann]
year: 2025
venue: "arXiv preprint (Oct 2025)"
arxiv: "2510.17494"
url: "https://arxiv.org/abs/2510.17494"
slug: judgmental-dtt
summary: >
  Reformulates directed type theory as a multi-zone sequent calculus
  (Pfenning-Davies style): two kinds of variables, neutral (general) and
  polar (functorially constrained). Focuses on the lowest-dim case where
  types are synthetic preorders. Develops dual-context categorical
  semantics ("dual CwF"). Applies the calculus to articulate
  rewriting-theoretic concepts.
consult_for: >
  The calculus (judgmental sequent format, a template for the deduction rules
  of `docs/SEMANTICS.md` §6), the variance dial G = the polar/neutral zone
  split, and the open question of a CwF semantics of REBUILD.
---

# A Judgmental Construction of Directed Type Theory

**arXiv:** 2510.17494 · **Author:** Jacob Neumann (Reykjavik) · **Source:** see SOURCE.md

## TL;DR

Reformulate directed type theory as a **dual-zone sequent calculus**: a
context has a **neutral zone** (variables w/ no variance constraint) and
a **polar zone** (variables that must occur functorially). Follows
Pfenning-Davies modal-logic methodology. Lowest-dim case = synthetic
preorders. Develops "dual CwF" as the categorical semantics of dual
contexts.

## When to consult

- **Calculus (`docs/SEMANTICS.md` §6).** This is the cleanest *judgmental* presentation;
  the enriched-equality rules could be restated in this dual-zone
  format. It bears on three soundness points:
  - `(sym^σ)` is admissible **only** when both sides live in the neutral
    zone — never derivable in the polar zone.
  - `(idem^h=-1)` collapses only parallel same-zone witnesses.
  - `(cong-;)` has the contravariance built into the polar typing.
- **Enrichment (`docs/SEMANTICS.md` §6.2).** The variance group $G$ of the enrichment
  corresponds to the polar/neutral zone choice — $G = \{+1\}$ means
  "everything is neutral"; $G = \{+1, -1\}$ means "two zones".
- **Tier ladder (`docs/SEMANTICS.md` §4).** Synthetic preorders = the 1-cat tier.

## Key contributions

1. **Dual-zone judgmental calculus.** Two-context discipline; variables
   tagged neutral or polar; functoriality is a syntactic property of
   the polar zone, not a semantic obligation on the model.
2. **Synthetic preorders.** First fragment — types as preorders, types
   = posets with reflexivity + transitivity; no symmetry.
3. **Dual CwF.** Categorical semantics: a "dual category with families"
   handles both context zones as fibrations over a base category.
4. **Rewriting application.** The polar zone _is_ the "rewriting
   direction" — a polar variable $x \leadsto y$ is a one-way step;
   a neutral one is an equation.

## Method (high-level)

Sequents: $\Gamma; \Delta \vdash a : A$ — $\Gamma$ neutral, $\Delta$
polar. Rules:

- $(\mathrm{neutral\text{-}var})$ permits any neutral use.
- $(\mathrm{polar\text{-}var})$ requires the variable's occurrence to be
  in a functorial position.
- $(\mathrm{hom\text{-}intro})$ from $\Gamma; x : A \vdash b(x) : B$
  derive $\Gamma \vdash \lambda x.\, b : \mathrm{Hom}(A, B)$ — the
  polar binding is the directed function.
- Eliminations match symmetric vs directed equality.

## Connection to our calculus

| `docs/SEMANTICS.md` §6.2 | judgmental form                                                                                  |
| ---------------- | -------------------------------------------------------------------------------------------------------- |
| $a \approx_{\sigma, v} b$ | if $\sigma = +1$, neutral $a, b$; if $\sigma \neq 0$, polar one-way $a \to b$.                  |
| `(sym^σ)`        | available iff *both* sides neutral; in polar zone, derivation is blocked by zone discipline.            |
| `(rule)`         | becomes a polar-zone introduction of $\mathrm{Hom}(L, R)$.                                              |
| `(cong-;)`       | follows from functoriality of polar variables → contravariance on first factor is automatic.            |

→ The rules could be restated with explicit zones (or stated as the symmetric
fragment, with a sentence "for directed, use
$[neumann\text{-}2025\text{-}judgmental\text{-}dtt]$'s polar zone").

## File map

- `alphaxiv.md`, `paper.html`, `metadata.atom`, `arxiv-id.txt`
