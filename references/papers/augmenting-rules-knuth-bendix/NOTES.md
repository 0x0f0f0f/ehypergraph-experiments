---
type: paper
key: schifferer-2026-augmenting-knuth-bendix
title: "Augmenting Rewrite Rule Sets via Knuth-Bendix Completion"
authors: [Schifferer, Ullrich, Hack]
year: 2026
venue: "EGRAPHS 2026"
url: "https://compilers.cs.uni-saarland.de/papers/ullrich_egraphs2026-paper12.pdf"
slug: augmenting-rules-knuth-bendix
summary: >
  Uses Knuth-Bendix Completion (via the twee prover) to automatically derive new rewrite rules from
  critical pairs and augment a handwritten rule set for equality saturation. Augmenting (not replacing)
  the base rules yields faster convergence and better term reduction; the completed rules also make a
  cheap greedy rewriter viable.
consult_for: >
  Automatic rule-set augmentation via critical-pair completion; when critical-pair "shortcut" rules
  help vs. hurt e-graph size; confluence/termination trade-offs of directed rule sets; why keeping
  complexity-increasing (expanding) rules matters for EqSat exploration.
---

# Augmenting Rewrite Rule Sets via Knuth-Bendix Completion

**Cite as:** Schifferer, Ullrich & Hack (2026), *Augmenting Rewrite Rule Sets via Knuth-Bendix
Completion*, EGRAPHS 2026 · **Source:** see `SOURCE.md` (PDF-only, lossy math)

> **Lossy-math caveat.** This paper is PDF-only; `paper.txt` is a PDF text extraction. Displayed
> equations, superscripts/subscripts, and the Fig. 1 proof chain are degraded. Equations below are
> copied best-effort and flagged "(extracted from PDF — verify against paper.pdf)" where garbled.

## TL;DR

Equality-saturation rule sets are handcrafted, error-prone, and often miss useful transformations.
This short paper evaluates **Knuth-Bendix Completion (KBC)** — a classical automated-deduction
procedure — as a way to *automatically generate* extra rewrite rules from an initial handwritten set.
Running KBC (via the **twee** prover) on arithmetic axioms yields critical-pair rules that, when used
to **augment** (not replace) the original rules, make EqSat converge faster and reach better normal
forms. The completed rules also enable a cheap **greedy rewriter** that is orders of magnitude faster
than EqSat at some cost in simplification quality.

## When to consult this paper

Relevant to the e-hyp engine's confluence / critical-pair concerns (the library also holds Bonchi's
*String Diagram Rewrite Theory III* on confluence). Re-read when:

- Considering **automatic rule augmentation**: deriving new rules from critical pairs to strengthen an
  existing theory rather than hand-writing every axiom.
- Reasoning about **confluence & termination** of a directed rule set, and the trade-off that a
  *terminating, confluent* completed system is greedily applicable but loses the expanding rules EqSat
  needs to bridge equivalent states.
- Deciding **how many** derived rules to add — the paper finds a sweet spot (≈150 extra rules for EqSat)
  beyond which e-graph blowup slows things down.
- The taxonomy of derived rules (normal / shortcut / novel) — useful vocabulary for what critical-pair
  analysis produces.

## Key contributions

- A **pipeline** for synthesizing and post-processing rewrite rule sets with KBC for program
  optimization, with several variants (completion limits; replace-vs-augment; handling of unorientable
  rules by dropping vs. keeping both orientations; separate handling of partial functions).
- An **empirical evaluation** in standard EqSat showing KBC-augmented rule sets beat the handwritten
  baseline in both simplification effectiveness and runtime.
- Analysis of **greedy rewriting** as a resource-efficient EqSat alternative that benefits from the
  completed (confluent-ish) rules but achieves lower simplification than EqSat.

## Method

### KBC background (Section 2)

Given a **simplification order** `≻` on terms, KBC turns a set of equalities into a confluent and
terminating Term Rewriting System (TRS), so that `E`-equivalent terms `t =*_E t'` reduce to a unique
normal form. `≻` must satisfy (extracted from PDF — verify against paper.pdf):

1. **Compatibility:** `s ≻ t ⟹ f(…, s, …) ≻ f(…, t, …)` for all `f ∈ Σ`.
2. **Stability:** `s ≻ t ⟹ sσ ≻ tσ` for any substitution `σ`.
3. **Subterm ordering:** if `s` is a proper subterm of `t`, then `t ≻ s`.

A common instance is the **Knuth-Bendix Order (KBO)**: weigh terms by predefined symbol weights,
break ties by operator precedence and lexicographic comparison.

Two driving concepts:
- **Orientation:** an equality `s = t` becomes a directed rule `s → t` when `s ≻ t`.
- **Critical pairs:** if a term `u` diverges as `s ←_R u →_R t`, deduce `s = t` and add a rule
  bridging them — a shortcut that "tunnels through peaks" in a rewrite proof (Fig. 1 illustrates this
  with the `−−a + (−a + a) … a` chain, rules R1–R6).

KBC's elementary inference rules over equalities `E` and rules `R` (extracted from PDF — verify):

```
Orient:  (s ≻ t)          E ∪ {s = t}, R   ⊢   E, R ∪ {s → t}
Delete:                   E ∪ {s = s}, R   ⊢   E, R
Deduce:  (s ←_R u →_R t)  E, R             ⊢   E ∪ {s = t}, R
```

A run ends in **success** (confluent TRS), **failure** (an unorientable equation such as the
commutativity axiom `X + Y = Y + X`), or **non-termination**.

### Rule generation & post-processing (Section 3)

- **Tool:** the **twee** equational theorem prover [Smallbone 2021] performs KBC on an initial set of
  handwritten arithmetic axioms, deriving critical pairs that augment the original rule set.
- **Unorderable rules:** compared dropping them vs. keeping *both* orientations (L→R and R→L) as two
  rules.
- **Variants:** different **completion limits** (max number of generated rules) × **replace vs. augment**
  the original handwritten rules.
- **Partial / conditional functions** (e.g. division) processed separately for soundness. Naively,
  `0/x = 0` and `x/x = 1` let you prove `1 = 0` at `x = 0`; so preconditions restricting instantiation
  with 0 are added. They use the Claessen & Smallbone [2021] encoding of preconditions as if-then-else:
  e.g. the egg rule `rw!("cancel-div"; "(/ ?x ?x)" => "1" if is_not_zero("?x"))` is expressed as
  `ifeq(not_zero(x), true, x/x, 1) → 1`.

**Three categories of KBC-derived rules:**
- **Normal rules** — already in the original set, or specializations of present rules.
- **Shortcut rules** — collapse multiple rule applications into one step.
- **Novel rules** — rewrites EqSat cannot reach because they require *inventing a value*. Example:
  `y · (y⁻¹ · z) → 1 · z`, derived from `x · x⁻¹ → 1` and associativity `(x · y) · z → x · (y · z)`;
  reaching it needs inventing a value for `x` in `1 = x · x⁻¹`. (extracted from PDF — verify.)

### Rewriting environments

- **Standard EqSat engine** — e-graph explores all equivalent representations, applying every rule at
  each step. Shows the maximum simplification power of the generated rules.
- **Custom greedy rewriter** — applies simplifying rules sequentially/deterministically until no match
  remains; no multi-path exploration. Rules are applied in twee's generation order (heuristically,
  fewest-operator rules first). Hypothesis: a *partially* completed KBC system is confluent enough to be
  applied greedily.

## Results (Section 4)

Metric: **mean symbol reduction** (average decrease in operator count between input and optimized term),
over random arithmetic terms — small = 1000 terms / 3 binary ops, large = 500 / 10 ops, huge = 250 / 25
ops. Base arithmetic rules from egg's `math.rs` [Willsey et al. 2021a].

- **Replace = bad:** strictly replacing handwritten rules with KBC rules gets stuck in local optima,
  because KBC filters out the complexity-*increasing* rules EqSat needs to bridge states. Example:
  `(x³ − 1)/(x − 1)` must first *expand* to `(x³ − x² + x² − x + x − 1)/(x − 1)` before it can simplify
  to `x² + x + 1`; KBC keeps only reducing rules.
- **Augment = good:** extending handwritten rules with KBC rules is consistently better (Fig. 2a). On
  large terms with partial functions, **E-KBC150** reaches mean reduction **10.46** vs. baseline
  **E-base 9.73**; without partial functions, **14.13** vs. **13.61** (Table 1). Sweet spot ≈**150**
  extra rules; beyond it, larger sets slow EqSat convergence without better reduction (Fig. 2b).
- **Greedy:** KBC rule sets vastly outperform handwritten rules greedily (handwritten rules rely on
  EqSat's size-increasing exploration and fail sequentially). Greedy keeps improving with *much larger*
  rule sets, up to ~1000 rules (**G-KBC1000**), then plateaus.
- **Cross-framework (Table 1):** EqSat always wins on reduction, but greedy is orders of magnitude
  faster — e.g. large terms with div/pow: G-KBC1000 in **0.000081 s** vs. E-KBC150 at **0.05 s**
  (E-base 0.005 s). (Table 1 also lists small-term without-div/pow: G-KBC1000 10.88 @ 0.00009 s,
  E-KBC100 14.13 @ 1.0 s, E-base 13.61 @ 0.5 s — table labels are slightly garbled in extraction.)

## Assumptions & limitations

- Domain is **arithmetic / first-order term rewriting** only; no string diagrams, no higher structure.
- Adding too many critical-pair rules **inflates the e-graph** and hurts EqSat performance — augmentation
  must be bounded.
- KBC can **fail** (unorientable commutativity-style axioms) or **not terminate**; the "partially
  completed system is confluent enough for greedy" claim is a hypothesis, not proved here.
- Partial functions need manual/soundness care (if-then-else precondition encoding) to avoid unsound
  rules like proving `1 = 0`.
- Short workshop paper: single arithmetic benchmark family, synthetic random terms.

## Open questions / things to verify

- Verify all extracted equations against `paper.pdf` — especially the Fig. 1 R1–R6 proof chain, the
  KBO/inference-rule formatting, and Table 1 numbers (extraction mislabels some rows).
- Does the "shortcut / tunnel-through-peaks" critical-pair intuition transfer to **string-diagram**
  (the e-hyp engine's setting, cf. Bonchi SDRT-III)? KBC here is purely term-level.
- Where's the analogue of the ≈150-rule sweet spot for a graded-complex carrier — does adding derived
  rules blow up our one store the way it blows up an e-graph?

## References to follow up

- Smallbone (2021), *Twee: An Equational Theorem Prover*, CADE-28 — the KBC engine used.
- Claessen & Smallbone (2021), *Efficient encodings of first-order Horn formulas in equational logic*,
  CADE-24 — the if-then-else precondition encoding for partial functions.
- Nandi et al. (2021), *Rewrite rule inference using equality saturation* (Ruler), OOPSLA — the main
  rival: synthesizes minimal rule sets but only empirical equivalence, no formal confluence.
- Dick (1991), *An Introduction to Knuth-Bendix Completion*, Comput. J. — foundational KBC.
- Willsey et al. (2021b), *egg: Fast and extensible equality saturation*, POPL — the EqSat framework
  (already in this library).
- Zhang et al. (2022), *Relational e-matching*, POPL — cited for matching; also in this library.
- Fallin (2023), *ægraphs: Acyclic E-graphs* — acyclic e-graphs whose strict directionality aligns with
  KBC's directed rules.
- Hong (2024), *A Survey of Rewrite Rule Synthesis* — notes KBC underevaluated for program optimization.

## File map

- `paper.pdf` — original PDF (equation/diagram ground truth)
- `paper.txt` — PDF-extracted readable text (NOTES.md base; lossy math)
- `SOURCE.md` — provenance (PDF-only, lossy)
- `source-url.txt` — download URL
