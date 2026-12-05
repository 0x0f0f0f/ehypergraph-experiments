---
type: paper
key: thune-2026-predicate-egraphs
title: "Predicate E-Graphs with Symbolic Conditional Rewriting"
authors: [Ågren Thuné, Borgström, Eriksson, Högberg, Weber, Wrigstad]
year: 2026
venue: "EGRAPHS 2026"
url: "https://pldi26.sigplan.org/details/egraphs-2026-papers/3/Predicate-E-Graphs-with-Symbolic-Conditional-Rewriting"
slug: predicate-egraphs
summary: >
  Work-in-progress extended abstract that generalises coloured e-graphs to *predicate*
  e-graphs: each colour carries a set of Boolean assumptions (facts = terms congruent to
  true), and colours form a rooted *directed graph* (not a tree) whose edges encode an
  implication/subsumption preorder on those fact sets. Edges are added dynamically (SMT-checked),
  colours in a cycle are merged, enabling symbolic conditional rewriting φ ⊢ p→q applied without
  proving the guard up front.
consult_for: >
  Guarded / conditional doctrine rules, assumption-indexed rewriting, and implication-ordered
  context lattices — how to attach preconditions to equivalences and only fire a rule where its
  guard holds, or introduce a fresh guarded context on demand.
---

# Predicate E-Graphs with Symbolic Conditional Rewriting

**Cite as:** Ågren Thuné et al. (2026), *Predicate E-Graphs with Symbolic Conditional Rewriting* (EGRAPHS 2026, extended abstract) · **Source:** see `SOURCE.md`

> Lossy caveat: this note is written from `paper.txt` (PDF text extraction of the extended
> abstract). Displayed math is degraded — subscripts, `▷`/`▶`/`⊤`/`≡c` symbols reconstructed
> best-effort. Verify any equation against `paper.pdf` before relying on it.

## TL;DR

E-graphs cannot say "t and t′ are equal *under precondition φ*". Coloured e-graphs (Singher &
Itzhaky, "Easter egg", FMCAD 2024) already index a *tree* of congruences by opaque colours.
This paper takes the next step: a **predicate e-graph** associates every colour with a set of
**assumptions** — Boolean terms it holds congruent to `true` — and lets colours form a rooted
**directed graph** whose edges `c1 ▷ c2` mean "the facts of c1 subsume (imply) the facts of c2".
Because assumptions are ordinary terms stored *in the e-graphs themselves*, rewriting can make two
colours' fact sets equal; edges are discovered dynamically (e.g. by an SMT solver like Z3), and a
`▷` cycle forces the colours to be identified and their e-graphs merged. This supports **symbolic
conditional rewriting**: apply `φ ⊢ p→q` by finding a child colour that validates φ, or minting a
fresh colour that assumes φ — without proving φ up front.

## When to consult this paper

`ehyp` may need conditional / guarded rewrite rules per doctrine (a rule sound only under a
side-condition). Consult when designing:

- **Guarded doctrine rules** `φ ⊢ p → q` — how to represent "this equation holds only under
  assumption φ" without polluting the unconditional congruence.
- **Context-dependent / assumption-indexed rewriting** — a lattice of contexts where deeper
  contexts equate more, and rules unlock as more facts hold.
- **Implication-ordered context structure** — colours as a DAG (not a tree) compatible with an
  implication preorder, edges added dynamically, contexts merged on cycle. Maps onto the
  project's interest in *directed* equality and enriched union-find (the enrichment on the UF
  pointer is a natural place to carry a colour/assumption tag; cf. `docs/SEMANTICS.md` §3).
- **Merging e-graphs** — identifying two contexts requires fusing their carriers (relevant to any
  "compose/merge two saturated states" operation).

Note this is an extended abstract: ideas and invariants, no algorithm or proof yet.

## Key contributions

- **Predicate e-graph** — coloured e-graphs where each colour `c` carries `facts(c)`, the terms
  equivalent to `true` in c's e-graph, and the colour structure is a directed graph compatible with
  implication on fact sets.
- **DAG (not tree) of colours** — a colour may have several direct "parents"; `c1 ▷ c2` (path)
  means c1's facts subsume c2's. Every colour has a path to the root `•`.
- **Dynamic edge addition** — implication between fact sets is checked at runtime (SMT / Z3),
  periodically and with *tunable effort*; a proven implication adds a `▷` edge, which requires
  copying c2's nodes/equivalences into c1 (union of node sets + fuse overlapping e-classes).
- **Colour identification on cycles** — all colours in a `▷` cycle denote the same equivalence, so
  they are merged (via a union-find over colours). Equivalence classes of colours modulo cycles
  form a rooted DAG.
- **Symbolic conditional rewriting** — `symbMatch` finds matches whose parts live in different
  colours, then `addColour` mints a fresh colour under which the whole match holds; a conditional
  rule fires against an existing validating child colour or creates one.

## Method

**E-graph (their formal model).** An e-graph is `(E, H, find)` with valid IDs `E ⊆ 𝓔`, hash-cons
`H : N_E ⇀ E`, union-find `find : E → E`. The e-class map is derived (extracted from PDF — verify
against paper.pdf):

```
M(e) := { f(e1,…,en) | H(f(find(e1),…,find(en))) = find(e) }
```

Operations: `insert_g : N_g → 𝓔`, `union_g : E_g → E_g → 𝓔`,
`match_g : T_V → 𝒫(E_g × (V ⇀ E_g))`.

**Coloured e-graph (background, from Singher & Itzhaky).** A set `C ⊆ 𝓒` of colours with root `•`,
a parent relation `P : C\{•} → C` forming a *tree*, and a family `(E_c, H_c, find_c)_{c∈C}`.
Well-formedness: if `P(c1)=c2` then c1's equivalence is *coarser* (identifies more) than c2's.

**Predicate e-graph (Def. 3, extracted — verify against paper.pdf).** Given by
- colours `C ⊆ 𝓒` with `• ∈ C`,
- colour paths `▷ ⊆ C × C`,
- component e-graphs `(E_c, H_c, find_c)` for all `c ∈ C`,
- a truth e-class `⊤ ∈ E_•`.

**Fact sets (Def. 4):** `facts(c) := { t ∈ T | t ≡_c true }`. Also `facts(c) = [[⊤]]_c`.

**Colour subsumption (Def. 5):** `c1 ▶ c2` iff `E_{c1} ⊇ E_{c2}` and `∀ e ∈ E_{c2}. M_{c1}(e) ⊇
M_{c2}(e)` — c1 equates at least as many e-nodes as c2.

**Well-formedness (Def. 6, paraphrased — extracted from PDF, verify):**
1. `true ∈ M_•(⊤)` — truth class contains `true` at the root.
2. `▷` is a preorder with `•` minimal: `c ▷ •`, `c ▷ c`, and `a ▷ b ∧ b ▷ c ⇒ a ▷ c`.
3. **Core semantic invariant:** `c1 ▷ c2 ⇒ c1 ▶ c2` (an edge means c1 is coarser / subsumes c2).
   Consequently `c1 ▷ c2 ⇒ facts(c1) ⊇ facts(c2)`.
4. Technical no-collision rule: `e ∈ E_{c1} ∩ E_{c2} ⇒ ∃c. c1 ▷ c ∧ c2 ▷ c ∧ e ∈ E_c`
   (shared IDs must come from a common ancestor).

Not all real implications are detected (inclusion detection is hard) — so `▷` is a *sound but
incomplete* under-approximation of fact-set implication.

**Operations (Def. 7).** Colour-annotated `insert_{g,c}`, `union_{g,c}`, plus:
- `addEdge_g : C_g → C_g → P` — add an edge between existing colours (must restore Def. 6, i.e.
  copy the target's nodes/equivalences into the source).
- `addColour_g : 𝒫(C_g) → P × 𝒞` — create a fresh colour with edges to all given colours, its
  facts = union of their fact sets closed under the union of their congruences.
- `colMatch_{g,c} : T_V → 𝒫(C_g × E × (V ⇀ E))` — match anywhere in the sub-DAG rooted at c;
  returns `(c′, e, θ)` with `c′ ▷ c`.
- `colMatchIn_{g,c} : E_{g,c} → T_V → 𝒫(C_g × (V ⇀ E))` — same, restricted to a given e-class;
  e.g. `colMatchIn_{g,•}(⊤_g, b)` finds the colours where a Boolean term `b` is a fact.

**Symbolic matching (§3.3).**
`symbMatch_{g,c} : T_V → 𝒫(𝒫(C_g) × C_g × E × (V ⇀ C_g × E))` finds matches whose parts live on
possibly diverging `▷` paths, returning `(X, c′, e, σ)` where `X ⊆ C_g` is the set of colours making
the match valid and σ maps variables to colour-annotated e-class IDs. If no single colour hosts the
whole match, `addColour_g(X)` mints one that does. `symbMatch` is implemented by recursion on the
pattern using the match operations.

**Symbolic equality saturation with conditional rules.** For a rule `φ1,…,φn ⊢ p → q`: use
`colMatch`/`symbMatch` to find e-nodes matching `p`; for each match `(c, e, θ)`, check for a child
colour `c′` with `φ_i θ ∈ facts(c′)` for all i. If found, apply the rewrite there; otherwise mint a
fresh child colour that assumes the `φ_i` and apply it. The syntactic facts-membership check avoids
spawning redundant colours. Iterate to saturation; interleave with SMT reasoning that merges colours.

**Worked example (§3).** Colours `•, l, r, o` all `▷ •`, with `facts(l)={a≥1, true}`,
`facts(r)={a≤1, true}`, `facts(o)={a=1, true}`. (1) Add `m` with `m ▷ l`, `m ▷ r`; WF gives
`facts(m) = facts(l) ∪ facts(r)`. (2) Apply condition rewrite rules `true → true∧true` and
`x≥y ∧ x≤y → x=y` inside m, yielding `facts(m) ⊇ {a=1, a≥1, a≤1, true}`; since `facts(m) ⊇ facts(o)`
add `m ▷ o`. (3) Deduce `a=1 ⇒ a≥1 ∧ a≤1`, add `o ▷ m` — this creates a `▷` cycle, so `m` and `o`
are identified and share the merged e-graph.

## Results

None — work-in-progress extended abstract. No benchmarks, no proof. A formalisation and prototype
are stated to be in progress.

## Assumptions & limitations

- **Not a finished result.** No soundness proof, no algorithm spelled out, no evaluation. Design +
  invariants only.
- **Implication detection is incomplete** (and expensive): edges are added only when an implication
  is actually proven (Z3), so `▷` under-approximates true fact-set subsumption. This is by design
  (Def. 6 item 3 is one-directional).
- **Edge/colour addition costs a copy/merge.** `addEdge c1 ▷ c2` must fold c2's nodes and
  equivalences into c1; cycle detection forces e-graph merges. Cost/tradeoffs of implication search
  vs. rewriting are an explicit open study item.
- **Facts are terms in the same language** — assumptions live inside the e-graphs, so reasoning about
  conditions *is* rewriting on conditions; elegant but couples guard reasoning to the term engine.

## Open questions / things to verify

- Verify Definitions 3–7 and the e-class map against `paper.pdf` (subscripts and `▷`/`▶`/`⊤` were
  reconstructed from lossy extraction).
- How does the colour-DAG + union-find-over-colours map onto `ehyp`'s **enriched union-find**
  (σ∈G, v∈Q on the pointer, `docs/SEMANTICS.md` §3)? Could a colour/assumption tag ride the UF pointer
  enrichment rather than a separate structure?
- The project forbids a second store/loop; predicate e-graphs are literally *a family of e-graphs*.
  If ever adopted, guards would have to be modelled inside the one carrier (e.g. assumptions as
  cells, colour edges as directed equalities) — not as parallel stores.
- Relationship of `symbMatch` (cross-context matching + on-demand context creation) to the project's
  theory-composite matcher and its `mask`-driven rule selection.
- Does the `▷` preorder / subsumption lattice compose with the project's *directed* equality story?

## References to follow up

- Singher & Itzhaky, "Easter egg: Equality reasoning based on e-graphs with multiple assumptions"
  (FMCAD 2024) — the **coloured e-graph** basis this directly extends. doi:10.34727/2024/isbn.978-3-85448-065-5_13.
- Willsey, Nandi, Wang, Flatt, Tatlock, Panchekha, "egg: Fast and extensible equality saturation"
  (POPL 2021) — base e-graph / EqSat loop. doi:10.1145/3434304. (See `references/repos/egg.md`.)
- Tate, Stepp, Tatlock, Lerner, "Equality saturation: a new approach to optimization" (POPL 2009).
  doi:10.1145/1480881.1480915.
- de Moura & Bjørner, "Z3: an efficient SMT solver" (TACAS 2008) — the implication oracle.
  doi:10.1007/978-3-540-78800-3_24.

## File map

- `paper.pdf` — the extended abstract (authoritative for math)
- `paper.txt` — PDF-extracted readable text (NOTES.md base; lossy math)
- `source-url.txt` — EGRAPHS 2026 landing page URL
- `SOURCE.md` — provenance (PDF-only, lossy)
