---
type: paper
key: tiurin-2024-e-hypergraphs
title: "Equivalence Hypergraphs: DPO Rewriting for Monoidal E-Graphs"
authors: [Tiurin, Barrett, Ghica, Hu]
year: 2024
venue: "arXiv preprint"
arxiv: "2406.15882"
url: "https://arxiv.org/abs/2406.15882"
slug: e-hypergraphs
summary: >
  Gives a categorical semantics for e-graphs as morphisms in a semilattice-enriched
  symmetric monoidal category, with a combinatorial representation as e-hypergraphs
  (hierarchical hypergraphs with e-boxes and a consistency relation). Extended DPOI
  rewriting is sound and complete for enriched-morphism equality, generalising
  egg-style e-graphs from Cartesian/algebraic to monoidal theories.
consult_for: >
  The reference for DPO rewriting on e-hypergraphs — string diagram rewriting
  beyond relational e-matching, matching modulo e-box structure, and
  convex/down-closed matching.
---

# Equivalence Hypergraphs: DPO Rewriting for Monoidal E-Graphs

**Cite as:** Tiurin et al. (2024), *Equivalence Hypergraphs: DPO Rewriting for Monoidal E-Graphs* · **arXiv:** [2406.15882](https://arxiv.org/abs/2406.15882) · **Source:** see `SOURCE.md`

## TL;DR

E-graphs (equality saturation) get a **categorical semantics**: morphisms in a **semilattice-enriched** symmetric monoidal category (SMC), where e-classes are formal joins `f + g`. The combinatorial representation is **e-hypergraphs** — hierarchical hypergraphs with **e-boxes** (hierarchical edges labelled ⊥) and a **consistency relation** partitioning components inside each box. **Extended DPOI rewriting** (double pushout with interfaces, adapted for nested e-boxes) is **sound and complete** for equality of enriched morphisms. Classical e-graph rewrites commute with this translation. The theory generalises egg-style e-graphs from **Cartesian/algebraic** to **monoidal** theories (string diagrams, DisCoPy, quantum circuits, linguistics).

## When to consult this paper

Consult this paper whenever e-hyp engine work touches:

- **DPO e-hypergraphs** — this paper defines the target semantics for the additive ⊥ e-box, which the e-hyp engine does not ship
- **String diagram rewriting** beyond relational e-matching on plain e-graphs — especially **matching modulo e-box structure** (the paper sketches but does not fully implement **e-matching**; see commented intro §1.6)
- **`ehyp/theories/monoidal.py`** and the DisCoPy bridge functors (`ehyp/functors/diagram_carrier.py`, `carrier_diagram.py`) — interchange, tensor, composition laws live in SMC; e-hypergraphs are the combinatorial backend Bonchi et al. extended with semilattice enrichment
- **Non-destructive equality saturation on monoidal theories** — e-rewriting as `G' ↦ G' + R` inside an e-box rather than replacing a single term
- **Cartesian e-graph ↔ string diagram translation** — copy/delete nodes, edges to e-classes not inner nodes, delete nodes marking which class-level wires connect where
- **Why SMC equations disappear from the representation but semilattice equations do not** — guides what an e-graph carrier quotients (congruence) vs what a hypergraph backend would still rewrite explicitly
- **Convex / down-closed matching** — required for completeness of DPOI; relevant if implementing subgraph rewrite rather than relational join matching

Do **not** use this paper as the primary source for **relational e-matching** (Zhang et al.) or **egg's algorithmics** (Willsey et al.) — cite those for join-based matching and union-find saturation loops.

## Key contributions

1. **Semilattice-enriched SMCs** axiomatise e-graph e-classes: hom-sets are semilattices with distributivity over `;` and `⊗`.
2. **E-hypergraphs** extend Bonchi–Sobociński–Zanasi hypergraphs with child order `<` and per-parent equivalence `☺` (consistency).
3. **Extended cospans** `n → n' → G ← m' ← m` track external *and* internal (e-box) interfaces.
4. **EDPOI rewriting** — DPOI with boundary complements adapted for nested e-boxes and changing internal interfaces.
5. **Soundness & completeness:** `S⁺(Σ, ℰ) ≅ MDAEcospans / (𝒮, ℰ)` where `𝒮` = structural semilattice rewrite schemata.
6. **E-graph bridge:** canonical acyclic connected e-graphs embed into enriched Cartesian SMTs; e-graph steps ↔ EDPOI rewrites (commuting diagram).

## Method

### 1. From e-graphs to enriched string diagrams

Equality saturation keeps a **set** of equivalent programs; e-graphs compactly represent that set. The paper models e-classes as **join** of morphisms:

```
infer{f₁ + … + fₙ : A → B}{ {fᵢ : A → B}ᵢ }
```

Semilattice-enriched categories require (among other axioms):

```
f ; (g + h) = f;g + f;h          (f + g) ; h = f;h + g;h
f ⊗ (g + h) = f⊗g + f⊗h          (f + g) ⊗ h = f⊗h + g⊗h
```

Free enrichment: `S(Σ)⁺ = ℱ(S(Σ))` where `ℱ` freely adds formal `+` to hom-sets.

**E-graph vs e-hypergraph (Cartesian case):**
- Conventional e-graph: edges attach to nodes *inside* e-classes.
- E-hypergraph: edges attach to the **e-class (dashed box)**; **copy** (contraction) and **delete** (weakening) nodes inside boxes route wires to the correct inner node.
- Translation in Fig. e-graph-example: `(a*2)/2` rewrites with shift-left, assoc, div rules — string diagram degree of sharing matches e-graph sharing.

**Scope:** paper focuses on **acyclic** e-graphs; cycles need trace (Ghica et al. 2023) — noted as future work.

### 2. Plain hypergraphs and DPOI (Bonchi et al. recap)

Hypergraph over signature `Σ`: `(V, E, s, t, l)` with `s,t : E → V*` (multi-source/target), label `l(e) : m → n` when `|s(e)|=m`, `|t(e)|=n`.

MDA (monogamous directed acyclic) cospan `n → G ← m`:
- DAG; interface maps mono; vertex in/out-degree ≤ 1; sources = image of `f`; sinks = image of `g`.

**Theorem (Bonchi et al.):** `S(Σ) ≅ MDAHypI(Σ)`.

**DPOI rewrite rule** encoded as span:

```
L ← i+j → R
```

Applied to host `G ← n+m → H` via two pushout squares (delete `L` from match, insert `R`). **Boundary complement** ensures glued interfaces stay MDA. **Convex match:** image of `L` is a **convex subgraph** (all paths between matched vertices stay inside). Then DPOI is complete for `S(Σ, ℰ)`.

### 3. E-hypergraph definition

**Definition (e-hypergraph):** tuple `(V, E, s, t, l, <, ☺)` where:
- `(V,E,s,t)` is an unlabelled hypergraph
- `l : E → Σ + {⊥}` — `⊥` labels **hierarchical edges** (e-boxes)
- `<` strict partial order on `V+E` (**child relation**); write `e <^μ x` for immediate parent
- Parents of any node are exclusively hierarchical edges; each node has **at most one** immediate parent
- Maximal edges cannot be labelled ⊥
- `<^μ` respects edge-vertex connectivity
- `☺` = ⋃ₚ `☺ₚ` — equivalence on siblings sharing parent `p`, closed under connectivity; **non-trivial** (`☺ₚ` ≠ full square)

Intuition: dashed e-box = hierarchical edge; dashed vertical lines = consistency classes inside the box.

**Extended cospan:**

```
n ──f_ext──► n' ──f_int──► G ◄──g_int── m' ◄──g_ext── m
```

External interfaces `n,m`; internal `n',m'`; strictly internal = `n' \ f_ext(n)`. Composition via pushout on shared internal feet, then coproduct glue (Fig. pushout_e_cospans).

**MDA + well-typed:** for each e-box, consistency classes match input/output arity.

Category **`MEHypI(Σ)`** = well-typed MDA extended cospans / EDPOI rules `𝒮`.

### 4. Join on e-hypergraphs (`+`)

Two cospans `f, g` join by introducing a new hierarchical edge whose children are the two carriers in **different** consistency classes (Fig. A+B). This realises semilattice enrichment combinatorially.

### 5. EDPOI rewriting (main technical contribution)

Rewrite rules are extended cospans with **matching external** but not necessarily **internal** interfaces:

```
L ← i'+j' ← i+j → i''+j'' → R
```

Encoded as span `L ← n'+m' ← n+m → n''+m'' → R`.

**Extended boundary complement:** pushout complement `i+j → L^⊥ → G` for match `m : L → G`; `m(L)` must be **convex down-closed**; interface gluing respects `☺` and top-level vs nested occurrence (Def. boundary_new).

**Convex EDPOI rewrite** `G ⇛ H`: DPOI square + pushouts + internal interface update:

```
n'' = n' \ (i' \ i) + (i'' \ i)      k'' = k' \ (j' \ j) + (j'' \ j)
```

Structural rules `𝒮` from Fig. string-equations; **commutativity of `+`** absorbed by cospan isomorphism.

### 6. Soundness and completeness

**Proposition:** `MEHypI(Σ) / 𝒮` is a semilattice-enriched PROP.

**Theorem:**

```
S(Σ)⁺ ≅ MDAHypI(Σ)⁺ ≅ MDAEcospans / 𝒮
```

**Full completeness:** for equations `ℰ` on `Σ`-terms,

```
S⁺(Σ, ℰ) ≅ MDAEcospans / (𝒮, ℰ)
```

Literal meaning: `f = g` in the free enriched SMT iff `⟦f⟧ ⇛*_{ℰ} ⟦g⟧` via EDPOI rewrites (structural + theory).

**E-graph corollary:** for canonical acyclic connected e-graphs over Cartesian `(Σ_C, ℰ_C)`, translation `⟦-⟧` into `MEHypI(Σ_C)/(𝒮,ℰ_C)` commutes:

```
e₁ ⇝ e₂   ⟹   ⟦e₁⟧ ⇛* ⟦e₂⟧
```

(`⇝` = egg-style merge/add nodes; `⇛*` = EDPOI rewrite closure.)

### 7. E-matching sketch (future algorithmics)

Commented intro section: naive DPO requires **unsharing** e-boxes before a redex appears. Proposed **e-matching** = minimal sub-e-hypergraph containing redex modulo e-boxes; **e-rewriting:** `G' ↦ G' + R`. The e-hyp engine's matcher (an interpreted conjunctive-query join, `docs/SEMANTICS.md` §11) is a different path; this paper supplies the **correctness target** for a hypergraph backend.

## Results

- **Theoretical:** equivalence of enriched PROPs and quotient of e-hypergraph cospans; DPO rewriting formalises e-graph equality for Cartesian case.
- **No benchmarks** — implementation left to future work (Chyp: plain MDA hypergraphs only).

## Assumptions & limitations

| Limitation | Implication for e-hyp engine |
|------------|---------------------------|
| **Acyclic** e-graphs / diagrams only | DisCoPy diagrams with cycles need trace enrichment (not covered) |
| **No terms `0 → 0`** (except unit) | Signatures must avoid scalar-only morphisms for clean EDPOI |
| **Semilattice `+` unbounded** (no empty join) | Empty e-class not formalised as `0`; matches egg (non-empty classes) |
| **Associativity/idempotence of `+` via rewrite**, not quotient | Extra EDPOI rules still needed; only commutativity is free |
| **Pushouts not always exist** in `EHyp(Σ)` | Restriction to MDA extended cospans + rules arising in practice |
| **Naive DPO matching inefficient** | e-matching undefined here; a join-based matcher remains the practical choice |
| **Canonical connected e-graphs** for translation | Multi-component / non-canonical graphs need extra conventions |
| **paper.html truncated** | Use LaTeX source for any citation of defs/theorems |

## Open questions / things to verify

1. **e-matching algorithm** — convex down-closed match is semantic, not an implementation. Relation to relational e-matching when e-boxes are flat `+`?
2. **Batching** — EDPOI is host pushouts; a batched/columnar formulation would need separate design.
3. **Identity laws** — e-hypergraphs assume full SMC; check which identity/interchange laws a given `ehyp/theories/` presentation states before claiming equivalence.
4. **`G' + R` vs `merge(lhs,rhs)`** — semantically aligned; worth proving on a small string-diagram example.
5. **Extract / cost** — paper: minimal graph size; no link to the e-hyp engine extractor yet.

## References to follow up

| Paper | arXiv / cite | Relevance |
|-------|--------------|-----------|
| String Diagram Rewrite Theory I (Bonchi, Gadducci, Kissinger, Sobociński, Zanasi) `[bonchi-2022-string-diagrams-i]`; II, III `[bonchi-2022-string-diagrams-ii]`, `[bonchi-2022-string-diagrams-iii]` | [2012.01847](https://arxiv.org/abs/2012.01847) (I) | Plain hypergraph DPOI baseline |
| egg (Willsey et al.) `[willsey-2021-egg]` | [2004.03082](https://arxiv.org/abs/2004.03082) | Practical e-graphs / equality saturation |
| Relational e-matching (Zhang et al.) `[zhang-2022-relational-e-matching]` | [2108.02290](https://arxiv.org/abs/2108.02290) | Related prior art: e-matching as conjunctive queries |
| Rewriting modulo traced comonoid structure (Ghica, Kaye) `[ghica-2026-rewriting-traced-comonoid]` | — | Cycles / trace for full e-graphs |
| String diagrams for λ-calculi and functional computation (Ghica, Zanasi) `[ghica-2023-string-diagrams-lambda-calculi]` | [2305.18945](https://arxiv.org/abs/2305.18945) | Related hierarchical 2D syntax |
| Chyp (reference repo) | `references/repos/chyp.md` | MDA hypergraph prover; no e-boxes yet |

## File map

- `paper.html` — ar5iv HTML (**truncated** — fatal LaTeXML error)
- `SOURCE.md` — provenance and re-fetch instructions
- `arxiv-id.txt` — `2406.15882`
- `NOTES.md` — this file
- LaTeX source (not redistributed): fetch via `arxiv.org/e-print/2406.15882` — entry `Monoidal_EGraphs.tex`

## Key equations

**Semilattice enrichment (composition):**

```
f ; (g + h) = f;g + f;h          (f + g) ; h = f;h + g;h
```

**Semilattice enrichment (tensor):**

```
f ⊗ (g + h) = f ⊗ g + f ⊗ h      (f + g) ⊗ h = f ⊗ h + g ⊗ h
```

**Internal interface update under EDPOI rewrite:**

```
n'' = n' \ (i' \ i) + (i'' \ i)      k'' = k' \ (j' \ j) + (j'' \ j)
```

**Full completeness (characterisation):**

```
f = g  in  S⁺(Σ, ℰ)   ⟺   ⟦f⟧ ⇛*_{𝒮,ℰ} ⟦g⟧
```

**E-hypergraph data:**

```
G = (V, E, s, t, l, <, ☺)    with    l : E → Σ + {⊥}
```

**Extended cospan shape:**

```
n ──f_ext──► n' ──f_int──► G ◄──g_int── m' ◄──g_ext── m
```

**DPOI rewrite span:**

```
G ← n+m → H     via rule     L ← i+j → R
```

(two pushout squares; convex match + boundary complement)

## Connection to e-hyp engine

The e-hyp engine carrier is a columnar store with an enriched union-find and an interpreted conjunctive-query matcher (`ARCHITECTURE.md` §4, `docs/SEMANTICS.md` §3, §11). This paper's target is **e-hypergraph + EDPOI** for semilattice-enriched SMCs — the design target for the additive ⊥ e-box, which is not shipped. Hook for `ehyp/theories/monoidal.py` and the DisCoPy bridge functors: monoidal generalisation; the Cartesian specialisation recovers classical e-graphs.
