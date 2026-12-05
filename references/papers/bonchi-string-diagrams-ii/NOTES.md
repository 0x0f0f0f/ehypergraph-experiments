---
type: paper
key: bonchi-2022-string-diagrams-ii
title: "String Diagram Rewrite Theory II: Rewriting with Symmetric Monoidal Structure"
authors: [Bonchi, Gadducci, Kissinger, Sobocinski, Zanasi]
year: 2022
venue: "MSCS 2022"
arxiv: "2104.14686"
url: "https://arxiv.org/abs/2104.14686"
slug: bonchi-string-diagrams-ii
summary: >
  Part II extends Part I to arbitrary symmetric monoidal theories without
  Frobenius: string diagrams correspond faithfully to monogamous acyclic cospans
  of Sigma-hypergraphs, and since plain DPOI is unsound for SMC, the fix is convex
  DPOI (convex sub-hypergraph matches plus boundary complements), proved sound and
  complete (Thm. 35).
consult_for: >
  Implementing SMC string-diagram rewriting without adding Frobenius axioms,
  building a hypergraph matcher with convexity checks, and testing whether a
  cospan is a legal string diagram (monogamy + acyclicity).
---

# String Diagram Rewrite Theory II: Rewriting with Symmetric Monoidal Structure

**Cite as:** Bonchi et al. (2022), *String Diagram Rewrite Theory II* · **arXiv:** [2104.14686](https://arxiv.org/abs/2104.14686) · **Source:** see `SOURCE.md`

## TL;DR

Part II extends Part I to **arbitrary symmetric monoidal theories (SMTs) without assuming Frobenius**. String diagrams in `S_Σ` correspond **faithfully** to **monogamous acyclic** cospans of Σ-hypergraphs — not all hypergraph cospans (those require quotienting by Frobenius, Part I). Plain **DPOI is unsound** for SMC rewriting; the fix is **convex DPOI**: matches must be **convex sub-hypergraphs**, and pushout complements must be **boundary complements**. Theorem 35: `d ⇒_R e` iff `⟦⌜d⌝⟧ ⇛_R ⟦⌜e⌝⟧`. Case studies: terminating rewrite systems for **Frobenius semi-algebras** and **bialgebras**; counterexample showing **non-confluence** of FSA via convex-interference (Power-style).

## When to consult this paper

- Implementing **SMC string-diagram rewriting** in the e-hyp engine **without** adding Frobenius axioms to every wire type.
- Building a **hypergraph matcher** with **convexity checks** (see also Chyp's `matcher.py` `is_convex()`; overlay `references/repos/chyp.md`).
- Deciding whether a hypergraph cospan is a **legal string diagram** vs needing Frobenius quotient (monogamy + acyclicity test).
- Understanding why a **term-tree e-graph** can prove interchange but cannot treat **feedback loops** as rewrite contexts without trace or convex restriction.
- **Termination proofs** using graph measures (L-weight, etc.) on DPO rules.
- **Left-connected** rewrite systems where convexity is automatic (Thm. 38) — simpler implementation path.

## Key contributions

- Characterisation **S_Σ ≅ MACsp_D(Hyp_Σ)** — image of `⟦·⟧` = monogamous acyclic cospans (Thm. 25; coloured version Thm. 27).
- **Convex sub-hypergraph** definition + **decomposition lemma** (Lemma 24) — convex regions factor as `c₁ ; (id ⊕ l) ; c₂`.
- **Boundary complements** — restrict DPO pushout complements to preserve monogamy/acyclicity (Def. 30).
- **Convex matches** — mono matches whose image is convex (Def. 33); forbid “U-shaped” matches (Example 32).
- **Convex DPOI** (Def. 34) and **sound & complete adequacy** for SMC rewriting (Thm. 35).
- **Left-connected** systems: convex DPOI coincides with full DPOI (Thm. 38).
- Case studies: **Frobenius semi-algebras** (terminating, not confluent), **bialgebras** (terminating; confluence in Part III).

## Method

### Background (from Part I, reprised)

**SMT / PROP:** same as Part I — `(Σ, E)` presents `S_{Σ,E}`; rewriting modulo SMC laws.

**Frobenius reference theory:** `Frob = S_{(Σ_Frob, E_Frob)}` with generators `μ, η, δ, ε`. Part I showed:

```
⟦·⟧ : S_Σ + Frob  →  Csp_D(Hyp_Σ)   is an isomorphism
d ⇒_{⟨l,r⟩} e  iff  ⟦⌜d⌝⟧ DPOI ⟦⌜e⌝⟧     (Theorem 28 / Part I)
```

Part II asks: what is the image of **`S_Σ` alone**, and what DPO restriction captures its rewriting?

### Hypergraphs with interfaces (recap)

- **Hyp_Σ:** finite directed hypergraphs, (k,l)-hyperedges, Σ-labelling.
- **Cospan** `G ← J`: interface J “glues” G into larger diagrams.
- **Csp_D(Hyp_Σ):** cospans between **discrete** interfaces (PROPs).

Generator interpretation (same as Part I):

```
⟦ o : n→m ⟧  =  n ●───[o]───● m     (one labelled hyperedge)
```

### Monogamy and acyclicity

**In-degree / out-degree** of nodes counting hyperedge attachments.

**Monogamous cospan** `m → G ← n`: boundary maps mono; every internal node has in-degree ≤ 1 and out-degree ≤ 1; boundary nodes have degree 0 on the outward side.

Intuition: wires are **single-threaded** — no generic Frobenius merging/splitting inside the diagram.

**Acyclic hypergraph:** no directed path from a node/hyperedge back to itself (hypergraph path = alternating hyperedge sequence via shared nodes).

**Key fact:** monogamous acyclic cospans closed under `;` and `⊕` (Prop. 21) — sub-PROP **MACsp_D(Hyp_Σ)**.

**Theorem 25:**

```
n → G ← m  ∈  Im(⟦·⟧ : S_Σ → Csp_D(Hyp_Σ))
           iff
n → G ← m  is monogamous and acyclic
```

**Corollary 26:** `S_Σ ≅ MACsp_D(Hyp_Σ)` (faithfulness from Part I).

Coloured version (Thm. 27): same for `SC,Σ` and `Csp_D^C(Hyp_{C,Σ})`.

### Why plain DPOI fails for SMC

**Example 29:** Non-left-linear rule on `{α₁:0→1, α₂:1→0, α₃:1→1}`. Different pushout complements glue interface nodes differently; one yield is **non-monogamous** — not in `Im(⟦·⟧)`.

**Example 32:** Even with monogamous result, a **non-convex match** (U-shaped region around a loop) allows a DPOI step that cannot be realised syntactically without **trace** / feedback — rule cannot be applied in SMC though hypergraph rewrite fires.

### Boundary complements (Def. 30)

For match `f : L → G` mono, pushout complement `L⊥` must satisfy: gluing map `[d₁, c₂] : n+j → L⊥ ← m+i` yields a **monogamous** cospan — inputs only glue to outputs, never input–input or output–output in the pushout.

**Proposition 31:** Boundary complements are **unique** when they exist (unlike general DPOI with Frobenius).

### Convex sub-hypergraphs (Def. 22)

`H ⊆ G` **convex** iff for all nodes `v, v' ∈ H` and every directed path `p` from `v` to `v'` in `G`, all hyperedges on `p` lie in `H`.

Equivalently: no hyperedge **outside** H can sit on a path between two nodes inside H.

**Lemma 24 (Decomposition):** If `m → G ← n` monogamous acyclic and `L ⊆ G` convex, then

```
G  =  C₁ ; L ; C₂
```

as cospan composition with unique interface cospan `i → L ← j`.

This is the syntactic factorisation `c₁ ; (id ⊕ l) ; c₂` from equation (1).

### Convex match (Def. 33)

Mono `m : L → G` is a **convex match** if `Im(m)` is a convex sub-hypergraph.

### Convex DPOI (Def. 34)

`(D ← n+m) ⇛_R (E ← n+m)` when DPOI diagram (7) commutes with:

1. `f : L → D` a **convex match**
2. Left pushout is a **boundary complement**

Relation `⇛_R` ⊆ plain DPOI `_R`.

### Main adequacy theorem (Thm. 35)

For any rewriting system R on `S_Σ`:

```
d ⇒_R e   iff   ⟦⌜d⌝⟧ ⇛_{⟦⌜R⌝⟧} ⟦⌜e⌝⟧
```

**Soundness (⇒):** syntactic factorisation → convex + boundary DPOI step (via Thm. 28 in `S_Σ + Frob`, then show step stays in monogamous image).

**Completeness (⇐):** convex DPOI step → decomposition lemma → apply rule in SMC context.

### Left-connected systems (Def. 37, Thm. 38)

**Strongly connected** cospan: every input connected by a path to every output.

**Left-connected rule:** LHS cospan strongly connected + left-linear span.

Then every DPOI step is automatically convex + boundary; **no explicit convexity check** needed.

Match enumeration: **O(|L_*| · |G_*|)** per rule (Remark 36).

### Case studies (§5)

**Frobenius semi-algebras (FSA):** signature `{μ:2→1, δ:1→2}` without unit/counit; four DPO rules FS1–FS4. Termination via lex order on **L-weight** (associativity) + secondary measure. **Not confluent** — adapted Power 3-category pasting counterexample; non-overlapping rewrites can interfere (convex-specific phenomenon).

**Bialgebras:** `{∇:2→1, Δ:1→2, η, ε}` with bialgebra law; terminating; confluence proof deferred to Part III.

## Results

| Result | Statement |
|--------|-----------|
| Thm. 25 / 27 | Diagram = monogamous acyclic cospan |
| Cor. 26 | `S_Σ` iso to MACsp_D |
| Thm. 28 (recall) | Frobenius case: full DPOI |
| Thm. 35 | SMC case: convex DPOI adequate |
| Thm. 38 | Left-connected ⇒ convex check redundant |
| Thm. 39 | Coloured convex adequacy |
| §5.1 | FSA terminating, not confluent |
| §5.2 | Bialgebras terminating |

## Assumptions & limitations

- **Strict SMC / PROPs** only.
- **No Frobenius** in the object language — wire splitting/merging not primitive (unlike Part I).
- `paper.txt` is **PDF-extracted** — figures and some symbols unreliable; verify against PDF/LaTeX.
- **Confluence** for general convex systems → Part III (2109.06049).
- **Compact closed / trace** not assumed — loops cannot be pulled aside (Example 32).
- Complexity: subgraph isomorphism for matching is hard in general; fixed small LHS helps (Ullmann-style for bounded patterns).

## Terminology: convex sub-hypergraphs (not convex bicategories)

Disambiguation: **convex bicategories** (e.g. in cartesian/linear bicategory literature) are **unrelated**. This paper’s **convexity** is a **subgraph closure** property on directed hypergraphs, ensuring a redex region is a genuine `;`/`⊕` subexpression in `S_Σ`.

## Open questions / things to verify

- Implement **convex match check** on DisCoPy-derived hypergraphs: successors of match outputs should not reach match inputs.
- Can the e-hyp engine’s e-matcher (`functors/carrier_matcher/_ematch.py`) express convex hypergraph patterns, or is a dedicated DPO engine needed?
- Should `theories/symmetric.py` be combined with the trace axioms of `theories/traced.py` for loop-heavy diagrams, or reject non-convex matches?
- Compare **Chyp** convex matcher implementation against Def. 33 literally.

## References to follow up

| Paper | arXiv | Relevance |
|-------|-------|-----------|
| String Diagram Rewrite Theory I | 2012.01847 | Frobenius + full DPOI |
| String Diagram Rewrite Theory III | 2109.06049 | Confluence, critical pairs |
| Power pasting diagrams | — | FSA non-confluence source |
| Ullmann subgraph isomorphism | — | Match enumeration |
| AC canonicalisation in SMCs | 2504.14340 | Candidate basis for future e-hypergraph work |

## File map

- `alphaxiv.md` — readable full text (primary)
- `src/` — LaTeX e-print (`part2-final.tex` + TikZ figures)
- `paper.pdf` / `paper.txt` — original PDF and lossy text extraction (superseded)
- `metadata.atom` — bibliographic metadata
- `arxiv-id.txt` — `2104.14686`
- `SOURCE.md` — provenance
- `NOTES.md` — this file

## Connection to the e-hyp engine

| Part II concept | e-hyp engine |
|-----------------|------------------|
| SMC rewriting modulo laws | Equality saturation of `theories/monoidal.py` / `theories/symmetric.py` on the carrier |
| Interchange law | `INTERCHANGE` axiom in `theories/monoidal.py`; tested in `tests/theories/monoidal.py` |
| Hypergraph semantics | **Not implemented** — no MAC-cospan model |
| Convex DPO matching | **Not implemented** — the matcher is e-matching, not DPO |
| Monogamy / acyclicity | **Not enforced** as a DPO side condition |
| Frobenius | `theories/frobenius.py` (partial axiom set; full structure via the `FROBENIUS` enrichment) |

**Possible pipeline (design hypothesis):** DisCoPy → monogamous acyclic cospan → convex mono match → boundary complement (unique) → pushout → term readback. Term-tree saturation remains correct for closed terms without feedback; incomplete when rules must slide past cycles.

## Key equations (SMC laws, from Figure 1)

Associativity and units:

```
(s ; t) ; u = s ; (t ; u)          id_n ; s = s = s ; id_m
(s ⊕ t) ⊕ u = s ⊕ (t ⊕ u)          id_0 ⊕ s = s = s ⊕ id_0
```

Interchange:

```
(s ; u) ⊕ (t ; v) = (s ⊕ t) ; (u ⊕ v)
```

Symmetry:

```
σ_{m,n} ; σ_{n,m} = id_{m+n}
```

These match the `theories/monoidal.py` axioms (`ASSOC_COMPOSE`, `UNIT_LEFT`/`UNIT_RIGHT`, `ASSOC_TENSOR`, `INTERCHANGE`) and `theories/symmetric.py` (`SWAP_INVOL`, `SWAP_NAT`).

## Convex vs Frobenius (decision guide)

| Setting | Combinatorial model | Rewriting mechanism |
|---------|--------------------|---------------------|
| SMC only | Monogamous acyclic cospans | **Convex DPOI** (this paper) |
| SMC + Frobenius | All cospans (mod iso) | **Full DPOI** (Part I) |
| e-hyp engine | Cells in the e-graph carrier | Equality saturation (neither DPO) |

Choose Part II when wires must stay **non-branching** (copy/discard not axioms). Choose Part I when circuits, spiders, or connectivity-quotiented diagrams are native.
