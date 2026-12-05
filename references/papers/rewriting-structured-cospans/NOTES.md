---
type: paper
key: cicala-2020-rewriting-structured-cospans
title: "Rewriting Structured Cospans"
authors: [Cicala]
year: 2020
venue: "arXiv preprint"
arxiv: "2001.09029"
url: "https://arxiv.org/abs/2001.09029"
slug: rewriting-structured-cospans
summary: >
  Extends Baez-Courser structured cospans with a DPO rewriting theory on the
  vertical category of structured cospans, which is adhesive (and often a topos)
  under mild adjunction conditions. Rewrite rules fix interfaces while changing
  the apex; for hypergraphs, Petri nets, and typed variants a grammar induces the
  same rewrite language as its discrete grammar, enabling an inductive definition
  of rewriting parallel to operational DPO.
consult_for: >
  When e-hyp engine work touches DPO foundations on (structured) cospans —
  interface-fixed rewrite rules, adhesivity of the rewrite category — as a
  complement to the Bonchi operational DPO line.
---
# Rewriting Structured Cospans

**Cite as:** Cicala (2020), *Rewriting Structured Cospans* · **arXiv:** [2001.09029](https://arxiv.org/abs/2001.09029) · **Source:** see `SOURCE.md`

## TL;DR

Extends **Baez–Courser structured cospans** with a **DPO rewriting theory** on the vertical category `${}_L\mathsf{StrCsp}$` (structured cospans as objects). Under mild adjunction conditions (adhesive $\mathsf{X,A}$ + $L$ preserves pullbacks), `${}_L\mathsf{StrCsp}$ is **adhesive** (Thm 3.3) and often a **topos** (Thm 3.4). Rewrite rules fix **interfaces** $La, Lb$ while changing the apex $x$. Main application (§4): for **directed/undirected hypergraphs**, Petri nets, and typed slice variants, a grammar $(\mathsf{X},P)$ induces the **same rewrite language** as its **discrete grammar** $(\mathsf{X},P_\flat)$ — enabling an **inductive** (2-categorical) definition of rewriting parallel to operational DPO (Thm 4.16).

## When to consult this paper

Use when e-hyp engine work touches:

- **Categorical foundations of open-network / cospan rewriting** — complements Bonchi DPOI (string diagrams) with Baez–Courser structured cospans
- **Interface-fixed rules** — rules that fix dom/cod (interfaces) while rewriting the interior (as in the predecessor prototype's diagram rules, not published); Cicala's structured cospan rules (Def 3.6) are the same design pattern
- **Why hypergraph DPO can use discrete interface types** — Prop 4.7/4.8: $(\mathsf{DHGraph},P) \equiv (\mathsf{DHGraph},P_\flat)$; cites Bonchi presheaf hypergraphs (Def 4.6)
- **Inductive vs operational rewrite semantics** — alternative to proof-by-DPO-pushout; encodes $\mathrm{Lang}(G)$ in 2-cells of $\mathbf{Lang}(G')$
- **Adhesivity of cospan categories** — when `${}_L\mathsf{StrCsp}$ supports vanilla DPO (Local Church-Rosser, concurrency from Lack–Sobociński)

Do **not** use for:

- **Convex DPOI / SMC string diagrams** → Bonchi I–II, chyp
- **Relational e-matching / EqSat** → Zhang et al., egglog
- **E-hypergraphs / EDPOI / semilattice enrichment** → Tiurin et al.
- **Generic join / WCOJ** → Ngo et al. 2018 (different paper)

## Key contributions

1. Category `${}_L\mathsf{StrCsp}$`: objects = structured cospans $La \to x \leftarrow Lb$; morphisms = commutative triples $(Lf, g, Lh)$.
2. **Adhesivity / topos conditions** on $L \dashv R \colon \mathsf{X} \to \mathsf{A}$ (Def 3.2) ⇒ DPO rewriting on structured cospans.
3. **Structured cospan rewrite rules** (Def 3.6): span of cospans fixing interface types; interfaces not rewritten.
4. Language $\mathbf{Lang}({}_L\mathsf{StrCsp}, P)$ as **free 2-category** on a computad (Def 3.11) — 1-cells compose cospans, 2-cells compose rewrites.
5. **Discrete grammar equivalence** for hypergraphs (Prop 4.7, 4.8), Petri nets, typed slices — $P$ and $P_\flat$ same language.
6. **Inductive rewriting** (Thm 4.16): $\mathrm{Lang}(G) \simeq \mathbf{Lang}(G')(L0,L0)$ when $G$ and $G_\flat$ agree.

## Method

### Structured cospans (Baez–Courser recap)

Functor $L \colon \mathsf{A} \to \mathsf{X}$; structured cospan:

```
La → x ← Lb
```

Interpreted as network $x$ with inputs $La$ and outputs $Lb$. Horizontal composition in ${}_L\mathsf{Csp}$ by pushout:

```
(La → x ← Lb → y ← Lc)  ↦  (La → x +_{Lb} y ← Lc)
```

Double category ${}_L\mathbb{C}\mathbf{sp}$: horizontal = composition above; vertical = `${}_L\mathsf{StrCsp}$`.

### DPO rewriting (adhesive baseline)

Grammar $(\mathsf{C}, P)$: adhesive $\mathsf{C}$ + rules $\ell \leftarrow k \to r$ (monic legs). Apply via double pushout:

```
        L ◄── K ──► R
        │         │
        ▼         ▼
        G ◄── C ──► H
```

Rewrite relation $\ell' \rightsquigarrow r'$; study $\rightsquigarrow^*$ or 1-category $\mathrm{Lang}(\mathsf{C},P)$.

### Adhesivity of `${}_L\mathsf{StrCsp}$` (§3.1)

**Adhesivity condition:** $\mathsf{X}, \mathsf{A}$ adhesive; $L$ preserves pullbacks.

**Theorem 3.3:** ${}_L\mathsf{StrCsp}$ is adhesive.

**Topos condition:** $L \dashv R$ is a geometric morphism between topoi.

**Theorem 3.4:** ${}_L\mathsf{StrCsp}$ is a topos (via Artin glueing / comma category $(\mathsf{A}\times\mathsf{A})\downarrow \Delta R$).

**Theorem 3.5:** Functorial construction ${}_{(-)}\mathsf{StrCsp}$ on geometric morphisms.

### Structured cospan rules (§3.2)

Rule = span of cospans (top → bottom), monic legs, **interfaces fixed**:

```
x'          (apex LHS cospan)
 ↓ ↓
La → x ← Lb   rewritten to   La → x'' ← Lb
```

Not arbitrary monic spans in `${}_L\mathsf{StrCsp}$ — input/output types $a,b$ and legs $La, Lb$ are preserved.

Derived rules closed under DPO (Prop 3.9).

### Discrete grammars (§4.2–4.3)

Discrete comonad: $\flat \coloneqq LR$ with **monic counit** $\varepsilon \colon \flat x \to x$.

For rule $\ell \leftarrow k \to r$, discrete variant uses $\flat k$:

```
P_flat contains:  ℓ ← k ← ε  flat k  ─ε→  k  → r
```

**Lemma 4.4:** If every derived rule admits pushout complement to $\flat k \to k \to k'$, then $(\mathsf{X},P)$ and $(\mathsf{X},P_\flat)$ have the **same language**.

**Hypergraphs (Def 4.6):** Following Bonchi et al., directed hypergraphs $\mathsf{DHGraph} = [\mathsf{DH}^{op}, \Set]$; undirected $\mathsf{HGraph} = [\mathsf{H}^{op}, \Set]$. Discrete $L \colon \Set \to \mathsf{DHGraph}$ / $\mathsf{HGraph}$.

**Proposition 4.7 / 4.8:** Directed and undirected hypergraph grammars agree with their discrete versions.

**Corollary 4.14:** Same for typed (slice) graph/hypergraph grammars.

### Inductive viewpoint (§4.4)

Closed network $x$ represented as cospan $L0 \to x \leftarrow L0$.

Build structured cospan grammar $G' = ({}_L\mathsf{StrCsp}, P'_\flat)$ from discrete rules of $G$.

**Theorem 4.16:** If $\mathrm{Lang}(G) = \mathrm{Lang}(G_\flat)$, then

```
Lang(G)  ≃  Lang(G')(L0, L0)
```

(1-category of rewrites ↔ hom-category of 2-category at empty interface.)

## Results

- **Theoretical:** adhesive/topos structure for structured cospans; DPO + 2-categorical language; hypergraph/Petri **discrete grammar equivalence**; inductive rewriting framework.
- **No implementation / benchmarks** — pure category theory + rewriting foundations.

## Assumptions & limitations

| Limitation | Implication for e-hyp engine |
|------------|----------------------------|
| **Vanilla DPO**, not DPOI/convex | Bonchi-II convex matches still needed for SMC adequacy without Frobenius |
| **Interfaces fixed in rules** | Matches rules with the same dom/cod; not general span rewriting on `${}_L\mathsf{Csp}$ horizontal category |
| **Adhesivity / geometric morphism** hypotheses | Must check for each $L \dashv R$ (discopy hypergraphs: empirical, not cited here) |
| **Presheaf hypergraphs ≠ Bonchi MACsp** | Def 4.6 is full presheaf topos; Bonchi-II image is monogamous acyclic **subcategory** |
| **No equality saturation / e-classes** | Orthogonal to egg/Tiurin line |
| **2-categorical language is abstract** | No algorithm for match/search; operational DPO is what chyp implements |

## Connection to e-hyp engine

Mapping notes written against the predecessor prototype; names below are historical.

| Cicala | e-hyp engine |
|--------|------------|
| Structured cospan $La \to x \leftarrow Lb$ | `discopy.Hypergraph` cospan / `EHypergraph.from_diagram` |
| `${}_L\mathsf{StrCsp}$ object | Open hypergraph with fixed boundary |
| Structured cospan rule (Def 3.6) | `DiagramRule(lhs, rhs)` — same dom/cod |
| DPO on adhesive category | `destructive.rewrite_once`, chyp `dpo` |
| Discrete grammar $P_\flat$ | Rules whose interface $k$ is discrete-only (spider/boundary-only apex) |
| Hypergraph presheaf (Bonchi cite) | Theoretical container for Bonchi-I/II hypergraphs |
| $\mathbf{Lang}$ 2-category | Future: proof certificates as 2-cells (related to `ProofForest` / Tiurin) |
| Inductive Thm 4.16 | **Not implemented** — operational saturation is what we ship |

**Gap vs Bonchi-II:** Bonchi proves **sound & complete** rewriting for SMC via **convex DPOI** on MACsp. Cicala proves **adhesivity** of structured cospans and **language equivalence** $P \equiv P_\flat$ for hypergraphs — different theorems. Use Cicala for **why interface-fixed DPO is well-founded**; use Bonchi for **matcher correctness on string diagrams**.

## Open questions / things to verify

1. Does discopy's `Hypergraph` adjunction $L \colon \Set \to \mathsf{Graph}$ (discrete) satisfy Cicala's adhesivity condition formally?
2. Is **non-destructive** (additive) rewriting (add RHS, merge boundaries) compatible with structured cospan 2-cell semantics?
3. Does $P \equiv P_\flat$ suggest we can restrict **e-hypergraph rules** to discrete-interface patterns without losing expressiveness?
4. Relationship to **Tiurin EDPOI** extended interfaces — Cicala fixes $La,Lb$; Tiurin allows internal interface change.

## References to follow up

| Paper | ID / cite | Relevance |
|-------|-----------|-----------|
| Baez & Courser, structured cospans | arXiv:1911.02659 | Original open-network framework |
| Bonchi et al., hypergraphs as presheaves | cited as [8] in paper | Def 4.6; links to Bonchi rewrite theory |
| Lack & Sobociński, adhesive categories | JACM 2005 | DPO foundation |
| Gadducci & Heckel, inductive graph rewriting | 1998 | Precursor to §4 |
| Bonchi string diagram rewrite I–II | 2012.01847, 2104.14686 | SMC/convex DPOI |
| Tiurin e-hypergraphs | 2406.15882 | Equality + EDPOI |

## File map

- `alphaxiv.md` — readable full text (alphaXiv, enriched 2026-05-27)
- `paper.html` — arXiv HTML with exact equations (MathML `alttext`)
- `src/reopn-arxiv-v2.tex` — LaTeX entry point
- `src/assets/` — 44 TikZ diagram `.tex` files (one per figure); key files: `spanStrCsp.tex` (rule shape), `vk-cube.tex` (adhesivity), `derivedRule.tex`, `computadTwoCell.tex`
- `SOURCE.md` — provenance (updated 2026-05-27 with all three layers)
- `arxiv-id.txt` — `2001.09029v2`
- `NOTES.md` — this file

## Key equations (verbatim)

**Structured cospan:**

```
La → x ← Lb
```

**Horizontal composition:**

```
(La → x ← Lb → y ← Lc)  ↦  (La → x +_{Lb} y ← Lc)
```

**DPO grammar:**

```
(C, P)   where   P = { ℓ_j ← k_j → r_j }
```

**Discrete rule expansion:**

```
ℓ ← k ←^{ε} flat k ─^{ε}→ k → r
```

**Main inductive equivalence (Thm 4.16):**

```
Lang(G)  ≃  Lang(G')(L0, L0)
```

when `Lang(G) = Lang(G_flat)`.

**Directed hypergraph presheaf site:**

```
DH(N, (n,m)) := {s_1,…,s_n} + {t_1,…,t_m}
```
