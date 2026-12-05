# String Diagrams for λ-calculi and Functional Computation

**arXiv:** 2305.18945v3 · **Authors:** Dan R. Ghica & Fabio Zanasi (2023) · **Source:** see SOURCE.md

## TL;DR

A tutorial systematically deriving *hierarchical hypergraph* syntax for higher-order computation from the categorical model (CCC/SCMC), rather than the other way around. The central thesis is *syntactic trinitarianism*: terms, diagrams, and hypergraphs are three isomorphic representations of the same abstract syntax, each optimised for a different purpose. The key payoff is that α-equivalence, variable-capture-free substitution, and β-reduction all become graph rewriting steps on monogamous open hypergraphs, with the SMC structural laws already absorbed into graph isomorphism.

## When to consult this paper

- When designing hypergraph-level handling of λ-abstraction and CCC structure (functorial boxes / hierarchical bubbles).
- When extending `tiurin-2024-e-hypergraphs` to support bindings: Ghica–Zanasi define *hypernets* (monogamous hierarchical hypergraphs with scoped bubbles) as the correct combinatorial representation for SCMCs — the ground truth for `[tiurin-2025-e-graphs-bindings]`.
- When working on the DisCoPy lowering (`functors/diagram_carrier.py`) or `ehyp/theories/` (e.g. `closed.py`): the foliation construction (§2.6) is the bridge between DisCoPy-style diagram composition and the open hypergraph representation.
- When implementing closure conversion or automatic differentiation as e-graph rewrites (§6).

## Key contributions

- **Syntactic trinitarianism** (§1.1): terms ↔ diagrams ↔ hierarchical hypergraphs form equivalent representations; each absorbs different equations into notation.
- **Foliations** (§2.6–2.7): a canonical quasi-normal form for string diagrams that bridges the inductive diagram language to the combinatorial graph. Enables inductive algorithms on essentially non-inductive structures.
- **Hierarchical string diagrams** (§3): functorial boxes with bound wires model λ-abstraction in SCMCs; avoids the copying-naturality failure of flat interaction nets.
- **Hypernets** (§4.2): open hierarchical hypergraphs satisfying a scoping discipline. The image of the SCMC interpretation `[[·]]`. Correctness criterion: monogamicity + well-typed abstraction bubbles.
- **DPO rewriting of hypernets** (§4.2): extension of convex DPOI (from `[bonchi-2022-string-diagrams-ii]`) to the hierarchical setting. Subtlety: pushouts of hypernets do not exist in general; the paper gives sufficient conditions and notes that one hierarchical rewrite step may require multiple hypernet DPO steps.
- **Applications** (§6): type inference, closure conversion, and reverse automatic differentiation all admit compact string-diagrammatic formulations that are arguably cleaner than their term-syntax counterparts.

## Method

### Categorical setup (§2–3)

A **symmetric closed monoidal category (SCMC)** has a tensor `⊗` with a right adjoint `⊸` (internal hom):
```
hom_C(X ⊗ Y, Z) ≅ hom_C(X, Y ⊸ Z)
```
The adjunction gives evaluation and abstraction:
```
eval_{X,A} : (X ⊸ A) ⊗ X → A
Λ_X(h)    : A → (X ⊸ Y)   (for h : A ⊗ X → Y)
```

A **CCC** is a SCMC where `⊗ = ×` (cartesian product, with copying `δ: A → A×A` and discarding `!: A → I`).

The λ-calculus interpretation maps:
```
⟦Γ₁, x:T, Γ₂ ⊢ x : T⟧          = projection wire
⟦Γ₁, Γ₂ ⊢ λx:T.u : T → T'⟧     = abstraction box (hierarchical bubble)
⟦Γ ⊢ u₂ u₁ : T₂⟧                = (copy Γ) ; ⟦u₁⟧ ⊗ ⟦u₂⟧ ; eval
```
The β-rule `(λx.u)v = u[v/x]` and η-rule `λx.ux = u` (x ∉ FV(u)) are provable as diagram equations (Thm 3.27, Figs 11–12 in source).

### Hypergraph representation (§4.1)

An **open hypergraph** `(L, G, R, f_L, f_R)` has carrier `G` with left/right interface discrete hypergraphs. Composition is pushout along shared interface.

**Monogamous** open hypergraph (Def 4.6): the SMC image `[[·]]`:
1. `f_L, f_R` are monomorphisms
2. Left-interface nodes have no outgoing hyperedge
3. Right-interface nodes have no incoming hyperedge
4. Interior nodes connect to exactly one hyperedge on each side

Thm 4.7: `[[·]]` is injective and its image = exactly the monogamous hypergraphs. This means graph isomorphism soundly and completely captures SMC equality.

### Hierarchical hypergraphs (§4.2, LaTeX src §4.3)

A **hierarchical hypergraph** (Def from `src/main.tex`) adds parent maps `p_N : N → E ∪ {⊥}` and `p_E : E → E ∪ {⊥}` assigning each node/edge to a parent hyperedge or to the outermost layer `⊥`. Layers determined inductively from outermost layer 0.

A **hypernet** = monogamous open hierarchical hypergraph where:
- Each unlabelled hyperedge `f` with `l_e(f) = ⊥` is a "well-typed abstraction": if ingoing node is labelled `A`, its output interface labels `C`, and input interface labels `B`, then the outgoing node of `f` is labelled `B ⊸ C`.
- Labelled hyperedges have no children.

The eval/abstraction interpretation extends `[[·]]`:
```
eval_{X,A} : ((X ⊸ A) ⊗ X) → A  ↦  (see src/pics/evalint.*)
Λ_X(h) : A → (X ⊸ Y)            ↦  bubble wrapping [[h]] (see src/pics/lambdaint.*)
```

### Rewriting (§4.2)

For SMCs: convex DPOI (from Bonchi II) — match left-hand side as convex sub-hypergraph (connected, no path from output to input through exterior), apply DPO. SMC laws absorbed by graph isomorphism.

For hierarchical/SCMC rewriting: matching morphism embeds the LHS into a layer of the hypernet (not just layer 0). Pushouts don't always exist; sufficient conditions are required. A single hierarchical diagram rewrite may correspond to multiple hypernet DPO steps and vice versa. (See `[ghica-2026-rewriting-traced-comonoid]` for the traced comonoid generalisation.)

## Results

The paper is a tutorial, not an empirical paper. Key theoretical results:
- **Thm 4.7**: monogamous open hypergraphs ↔ string diagrams in SMCs (soundness and completeness).
- **Thm 3.27** (λ soundness): the CCC interpretation is sound for the theory λ (β and η rules).
- **§6**: three worked case studies showing the diagrammatic approach gives cleaner algorithms than term syntax for type inference (principal types via diagram unification), closure conversion (diagrammatic normal form), and reverse AD (the cotangent adjoint in diagram form).

## Assumptions & limitations

- Hierarchical rewriting is **not** as clean as flat DPO: pushouts of hypernets may not exist, and the DPO-rewriting / hierarchical-diagram correspondence is not one-to-one. The full categorical theory (adhesivity for hierarchical hypergraphs) is cited as recent work (`[biondo-2025-eggs-adhesive]`).
- The paper treats the simply-typed and untyped λ-calculus; PCF and effects are treated informally in §5 and §6.
- TikZ diagrams (`src/pics/`) are pre-rendered as PDFs; the tikzit `.tikz` sources are embedded in the `hypergraph.tikzdefs`/`hypergraph.tikzstyles` style files but individual diagram source files are not in the tarball (only the compiled outputs).

## Open questions / things to verify

- How do hypernets relate to the DisCoPy `Hypergraph` cospan representation? The paper claims hypernets are the correct IR for λ-abstractions; the e-hyp carrier has no hierarchical (bubble) structure today.
- The `[tiurin-2025-e-graphs-bindings]` paper builds directly on this: does the EGG-with-bindings construction match the hypernet definition, or is it a different hierarchy model?
- The "slide rule" (Fig in §4.2 of source) and β-rule on hypernets: neither is implemented in the e-hyp engine.

## References to follow up

- **Bonchi et al. (2022) Parts I-III** `[bonchi-2022-string-diagrams-i]`, `[bonchi-2022-string-diagrams-ii]` — full DPO theory for the flat (SMC) case that this paper extends.
- **Tiurin et al. (2025)** `[tiurin-2025-e-graphs-bindings]` — e-graphs with bindings, directly extends this setting.
- **Alvarez-Picallo (2022)** `[fscd/Alvarez-Picallo22]` (cited in §4.3) — rewriting in monoidal closed categories; formal treatment of hierarchical rewriting.
- **Ghica & Kaye (2026)** `[ghica-2026-rewriting-traced-comonoid]` — traced comonoid extension.

## File map

- `alphaxiv.md` — readable full text (229KB)
- `src/main.tex` — LaTeX source, entry point (3315 lines); all equations and TikZ figure references
- `src/hypergraph.tikzdefs` / `src/hypergraph.tikzstyles` — node style definitions
- `src/pics/` — pre-rendered PDF/SVG exports of all string-diagram figures
- `SOURCE.md` — provenance
- `arxiv-id.txt` — for re-fetching
