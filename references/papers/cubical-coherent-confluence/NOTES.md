---
type: paper
key: malbos-2025-cubical-coherent-confluence
title: "Cubical coherent confluence, cubical ω-groupoids and the cube equation"
authors: [Malbos, Massacrier, Struth]
year: 2025
venue: "arXiv preprint (cs.LO)"
arxiv: "2511.16852"
url: "https://arxiv.org/abs/2511.16852"
slug: cubical-coherent-confluence
summary: >
  Develops confluence for abstract rewriting systems internal to cubical categories: introduces
  cubical contractions (higher-dimensional normalisation strategies) and uses them to build cubical
  polygraphic resolutions of convergent systems, giving cubical proofs of Newman's lemma,
  Church–Rosser, and Squier's coherence theorem by pasting cubical coherence cells, and deriving the
  λ-calculus/Garside "cube law". Headline corollary: every convergent ARS freely generates an
  acyclic cubical ω-groupoid in which all higher generators beyond dimension 2 are degenerate —
  "homotopically, all cubes are empty".
consult_for: >
  The coherence-by-confluence machinery one needs to justify storing rewrite rules/theories as
  higher cells (polygraphs) and reading a joinable critical pair as a coherence cell — i.e. a
  meta-saturation / Squier-completion design direction.
---

# Cubical coherent confluence, cubical ω-groupoids and the cube equation

**Cite as:** Malbos, Massacrier & Struth (2025), *Cubical coherent confluence, cubical ω-groupoids and the cube equation* `[malbos-2025-cubical-coherent-confluence]` · **arXiv:** [2511.16852](https://arxiv.org/abs/2511.16852) · **Source:** see `SOURCE.md` (alphaXiv-only; equations/diagrams lossy)

## TL;DR

Higher-dimensional rewriting is usually done with **globular** ω-categories; this paper redoes it
with **cubical** ω-categories, because confluence diagrams (branchings that re-join) are naturally
**cubes**, not globes. The key new tool is a **cubical contraction** — a family of lax
transformations that extends a choice of normal form (a section of the quotient-to-normal-forms map)
recursively to all higher dimensions. With it, the authors give clean cubical proofs of the three
central rewriting theorems (Newman, Church–Rosser, **Squier coherence**) as the *pasting of
cubical coherence cells*, derive the **cube law** of the λ-calculus/Garside theory categorically,
and prove that a convergent abstract rewriting system freely generates an **acyclic cubical
ω-groupoid** whose generators above dimension 2 are all degenerate.

## When to consult this paper

For a higher-categorical meta-layer over the e-hyp engine (a design direction, not implemented):

- **Justifying "saturating a theory yields coherence cells".** A joinable critical pair —
  two divergent rewrites landing in one e-class — is exactly a *filled confluence cell*. This paper
  is the modern statement that, for convergent systems, those filling cells form a coherent
  (Squier) resolution; here the cells are **cubes**.
- **The data-structure rationale for "confluence diagrams are cubes."** When the engine records a
  proof of `a = b` via two rewrite paths that re-join, the natural witness is a square/cube, not a
  globular 2-cell. Relevant to how a *proof forest one dimension up* (a proof that a rule is
  redundant, or that two rules are inter-derivable) should be shaped.
- **The "no higher cells needed for plain ARS" corollary.** For *abstract* rewriting (and a fortiori
  the Cartesian/term case), all cubes are homotopically empty — so the cartesian coarity-1 (term)
  fragment never needs explicit higher coherence data, consistent with treating it as the simplest
  rung of the doctrine ladder (`docs/SEMANTICS.md` §4).

This is a **coherence-theory** reference, not an algorithm to implement. Use it to state *why* the
meta-layer's confluence witnesses are sound and what shape they take; use the polygraph/critical-pair
references (`[guiraud-2023-polygraphs-book]`, `[matsui-2025-critical-pair-enum]`) for the operational
enumeration.

## Key contributions

1. **Cubical contractions** (Section 3) — a higher-dimensional generalisation of "reduce to normal
   form", given by a family of lax transformations on a cubical (ω,p)-category. A **section** picks a
   representative (e.g. a normal form) of the dimension-p quotient; the contraction extends that
   choice recursively upward.
2. **Acyclicity theorem (Thm 3.2.5).** Every *contracting* (ω,0)-category (hence every cubical
   ω-groupoid that is contracting) is **acyclic**: any boundary with a "cubical hole" can be filled
   by a cell. This is the structural engine behind the coherence results.
3. **Cubical proofs of the classical theorems** (Section 4): Newman's lemma and Church–Rosser in two
   cubical directions, and a variant of **Squier's coherence theorem** for confluent + terminating
   systems (a low-dimensional instance of Thm 3.2.5). Newman's lemma is proved in *three* cubical
   directions *without* explicitly invoking the cube law — it falls out of the cubical-category
   axioms.
4. **The cube law, derived.** Lévy's λ-calculus cube law (3-branchings extend around a 3-cube of
   confluences; Barendregt's residual theory `f|g`, `g|f`) is obtained in purely categorical terms
   *via contractions, without coherence 3-cells*. Answers a question posed sharply by Klop ("Is
   confluence a total stranger in categories?").
5. **Polygraphic resolutions of cubical categories** (Section 5). Constructs an acyclic cubical
   ω-groupoid from an ARS `∂⁻,∂⁺ : X₁ → X₀` by a contraction-based normalisation. **Thm 5.1.3**
   (converse of 3.2.5): a free cubical ω-groupoid on a polygraph is acyclic **iff** it is
   contracting. **Thm 5.3 / 5.3.2:** a convergent ARS extends recursively to an acyclic ω-groupoid
   that generates **no non-trivial higher cells in dimension > 2** — for ARSs, "all cubes are empty".

## Method

The combinatorial substrate is **cubical (ω,p)-categories** (Brown–Higgins cubical sets with partial
compositions along cube faces, plus connections; cells above dimension p+1 are invertible). The
narrative spine:

- A 1-polygraph / abstract rewriting system is `∂⁻, ∂⁺ : X₁ → X₀` (0-cells = states, 1-cells =
  rewrite steps). A rewriting path is a 1-cell of the free path category. **Rewriting steps become
  2-cells** when you pass to the single-0-cell (monoid) view (string rewriting); a 2-cell `A`
  relates two rewriting *paths*.
- A **confluence square** for a branching `y ←ᵍ w →ᶠ x` is a 2-cell `A(f,g)` whose remaining faces
  are the *residual* extensions `f|g` and `g|f` re-joining at a common vertex. Confluences of
  `n`-branchings give **coherence n-cubes**. (Source diagrams around `alphaxiv.md:55–80`; **lossy —
  see SOURCE.md**, the cube TikZ is mangled by extraction.)
- A **contraction** assembles, coherently and in every dimension, the choices that fill these cubes.
  Acyclicity (Thm 3.2.5) says the filling always exists. Squier coherence is then the statement that
  the cube-fillings induced by critical branchings form a homotopy basis.

> **Note on fidelity.** This paper is diagram- and equation-dense and only the alphaXiv readable
> layer was used; the displayed cube equations and TikZ are **not verbatim**. For any exact
> statement (the precise contraction axioms, Thm 3.2.5/5.1.3/5.3.2 hypotheses), pull the e-print
> `https://arxiv.org/e-print/2511.16852` before quoting.

## Results

Purely theoretical (no benchmarks). The deliverables are the theorems above: cubical Newman /
Church–Rosser / Squier, the categorical cube law, and the "convergent ARS ⇒ acyclic cubical
ω-groupoid, trivial above dim 2" structure theorem.

## Assumptions & limitations

- Works with **convergent** (terminating + confluent) systems for the Squier-style results;
  contractions presuppose a section (a normalisation / choice of normal form).
- The "no higher cells beyond dim 2" result is stated **for abstract rewriting systems** (1-poly
  graphs); structured rewriting (string/term/diagram, with genuine higher generators) is the richer
  case the cubical polygraph framework is built to also handle, but the degeneracy corollary is the
  ARS statement.
- Cubical vs globular: Al-Agl–Brown–Steiner equivalence (cubical-with-connections ≅ globular) means
  results should translate, but the paper argues the cubical bookkeeping is more natural for
  confluence.

## Open questions / things to verify

- Exact hypotheses of Thm 3.2.5 (contracting ⇒ acyclic) and its converse 5.1.3 — verify against the
  e-print before relying on them in a proof-shape design.
- Whether the cubical proof-cell shape is a *better* witness format for a meta-layer proof
  (a redundancy/inter-derivability certificate) than the `ProofStep` trees (TRANS/CONGRUENCE)
  of `core/proof.py`.

## References to follow up

- Lucas — cubical polygraphs / monoidal cubical rewriting (the pioneering cubical-rewriting line).
- Guiraud–Malbos — polygraphic resolutions, Squier's theorem in polygraph language
  (`[guiraud-2023-polygraphs-book]`, and *Polygraphs of Finite Derivation Type*).
- Lévy; Barendregt; Endrullis–Klop; van Oostrom — the λ-calculus **cube law** and residual theory.
- Brown–Higgins; Al-Agl–Brown–Steiner — cubical ω-categories and the cubical↔globular equivalence.

## File map

- `alphaxiv.md` — readable full text (NOTES base; equations/cubes lossy)
- `SOURCE.md` — provenance (alphaXiv-only; e-print not pulled)
- `arxiv-id.txt` — for re-fetching
