---
type: paper
key: ghica-2026-rewriting-traced-comonoid
title: "Rewriting Modulo Traced Comonoid Structure"
authors: [Ghica, Kaye]
year: 2026
venue: "LMCS 22(1):2 (2026)"
doi: "10.46298/LMCS-22(1:2)2026"
url: "https://lmcs.episciences.org/17228"
slug: rewriting-traced-comonoid
summary: >
  Extends Bonchi hypergraph DPO rewriting to traced symmetric monoidal categories
  with a commutative comonoid (copy/discard, no merge monoid). Partial monogamous
  cospans correspond to traced terms and partial left-monogamous cospans to traced
  comonoid terms; pushout complements are restricted to traced (left-)boundary
  complements, and DPO rewriting on these classes is sound and complete, with
  sequential digital circuits as case study.
consult_for: >
  Dataflow / Cartesian / digital-circuit diagram rewriting (fork + feedback) and
  extending hypergraph DPO rewriting to traced or copy theories, distinct from the
  MAC/convex matching of bonchi-string-diagrams-ii.
---
# Rewriting Modulo Traced Comonoid Structure

**Cite as:** Ghica & Kaye (2026), *Rewriting Modulo Traced Comonoid Structure* · **DOI:** 10.46298/LMCS-22(1:2)2026 · **Source:** see `SOURCE.md`

## TL;DR

Extends Bonchi **hypergraph DPO rewriting** to **traced symmetric monoidal categories with a commutative comonoid** (copy/discard, no merge monoid). **Partial monogamous** cospans ↔ traced terms `TΣ`; **partial left-monogamous** cospans ↔ traced **comonoid** terms `TΣ + CComon`. Pushout complements are restricted to **traced (left-)boundary complements** — strictly between Frobenius (all complements valid) and plain SMC (unique boundary complement). DPO rewriting on these classes is **sound and complete** for equational theories. Case study: **sequential digital circuits** (feedback + gates).

## When to consult this paper

- **Dataflow / cartesian / digital-circuit** diagram rewriting — fork + feedback, **not** compact-closed cups (quantum, signal-flow)
- Extending hypergraph DPO rewriting to **traced** or **Cartesian copy** theories (the e-hyp engine has partial presentations in `theories/traced.py` and `theories/cartesian.py`; distinct from `bonchi-string-diagrams-ii/` MAC/convex matching)
- Understanding **why Frobenius DPO rules are unsound** for traced settings (monoid merges invalid) — Example in §1, Fig. with `e₁ e₂` rewrite
- **Feedback loops** in string diagrams: partial monogamy handles `Tr(id)` loops; partial **left**-monogamy handles **tracing a fork**
- **Not** for binder/e-graph CCC work — see `e-graphs-bindings/`; **not** for GPU relational matching

## Key contributions

1. **PMCsp_D(HypΣ)** — partial monogamous cospans **≅** free traced PROP `TΣ` (Corollary 3.32)
2. **PLMCsp_D(HypΣ)** — partial left-monogamous cospans **≅** `TΣ + CComon` (Theorem 4.14)
3. **Traced boundary complements** (Def 5.16) + **traced DPO** (Def 5.17) — sound/complete for `TΣ` (Thm 5.24)
4. **Traced left-boundary complements** (Def 5.25) — sound/complete for `TΣ + CComon` (Thm 5.29)
5. Case studies: Cartesian product comonoid; **GKS24 sequential circuits** operational semantics via graph rewrite

## Method

### Motivation: a gap between Frobenius and SMC

| Structure | Wires | Typical domain |
|-----------|-------|----------------|
| SMC | progressive input→output | processes |
| **Trace** | bend output back to input | feedback, fixpoints |
| **Comonoid** | fork (copy), discard | dataflow, classical copying |
| Frobenius | merge + fork (bidirectional) | quantum, relations |

**Frobenius DPO:** every pushout complement yields valid rewrite `[BGK+ 22a]`.

**SMC DPO:** exactly one **boundary complement**; matchings must be **mono** `[BGK+ 22b]`.

**Traced comonoid:** some complements valid, some not — e.g. rewrite using **merge** (▶) valid in Frobenius, **invalid** without commutative monoid.

### Partial monogamy (traced SMC)

**Definition (partial monogamy, §3):** cospan `m → H ← n` where interface maps are mono and each node has in-degree ≤ 1 (out-degree unrestricted for trace loops).

**Litmus test:** `Tr(id)` = closed loop — must have unique hypergraph image up to iso.

**Corollary 3.32:**

```
TΣ  ≅  PMCsp_D(Hyp_Σ)   (isomorphism of PROPs, modulo iso)
```

Equality of traced terms ↔ isomorphism of partial monogamous cospans.

### Partial left-monogamy (traced + comonoid)

**Definition 4.2:** weaken in-degree constraint — nodes may have in-degree 0 or 1, **out-degree arbitrary** (forks allowed).

**Litmus test:** trace through a **forking wire** (copy then trace).

**Theorem 4.14:**

```
T_Σ + CComon  ≅  PLMCsp_D(Hyp_Σ)
```

Embeddings: `⌊−⌋T`, `⌊−⌋C` (comonoid → Frobenius), `⟨⟨−⟩⟩Σ`, `[−]Σ` — summarised in Figure 11.

### DPO rewriting recap

**Rule:** span `L ← i+j → R`.

**Rewrite:** match `L → G`; compute pushout complement `C` ("`G` with `L` cut out"); pushout along `i+j` with `R` → `H`.

**Fold interfaces** for DPO: `⌜−⌝` bends `m f n` to `0 → F ← m+n` (§5, Def 5.4).

Standard **no-dangling** + **no-identification** conditions (Defs 5.8, 5.10) for complement existence.

### Traced boundary complements (§5.1)

**Definition 5.16:** pushout complement `i+j → C → G` is a **traced boundary complement** if:

- `c₁`, `c₂` mono
- `j+m → C ← n+i` is a **partial monogamous** cospan

**Unlike SMC:** matching **need not be mono** — allows matches **inside trace loops**.

**Definition 5.17 (Traced DPO):** rewrite `G ⇝_R H` when diagram commutes and complement is traced boundary.

**Theorem 5.24:** term rewriting `⇒_R` on `TΣ` ↔ traced DPO on PMC hypergraphs (sound + complete).

**Non-uniqueness:** traced boundary complements need not be unique (unlike adhesive boundary complements) — multiple valid rewrites possible.

### Traced left-boundary complements (§5.2)

**Definition 5.25:** for **partial left-monogamous** host cospans, pushout complement must yield **PLMC** cospan `j+m → C ← n+i`.

**Theorem 5.29:** sound + complete rewriting for `TΣ + CComon`.

Plain traced boundary complements are **too restrictive** when comonoid forks present.

### Category landscape (Figure 11)

```
S_Σ  →  T_Σ  →  T_Σ + CComon  →  S_Σ + Frob
         ↓            ↓                ↓
      PMCsp      PLMCsp           Csp_D (full)
```

Each step adds structure; hypergraph class tightens or shifts (monogamous → partial monogamous → partial left-monogamous → all cospans).

## Results

- **Full completeness** theorems for traced and traced-comonoid **syntax ↔ hypergraphs**
- **Operational semantics** for sequential circuits (GKS24) via DPO — rewrite rules on gate+delay+feedback diagrams
- Extended journal version of FSCD 2023 [GK23]: full proofs, refined narrative

## Assumptions & limitations

- **PDF text lossy** — loop/fork figures garbled; read `paper.pdf` for Examples 3.31, 4.3, 5.7
- Builds on **Frobenius + SMC** hypergraph papers `[BGK+ 22a/b]` — read `bonchi-string-diagrams-i/ii/` first
- **No egg / e-graph algorithm** — categorical combinatorics only
- Comonoid is **commutative** (`CComon` theory); no Frobenius merge
- The e-hyp engine's REBUILD is congruence closure over cells (`docs/SEMANTICS.md` §10.1), not partial-monogamous hypergraph matching

## Open questions / things to verify

- Port **PMC / PLMC** matching constraints into a Python hypergraph matcher — predicate on node in/out degrees after match
- Relationship to **`e-graphs-bindings/`** trace remark (cycles need trace) — combine PLMC host graphs with hierarchical e-boxes?
- **Cartesian traced categories** (dataflow) as target theory for circuit `theories/` module
- Decidability of confluence — DPOI confluence decidable in adhesive setting `[BGK+ 17]`; trace case?

## References to follow up

- **FSCD 2023 short version** — [GK23]
- **Hypergraph trilogy** — Bonchi et al. 2012.01847, 2104.14686, 2204.00957
- **Digital circuits** — Ghica, Kaye, Sobociński [GKS24]
- **Traced categories** — Joyal–Street–Verity; Hasegawa
- **E-hypergraphs + trace** — Tiurin et al. 2406.15882 (future cycles)
- **E-graphs with bindings** — 2505.00807 (CCC, not trace-first)

## File map

- `paper.pdf` — LMCS full article (Figures 9–13)
- `paper.txt` — theorem statements searchable (lossy diagrams)
- `source-url.txt` — EPisciences PDF URL
- `SOURCE.md`

## Predecessor-prototype alignment cheat sheet

Mapping notes written against the predecessor prototype; names below are historical.

```
Paper                    predecessor prototype
────────────────────────────────────────────
T_Σ + CComon             future dataflow theory
Copy / discard           cartesian nodes in IR
Trace / feedback         not in EGraph v1
PMC / PLMC cospans       DPO e-hypergraph host class
Traced boundary compl.   convex/boundary matcher variant
DPO ⇔ term rewrite       saturate() aspirational on graphs
Frobenius invalid rewrite verify_proof() / theory filter
Sequential circuits      test case for traced rules
```

Use with **`bonchi-string-diagrams-ii/`** (SMC, convex) and this paper (trace+copy) to pick the correct **hypergraph subclass** before implementing DPO matching.
