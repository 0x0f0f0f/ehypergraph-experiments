---
type: paper
key: ishii-2026-optimizing-optimizations
title: "Optimizing Optimizations, Declaratively: Optimizing the Higher-Order Functions in Mathematical Optimization with egglog"
authors: [Ishii]
year: 2026
venue: "EGRAPHS 2026"
arxiv: "2605.17884"
url: "https://arxiv.org/abs/2605.17884"
slug: optimizing-optimizations-egglog
summary: >
  Two industrial egglog applications inside JijModeling 2 (a Rust mathematical-optimization
  modeller with a simply-typed-lambda IR). (1) "Ensugaring": reconstruct Python-comprehension
  notation from desugared map/flat_map/filter stream terms for LaTeX output, then run an
  egglog optimization pass with a custom cost model that extracts the comprehension with the
  fewest temporary variable rebindings. (2) Declarative constraint detection: replace an
  egg-based multi-stage Rust pipeline with datalog-style egglog rules, encoding parametrized
  constraints via Henkin-like named constants and propagating side conditions as egglog facts.
consult_for: >
  egglog rule authoring for higher-order / stream operators (map/flat_map/filter), custom
  cost models for extraction, and the lesson that premise (rule-condition) SIZE dominates
  egglog runtime — directly relevant to our egglog source-emitter functor and matcher premises.
---

# Optimizing Optimizations, Declaratively

**Cite as:** Ishii (2026), *Optimizing Optimizations, Declaratively* (EGRAPHS 2026) · **arXiv:** [2605.17884](https://arxiv.org/abs/2605.17884) · **Source:** see `SOURCE.md`

## TL;DR

An industrial experience report: JijModeling 2 (a Python-EDSL / Rust mathematical-optimization
modeller whose IR is a simply-typed λ-calculus) uses **egglog** for two tasks. First, to render
readable LaTeX it *ensugars* — turns desugared `map`/`flat_map`/`filter` stream compositions back
into comprehension syntax — and then runs an equality-saturation pass with a **custom cost model**
that extracts the equivalent comprehension with the fewest temporary variable rebindings. Second,
it does **declarative constraint detection** (e.g. SOS1) purely in egglog's datalog-style rules,
encoding parametrized constraint families with **Henkin-like named constants** and propagating
side conditions as facts. Key practical lesson: the *size of a rule's premise* can dominate egglog
runtime even when the actual saturation workload is tiny — ensugaring a giant domain-set condition
took a detection case from minutes/nontermination down to ~3 seconds.

## When to consult this paper

- **egglog source-emitter functor** (`ehyp/functors/carrier_egglog/`): a worked, real-world example of
  what generated egglog should look like — `datatype`/`relation`/`rule`/`rewrite`/`with-ruleset`,
  multi-ruleset staged saturation, `subsume`, custom cost tables. Good template + failure-mode list.
- **Higher-order / stream operators in rules:** how to author rules over `map`/`flat_map`/`filter`
  and λ-binders when the engine has no native binder support — they use a **Locally Named
  Representation** (name + de-Bruijn-like offset + random nonce) instead of α/β-equivalence.
- **Matcher premise cost (`ehyp/functors/carrier_matcher/`):** hard evidence that **premise size, not
  match count, can be the bottleneck** — motivates keeping `TheoryShape` rule premises small
  and decomposed. Their fix (break one huge `member` premise into many small ones) is the same shape
  as CQ decomposition / Free-Join variable ordering.
- **Extraction with a custom cost model:** a concrete cost function driving egglog extraction to
  minimize a structural metric (temporary bindings / variable offsets), relevant to our
  `ehyp/functors/carrier_diagram.py` extraction and any cost-guided readout.

## Key contributions

- **Ensugaring** — a rewrite (Fig. 4) from stream compositions back to (extended, `let`-augmented)
  comprehension syntax, so higher-order LaTeX output reads like conventional Σ-notation.
- An **egglog optimization pass** (custom cost model + staged rulesets) that removes the temporary
  `let`-bindings ensugaring introduces, extracting the minimal-rebinding comprehension.
- A **declarative reimplementation** of the previous egg-based multi-stage constraint detector
  ([Ishii et al. 2025, EGRAPHS '25]) entirely inside egglog rules — no external Rust orchestration.
- A **Henkin-constant-like encoding** of parametrized constraint families, propagating side
  conditions (index bounds, `mod` conditions) as egglog facts on named bound variables.
- The **premise-size lesson**: applying ensugaring to shrink a giant domain-set premise turned a
  >1-hour / nonterminating detection into ~3 s.

## Method

### Encoding (§2)

JijModeling 2's IR is simply-typed λ-calculus (Fig. 2: free/bound vars, subscript, `λp.e`, primops
`add`/`div`/`map`/`flat_map`/`filter`/…, tuples, lists, application). Bound variables use the
**Locally Named Representation** [McKinna–Pollack 1993]: a bound var is a triple
`(MkVar name offset nonce)` — `name` a textual hint, `offset` a de-Bruijn-*level*-like index,
`nonce` a random unique id. egglog has no slotted-e-graph binder support, so there is **no α/β
equivalence**; limited α-equivalence is recovered via conditional rules abstracted over terms.

```
(datatype Var (MkVar String i64 i64))
(datatype Expr (FVar String) (BVar Var) (Lam Pat Expr) ...)
(datatype Exprs (Nil) (Cons Expr Exprs))
```

### Ensugaring for LaTeX (§3)

Python comprehensions are desugared to stream ops; emitting those directly gives cryptic LaTeX.
The desugared form of `sum(x_i t_{i,j} for i in N if i%2==0 for j in M)` renders as (A):

```latex
\sum \mathsf{map} \Big(\lambda (i, j).\; x_i t_{i, j},
      \mathsf{flat\_map}\big(\lambda i.\; \mathsf{map}\left(\lambda j.\; (i, j), M\right),
        \mathsf{filter}\left(\lambda i.\; i \bmod 2 = 0, N\right)\big)
    \Big)
```

The desired conventional notation (B):

```latex
\sum_{\substack{i = 0\\i \bmod 2 = 0}}^{N - 1}\sum_{j=0}^{M-1} x_i t_{i,j}
```

Ensugaring (Fig. 4) is two judgment families. `⟦e⟧ = [e | κ⃗]` turns an expression into a
comprehension; `{| p ∈ e |} = κ⃗` turns a membership relation into RHS clauses. `^{\a⃗}e` substitutes
fresh free vars `a⃗` for the outermost bound vars of `e`. The map/flat_map/filter rules assign
pattern-bound values to fresh vars and recurse, introducing **`let`-clauses** (an extension not
allowed in the original desugaring). Naively this leaves a temporary at every stage, e.g. ensugaring
(A) yields the over-bound:

```latex
\sum _{\substack{{i}_{2}=0\\{i}_{2}\bmod 2=0\\{i}_{1}={i}_{2}}}^{N-1}
  {\sum _{\substack{{j}_{1}=0\\\left\langle i,j\right\rangle =\left\langle {i}_{1},{j}_{1}\right\rangle }}^{M-1}
    {{x}_{i}  {t}_{i,j}}}
```

**Optimization pass** (Listing 3): reduce bound vars / `let`-clauses via egglog
extraction with a custom cost model — fewer `let`-bindings preferred, and larger-offset variables
cost more (so outermost/earlier-offset vars are kept). Datatypes: `Condition` = `If | Let | Mem`;
`Conditions` a linked list; `Comprehension (MkComprehension Expr Conditions)`. Relations:
`concludes`, `member`, `assume`, `assumeMany`. The listing has four rulesets: `ensugar-basic`
(split `assumeMany` lists and tuple `member`/`Let` facts into per-component facts, and equate
tuples/vars already known equal), `comprehension` (fill `cost_table_MkVar` with each variable's
offset as its cost), `equate-and-dedupe` (rewrite a `BVar` to the one it is `Let`-bound to; drop
`Let x x`), and `inline-trailing` (a rule that unions a trailing concluded `BVar` with its bound
expression, `subsume`s the variable, and deletes the now-empty binding).

Four-step schedule: (1) saturate `ensugar-basic` + `comprehension` to register all facts;
(2) `equate-and-dedupe` to a fixed point (equate vars, drop identical bindings); (3) saturate
`inline-trailing` to inline trailing vars; (4) extract the min-cost term as the LaTeX. Larger
offsets → higher cost, and last-bound vars get smaller offsets, so last-bound vars outlive earlier
ones (earlier vars are the intermediate-closure temporaries most likely rebound). Runtime: instant
on small problems, **~5 s** on practical ones (50 vars, 30 constraints).

### Declarative constraint detection (§4)

Goal: detect solver-exploitable structures like **SOS1** (a set of nonnegative vars, at most one
positive). The egg-based predecessor needed a two-stage pipeline (detect SOS1 over binary vars in
egg, extract results to Rust, re-run egg for general nonnegative vars). egglog's datalog rules
express the whole multi-step logic inline (Listing 4): one rule derives `sos1` for binary
variables whose conditional sum is at most 1; a second propagates `sos1` from binary indicators
`b[i]` to continuous `v[i]` with `v[i] ≤ M[i]·b[i]` and `0 ≤ v[i] ≤ M[i]` (big-M linking).

**Henkin-like constants.** For each bound variable in the problem a unique named constant
(`i_42`, `i_63`, `i_98` — name + nonce) is generated, and its side conditions (`i < N`,
`i mod 2 = 0`, …) are registered as unconditional egglog facts. Parametrized constraints (e.g. the
family `∀i<N. x_i ≤ M_i δ_i`) become a **conditional egglog rule** `i<N ⟹ x_i ≤ M_i δ_i`. This is
like a Henkin witness for `∃i.φ(i)`, except the added fact is the unconditional `φ(i_42)` rather
than `∃i.φ(i) ⟹ φ(i_42)`. Sound here because all bound vars are bounded and constants are only
schematic representatives, reinterpreted under the real domain before any solver API is called
(empty domain ⇒ no concrete instances despite the DB facts).

### Premise-size lesson (§4.1)

A Deep Space Network Scheduling constraint had a huge domain-set side condition (a deep
`flat_map`/`map`/`filter` chain over 7 indices). Encoded as a single premise
`(member (Tuple n1 .. t2) [HUGE HUGE TERM])`, detection took >1 hour / didn't terminate — yet
egglog's rule-application stats reported ~100 ms, meaning egglog was **stuck building/processing the
rule before saturation even started**. Applying the `{| p ∈ e |}` ensugaring to break the giant
`member` premise into many small clauses → completes in **~3 s**. (Adding the rebinding optimization
on top sometimes made it slightly worse, so they run ensugaring alone there.)

## Results

- LaTeX ensugaring pass: instant on small problems, **~5 s** at 50 vars / 30 constraints.
- Constraint detection: simple SOS1 cases run "almost instantly."
- Premise decomposition: a pathological detection case went from **>1 hour / nontermination to ~3 s**.
- No systematic benchmark table; this is an experience/application report.

## Assumptions & limitations

- **No α/β-equivalence** in the egglog encoding — deliberate (goal isn't λ evaluation); only limited
  α-equivalence via term-abstracted conditional rules.
- Henkin-constant soundness is argued informally; **no rigorous proof** (listed as future work).
- The rebinding optimization pass can *increase* runtime on some inputs (large ensugared premises).
- Numbers are anecdotal (single machine, few problem sizes); no cross-engine comparison.

## Open questions / things to verify

- Formalize soundness of the Henkin/Skolem-like witness encoding.
- Whether interval/affine arithmetic could sharpen order-related side-condition propagation.
- For our project: does the "premise size dominates" phenomenon show up in egglog emitted by
  `ehyp/functors/carrier_egglog/`, and does our matcher's CQ decomposition already avoid it?

## References to follow up

- Zhang et al. (2023), "Better Together: Unifying Datalog and Equality Saturation" (egglog) — PLDI, doi:10.1145/3591239.
- Willsey et al. (2021), "egg: Fast and Extensible Equality Saturation" — POPL, doi:10.1145/3434304.
- Ishii, Shimizu, Teramura (2025), "Optimizing Optimizations: ... Constraints with E-Graphs in JijModeling" — EGRAPHS '25, [arXiv:2506.06495]. The egg-based predecessor this paper supersedes.
- Schneider et al. (2025), "Slotted E-Graphs: First-Class Support for (Bound) Variables in E-Graphs" — PLDI, doi:10.1145/3729326. The binder support egglog lacks.
- Charguéraud (2012), "The Locally Nameless Representation" — JAR 49.3.
- McKinna & Pollack (1993), "Pure Type Systems Formalized" — TLCA '93 (Locally Named Representation).

## File map

- `alphaxiv.md` — readable full text (NOTES.md base)
- `src/egraphs26-optimizing-optimizations-declaratively.tex` — exact equations + egglog listings
- `src/grammar.ott.tex`, `src/value.ott.tex` — Ott grammar (syntax Fig. 2, ensugaring rules Fig. 4)
- `SOURCE.md` — provenance
- `arxiv-id.txt` — for re-fetching
