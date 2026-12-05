---
type: paper
key: hadzihasanovic-2024-book
title: "Combinatorics of higher-categorical diagrams"
authors: [Hadzihasanovic]
year: 2024
venue: "book (arXiv:2404.07273, math.CT)"
arxiv: "2404.07273"
url: "https://arxiv.org/abs/2404.07273"
slug: combinatorics-higher-categorical-diagrams
summary: >
  The reference book (≈600pp) for Hadzihasanovic's theory of regular directed complexes / molecules —
  the consolidated, expanded source behind rewalt, alifib, and the data-structures/subdiagram-matching
  papers. A diagram is a map from a directed cell complex = a face poset + orientation data, treated as
  directed combinatorial topology with a functorial, model-independent viewpoint. Covers oriented graded
  posets, molecules (Point/Atom/Paste + roundness), submolecules & layerings, diagrams in strict
  ω-categories, maps/comaps, constructions (Gray products, suspensions, joins), acyclicity, special shapes
  (globes, oriented simplices, cubes, positive opetopes), geometric realisation (simplicial/CW), and
  Steiner's theory of augmented directed chain complexes.
consult_for: >
  The authoritative definitions/theorems behind a coherent-presentation reading of the carrier: (1) oriented
  thinness = the exact condition for cellular chains (a (level,src,tgt,sign) incidence table) to form a chain
  complex (∂∂=0); (2) Steiner theory — dimension-wise acyclicity = the exact condition for the
  chain/signed-incidence model to be full & faithful to the ω-category (beyond it the chain complex is a
  degenerate quotient that loses info); (3) generalised pasting = the formal "which boundary-gluings produce
  a molecule," not-an-operation (needs the span); (4) layering + induction (matching/reconstruct).
---

# Combinatorics of higher-categorical diagrams (Hadzihasanovic 2024) — the book

**Cite as:** Hadzihasanovic (2024), *Combinatorics of higher-categorical diagrams* (book) ·
**arXiv:** [2404.07273](https://arxiv.org/abs/2404.07273) · **Source:** `SOURCE.md` (LaTeX `src/`, exact).

## TL;DR
The consolidated, model-independent reference for **regular directed complexes** = the mathematics under
`rewalt`, `alifib`, and the three Hadzihasanovic–Kessler papers in this library. A diagram is a map from a
**directed cell complex** (a **face poset + orientation**, "directed combinatorial topology"); the book
develops it functorially, not tied to one model of higher category. For the e-hyp engine it supplies the
exact conditions a coherent-presentation design needs (§"Relevance" below): three named theorems that pin
down *when a signed-incidence carrier is faithful* and *what "which composites are legal" means formally*.

## The three original leitmotifs (author's own framing)
1. **Layering** — a pasting decomposition into "layers," each with a single cell above the pasting
   dimension — and **induction on layering dimension**. (The method behind matching/reconstruct; the
   dim≤3 tractability.) "In-depth study, in relation to ordering of a diagram shape, is original."
2. **Oriented thinness** — "a combinatorial property … that **on its own guarantees that 'cellular chains'
   canonically form a chain complex**." Simple but powerful for local statements.
3. **Generalised pasting** — "**conditions under which molecules can be glued along portions of their input
   or output boundaries, producing another molecule** … to my knowledge entirely original." Gives the first
   readable proof that pasting shapes are closed under **Gray products**; restricted form = pasting at a
   submolecule.

## Relevance — three results not in the other papers

### N1. Oriented thinness = the exact condition for `(level,src,tgt,sign)` to be a chain complex
> **Def (oriented thin graded poset, `ogposets.tex:865`).** `P` is *oriented thin* if for all `x ≤ y` with
> `codim(x,y)=2`, the interval `[x,y]` is a "diamond" with a specific orientation constraint (the two
> intermediate faces carry opposite signs on the two sides).

Result (`ogposets.tex:21,759,935`): **"While not every oriented graded poset determines a chain complex,
there is a simple yet powerful condition, called oriented thinness, which ensures that this is the case"** —
it yields a canonical **augmented chain complex** `freeab(P)`, *functorially*. **Relevance:** this is the
named criterion behind rewalt's `as_chain` and any `(level,src,tgt,sign)` incidence encoding. Signed-incidence
columns form a genuine chain complex (∂∂=0) **iff the underlying poset is oriented thin** — the condition a
carrier that absorbs roundness/∂∂=0 must guarantee. Regular directed complexes are oriented thin; a flat
hypergraph need not be.

### N2. Steiner theory: dimension-wise acyclicity = faithfulness of the chain/incidence model
> **Def (augmented directed chain complex, `steiner.tex`).** An augmented chain complex `C` + a **direction**:
> a choice of commutative submonoid `⟨n⟩C↑ ⊆ ⟨n⟩C` for each `n` (the "positive cone" distinguishing a
> generator `x` from `−x`). *A `sign` column + positive `src`/`tgt` orientation encodes this direction.*
>
> **Theorem (Steiner main thm, `steiner.tex:619`).** The right adjoint `ν : DChAug → ω-Cat`, restricted to
> **Steiner complexes** `Stcpx`, is **full and faithful**; for a Steiner complex with basis `B`, `ν(C)` is a
> polygraph whose generating cells are exactly the basis atoms.
>
> **Prop (`steiner.tex:639`).** If `P` is a **dimension-wise acyclic** regular directed complex, then
> `dfreeab(P)` is a Steiner complex, and then `Mol(P) ≅ ν(dfreeab(P))` (the ω-category of molecules = the
> chain-complex reconstruction). **In general (non-acyclic), `ν(dfreeab(P))` is "a significantly more
> degenerate quotient of `Mol(P)`"** — the chain model **loses information**.

**Relevance — does the signed-incidence model cover string diagrams?** The chain-complex /
signed-incidence reading of a diagram is **faithful to the categorical content exactly on the
dimension-wise-acyclic shapes**. For **non-acyclic** shapes — braided σ²≠1 (3D), traced (feedback),
Frobenius cycles — the chain complex is a *degenerate quotient*, so a flat `(level,src,tgt,sign)` encoding
**cannot** faithfully present them; one must keep the full directed complex (the deep face poset) and
rewrite there. So **acyclicity is the precise faithfulness boundary of a flat incidence carrier**, and it
coincides with the complexity boundary (braided/Frobenius are the hard, non-acyclic cases). Also: Gray
products & joins of strict ω-categories are *defined* via the Steiner tensor on strong Steiner complexes —
the principled home for an operation algebra (`⊗`, and the Gray/lax tensor relevant to braiding).

### N3. Generalised pasting = the formal connectivity calculus, and it is not an operation
> **Def (generalised pasting, `constructions.tex:40-62`).** For molecules `U,V` and `k`, `U #ᵏ V := U ∪ V`
> is a *generalised pasting at the k-boundary* if [a portion-of-boundary gluing criterion] holds; it
> **preserves molecules** (Lemma). The book stresses: *"Unlike `U #ₖ V` [ordinary pasting at the full k-boundary,
> unique up to iso], the generalised pasting `U #ᵏ V` is **not** uniquely defined by these data, so `– #ᵏ –`
> should not be read as an operation; one needs the entire span `U∩V ↪ U,V` in order to specify it."*

**Relevance:** this is the exact mathematical content of "doctrine = which composites are legal" /
"connectivity calculus." Generalised pasting *is* the criterion for which boundary-gluings produce a valid
diagram, and the fact that **it requires the whole span `U∩V ↪ U,V`** (not just the two molecules) matches
the span structure of DPO / convex matching (`docs/SEMANTICS.md` §11 covers matching). Design hypothesis:
a diagram matcher realises generalised pasting, making "what pastings are composable" a theorem-backed
notion rather than an ad-hoc flag set. (Original to this book; the proof tool for closure under Gray products.)

### Also confirmed / sharpened (not strictly new)
- **Functorial, model-independent viewpoint** — "diagrams as independent combinatorial structures that admit
  functorial interpretations in various contexts." = the doctrine-agnostic / homoiconic stance (alifib's
  "agnostic base + interpretations"; one presentation → many interpretations).
- **Layering + induction on layering dimension** = the formal backbone of `alifib`'s `reconstruct.rs` /
  matching and of the dim≤3 polynomial result.
- **Geometric realisation (Ch 10)** as simplicial/CW complexes = topological soundness made precise.

## What it does not give us
No equality saturation, no e-graph, no union-find/canonizer, no Zucker EMT, **no complexity /
word-problem analysis** (that is Delpeuch–Vicary + the knot line), no columnar engine. It is the
*combinatorics + topology foundation*; the computation/complexity/eqsat side comes from elsewhere
(Delpeuch–Vicary, Bonchi et al.).

## Design implications (hypotheses)
- **Oriented thinness** (N1) and **dimension-wise acyclicity = faithfulness** (N2) are the exact conditions
  for when an incidence-based carrier covers string diagrams.
- "Which composites are legal" (the connectivity calculus) = **generalised pasting** (N3) — a named,
  original notion with span structure.
- Deepening the carrier toward an oriented graded poset has a precise target: make it **oriented thin**
  (so chains exist) and track **dimension-wise acyclicity** (so the chain model is faithful).

## References to follow up
- Steiner, *The algebra of directed complexes* (1993) — the origin of augmented directed chain complexes
  (the book's Ch 11 recalls + extends it).
- Forest, *Unifying notions of pasting diagrams* (2022) — the survey the book declines to duplicate.
- The (∞,n)-category model carried by directed complexes (Chanavat–Hadzihasanovic) — the semantic companion
  (not yet in this library).

## File map
- `alphaxiv.md` — readable full text (NOTES base)
- `src/` — LaTeX chapters (exact math + TikZ); key: `ogposets.tex` (oriented thinness), `steiner.tex`
  (directed chain complexes + main theorem), `constructions.tex` (generalised pasting, Gray products),
  `layerings.tex`, `acyclic.tex`, `geometric.tex`
- `SOURCE.md`, `arxiv-id.txt`
