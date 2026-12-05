---
key: mimram-2014-3d-rewriting
authors: Samuel Mimram
year: 2014
title: "Towards 3-Dimensional Rewriting Theory"
arxiv: 1403.4094
venue: "Logical Methods in Computer Science 10(2:1), 2014"
---

# Towards 3-Dimensional Rewriting Theory

**arXiv:** 1403.4094 · **Authors:** Mimram (2014) · **Source:** see SOURCE.md

## TL;DR

Introductory survey + original contribution: polygraphs (= Burroni-Street computads) are the right notion of higher-dimensional rewriting system; a 2-dimensional rewriting system on a **2-polygraph** presents a 2-category (free PRO is the non-symmetric case). The key problem — finite 2-polygraphs can have **infinitely many critical pairs** — is resolved in dimension 3 by embedding into the *multicategory of compact contexts* (adding adjoint cups/caps to bend wires), where critical pairs are finite and form the basis for a **unification algorithm** for 3-polygraphs.

## When to consult this paper

- Understanding why standard Knuth-Bendix fails for string-diagram rewriting: the infinite-critical-pairs problem for 2-polygraphs (and 3-polygraphs presenting symmetric structures like Bij/permutations).
- Understanding the **polygraph hierarchy** and how string/term rewriting embed into it: monoids (1-categories) via 2-polygraphs; PROs/props (monoidal categories) via 3-polygraphs; critical-pair algorithm for the 3-polygraph case.
- Background for [matsui-2025-critical-pair-enum] (which handles the DPO/string-diagram critical-pair enumeration for SMC): Mimram's compact-context approach is the algebraic precursor; Matsui et al.'s hyperedge-gluing algorithm is the concrete implementation for the SMC case.
- Companion to [mimram-2010-critical-pairs-2d] (arXiv:1004.3135), which gives the 2-polygraph / non-symmetric critical-pair algorithm explicitly.

## Key concepts

### Dimension hierarchy

| Dimension | Rewriting system | Freely generated structure | Example |
|-----------|-----------------|---------------------------|---------|
| 1 | Graph (1-rewriting system) | Free category (paths) | — |
| 2 | 2-polygraph E: E₀ ←E₁→ E₀, E₁ ←E₂→ E₁* | Free 2-category (vertical+horizontal composition) | String rewriting systems (monoids), typed string rewriting (categories) |
| 3 | 3-polygraph: above + E₂ ←E₃→ E₂* | Free 3-category | Term rewriting systems (PROs), 2-categorical equational theories |

**Key identification (§1.3):** Term rewriting systems are 3-polygraphs where E₀ = {*}, E₁ = {1} (so 1-cells = natural numbers = arities), and E₂-generators = function symbols (2-cells of shape n ⇒ 1). Terms are 2-cells n ⇒ 1; linear terms correspond exactly to 2-cells n ⇒ 1 in the free 2-category. The TRS rules are 3-cells α : l ⇒ r in E₃.

### 2-polygraphs and PROs (§2.2)

A **PRO** is a strict monoidal category with natural numbers as objects and `n ⊗ m = n + m` as tensor. A presentation of a PRO is a 3-polygraph (the generator/relation data for its 2-cells and 3-cell equations). Classical examples:
- **Monoids**: generators μ : 2 ⇒ 1, η : 0 ⇒ 1; relations (assoc, unit) → 5 critical pairs, all joinable.
- **Commutative monoids**: add symmetry γ : 2 ⇒ 2 (the Yang-Baxter/braid relation) → 5 critical pairs via the compact-context approach.
- **Bij** (permutations): γ : 2 ⇒ 2, γ² = id → **infinitely many critical pairs** in the naive 2-category setting (γ^n ∘ γ^n = id for all n, each different context).

### The infinite-critical-pairs problem (§3, central contribution)

For a finite 2-polygraph E with two rewriting rules α, β ∈ E₃, a naive critical pair arises when a 2-cell M in E₂* can be rewritten by both α and β simultaneously. The number of ways to overlap two rules in a 2-cell is unbounded: the rules can be composed in infinitely many contexts via the associativity of horizontal composition.

**Example**: For the symmetry presentation of Bij (generator γ : 2 ⇒ 2, relation γ² = id), the 2-cell:
```
γ ∘ (γ ⊗ id₁) ∘ (id₁ ⊗ γ) ∘ (γ ⊗ id₁) ∘ ...  (Yang-Baxter braids of arbitrary length)
```
can be rewritten by γ² = id at different positions, giving infinitely many distinct (non-isomorphic) critical pairs.

### Compact contexts: the finiteness fix (§3.1–3.5)

**Key idea**: embed the 2-category E* into the **free compact 2-category** it generates (add cups η : 0 ⇒ 2 and caps ε : 2 ⇒ 0 and the snake equations η ∘ (id ⊗ ε) = id etc.). This corresponds string-diagrammatically to *bending wires* — allowing "punched-hole" diagrams as in the right-hand side of Eq. (3.1).

**Multicategory of contexts K_E** (Definition 3.2):
- Objects: pairs of parallel 1-cells f ⇒ g in E*.
- n-ary operations: 2-cells α of type f ⇒ g in E[f₁ ⇒ g₁, ..., fₙ ⇒ gₙ]* where each metavariable Xᵢ appears exactly once.
- Composition: substitution.
- This is a **symmetric multicategory** (= colored operad) — the symmetry permutes metavariables (holes).

**Compact contexts** (§3.3–3.5): restrict to *regular compact contexts* — compact-context morphisms where the bent wires form a specific pattern. Unification in compact contexts is decidable and the resulting critical pairs are **finite in number**, even for rules that would generate infinitely many naive critical pairs.

**Theorem (§3.5, Proposition 3.13 + surrounding text):** For any finite 3-polygraph, the critical pairs in the multicategory of compact contexts are finite in number. Joinability of these compact critical pairs implies local confluence of the 3-polygraph.

### Non-symmetric vs symmetric

- **Non-symmetric case** (plain 2-categories, without σ): contexts are planar; overlaps between two rules are limited. The 2010 paper [mimram-2010-critical-pairs-2d] gives the explicit finite-critical-pair algorithm for this case. This is directly comparable to the non-symmetric string diagrams of [delpeuch-2022-normalization-planar].
- **Symmetric case** (symmetric monoidal categories, PROs with symmetry): the symmetry generator γ creates infinitely many overlaps. Compact contexts (adding cups/caps) resolve this by making the context category compact-closed, where symmetry = bending of wires.
- **Braided case**: not treated here; the braided analogue (where γ ≠ γ⁻¹) would be even harder, as [delpeuch-2022-braided-word-problem] shows is UNKNOT-hard.

## Connection to [matsui-2025-critical-pair-enum]

Matsui et al. (2025) give a **concrete algorithm** for enumerating all critical pairs of a left-connected DPOI rewrite system (string diagrams for SMC). The connection:
- Mimram's compact contexts = the algebraic foundation: why there are finitely many critical pairs in the SMC/compact case.
- Matsui's hyperedge-gluing algorithm = the constructive counterpart: the two-fold gluing (hyperedge gluing + boundary-node gluing) operationalizes Mimram's overlap construction on open hypergraphs.
- Matsui's notion of "left-connectedness" is the sufficient condition that ensures the hyperedge gluing is well-defined and finite — analogous to Mimram's regularity condition on compact contexts.

## Assumptions & limitations

- This is primarily a **survey + sketch** of ideas; the full formal exposition is deferred to a "subsequent article" [31] (Guiraud-Malbos, now published as the polygraphs book arXiv:2312.00429).
- The compact-context finiteness theorem is stated informally for specific examples; the full proof (in the generality needed for all PRO presentations) is in [31].
- The unification algorithm (§3.6) is described at an algorithmic sketch level; termination is claimed but not fully proved in this paper.
- "Non-symmetric" in Mimram means **plain 2-categories** (no symmetry generator). This differs from [bonchi-2022-string-diagrams-ii] / [matsui-2025-critical-pair-enum] usage where "non-symmetric" refers to the absence of Frobenius structure (but symmetry is still present).

## References to follow up

- [mimram-2010-critical-pairs-2d] (arXiv:1004.3135) — the companion paper with the explicit non-symmetric 2D critical-pair algorithm.
- [matsui-2025-critical-pair-enum] — Matsui et al. (2025), the concrete DPOI critical-pair enumeration algorithm ([matsui-2025-critical-pair-enum]).
- [guiraud-2023-polygraphs-book] (arXiv:2312.00429) — Guiraud, Malbos et al., the full formal treatment of polygraphs and convergent rewriting.
- Bonchi et al. Part III (arXiv:2109.06049) — confluence for DPO rewriting of string diagrams ([bonchi-2022-string-diagrams-iii]).
- Lafont (2003, 2009) — original PRO presentations for boolean circuits; the motivation for polygraphic rewriting.

## File map

- `alphaxiv.md` — readable full text (47 pp.)
- `src/cpp.tex` — main LaTeX source (equation backstop; string-diagram figures are included PDFs)
- `SOURCE.md` — provenance (ar5iv HTML unavailable — LaTeXML fatal error)
- `arxiv-id.txt` — for re-fetching
