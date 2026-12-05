---
type: paper
key: rosin-2026-ac-equality-saturation
title: "Associativity and Commutativity in Equality Saturation"
authors: [Rosin, Ullrich, Hack]
year: 2026
venue: "EGRAPHS 2026"
url: "https://compilers.cs.uni-saarland.de/papers/ullrich_egraphs2026-paper17.pdf"
slug: ac-in-equality-saturation
summary: >
  Extends relational e-matching to handle associative-commutative (AC) operators natively by
  storing terms as flattened multisets in per-operator indexed relations, so AC-equivalent terms
  share one e-node instead of being materialized by A/C rewrite rules. Proves standard e-graphs
  blow up to O(2^n) e-nodes and e-classes on an n-ary sum, and shows eqsat-modulo-AC uses
  asymptotically less memory (down to O(n) or O(1)) on several theories.
consult_for: >
  When designing or auditing our AC canonizer + multiset-keyed hashcons (REBUILD `canon_src`
  multiset signature) and the matcher's AC handling: this is the reference for native
  AC via multiset term storage, AC-aware relational e-matching, and AC-eqsat memory scaling.
---

# Associativity and Commutativity in Equality Saturation

**Cite as:** Rosin, Ullrich & Hack (2026), *Associativity and Commutativity in Equality Saturation* (EGRAPHS 2026) · **Source:** see `SOURCE.md` (PDF-only, lossy math)

> **Math-fidelity caveat:** every equation below is transcribed from a lossy PDF text extraction
> (`paper.txt`). Verify anything important against `paper.pdf`.

## TL;DR

Associative + commutative (AC) rewrite rules cause combinatorial e-graph blowup in standard
equality saturation. This short paper (a) proves tight bounds — an AC-saturated e-graph on
`x1 + … + xn` has `2^n − 1` e-classes and `3^n − 2^(n+1) + n + 1` e-nodes — and (b) extends
Zhang et al.'s relational e-matching so AC operators are handled *natively*: terms under an AC
operator are flattened into a **multiset** stored in a variadic-arity indexed relation, so
AC-equivalent terms share one e-node and subterms are represented implicitly. Rebuilding uses
Kapur's (2021) modular AC congruence-closure algorithm. Preliminary results show asymptotically
smaller e-graphs (e.g. `O(1)` vs `∞` for `x·0` with `x·0=0`; `O(n)` vs `O(2^n)` for `x1+…+xn`).

## When to consult this paper

Directly relevant to the e-hyp engine's AC machinery:

- **`core` REBUILD + hashcons.** Our REBUILD sorts the `canon_src` **multiset** before forming
  the hashcons memo key so AC operators canonicalize (`ehyp/core/_rebuild.py`,
  `_signature_grade1`). This paper is the
  literature backing for that exact design: store AC arguments as a multiset e-node so
  AC-equivalent terms collapse to one row *without* running A/C rewrite rules. Read it when
  refining the multiset signature or the AC canonizer.
- **`functors/carrier_matcher/` (the interpreted e-matcher, `_ematch.py`).** The paper's approach is a
  modification of relational e-matching (`zhang-2022-relational-e-matching`): give AC operators a
  **separate indexed relation** and a `TrieCursor` implemented via multiset ops (contains / unique
  keys / select-remove / unselect-reinsert), plus an auxiliary "which multiset" variable `t`
  ordered first. Consult when deciding how our matcher joins over AC shards.
- **Memory-scaling expectations.** Use Table 1 as the target: what our AC handling should achieve
  vs. an egg-style baseline, and where it still degrades to exponential.

## Key contributions

1. **Exact blowup bounds** for AC saturation on an n-ary sum (Thms 1.2, 1.3).
2. **Native AC relational e-matching** — AC operators become variadic relations of `(e-class id,
   multiset-of-args)` tuples; A and C are structural properties of the relation, not rewrite rules.
3. **Multiset-based `TrieCursor`** implementing the generic-join index interface, with an auxiliary
   multiset-selector variable `t` compiled first in the variable ordering.
4. **AC rebuilding** via Kapur (2021) modular AC congruence closure (per-relation completion).
5. **Preliminary evaluation** vs. egg showing asymptotic memory reduction (Fig. 1, Table 1).
6. An explicit **incompleteness** note: pattern variables can only bind to a single e-class id, not to
   a *subset* of a flattened multiset.

## Method

### Explicit vs. implicit representation

An e-node is **explicitly** represented if stored as a tuple in some relation; it is **implicitly**
represented if it is a subterm of an explicitly represented e-node. AC flattening lets the engine
store only a fraction of e-nodes — implicit subterms cost no memory. Only explicit e-nodes are
counted in the results.

### AC relations as multisets

> "An AC relation is a list of tuples … each tuple stores an e-class id and a multiset of arguments
> of a term, e.g. `+({x1, x2, x3}) ∈ c`. When inserting a term …, AC operators are flattened into a
> multiset. Two terms that are AC-equivalent now share the same multiset e-node."

### Bounds (standard e-graph, root `t_r = x1 + … + xn`)

- **Theorem 1.2 (e-classes):** `2^n − 1`. Each e-class is a non-empty subset of the variables
  (order- and bracket-independent), so `|P(Σ_n) \ {∅}| = 2^n − 1`.
- **Theorem 1.3 (e-nodes):** `3^n − 2^(n+1) + n + 1`. Counting each non-leaf e-node `t_k = c1 + c2`
  summing `k ≥ 2` variables, the variables split across `c1, c2` in `2^k − 2` ways:

  ```
  Σ_{k=2}^{n} C(n,k)(2^k − 2)  =  3^n − 2^(n+1) + 1        (+ n leaf e-nodes → 3^n − 2^(n+1) + n + 1)
  ```
  (equation extracted from PDF — verify against paper.pdf; the binomial-sum step in the text is
  garbled by extraction.)

### Relational e-matching recap (Zhang et al. 2022)

E-graph = database, one relation per operator, patterns → conjunctive queries, solved by generic
join. First argument of each relation tuple is the e-class id; the rest define the e-node.

**Example 2.1.** Pattern `x + (−x)` lowers to the conjunctive query
`Q(r, x) = R_add(r, x, y) ∧ R_neg(y, x)`, where `r` is the pattern root's e-class id and `y` is the
e-class id of `(−x)` introduced during lowering. Generic join (variable order `x < y < r`):

```
X ← π2 R_add ∩ π2 R_neg                     // candidate x by intersecting the relations
for x ∈ X:
  Y ← π3 σ2=x R_add ∩ π1 σ2=x R_neg          // y's given x
  for y ∈ Y:
    R ← π1 σ3=y σ2=x R_add                    // r given x, y
    for r ∈ R: yield (r, x)
```

Efficiency comes from trie indices built before matching. The index interface (Rust trait):

```rust
pub trait TrieCursor {
    fn select(&mut self, key: Id);      // advance cursor down the `key` edge
    fn unselect(&mut self);
    fn contains(&self, key: Id);        // does current level have `key`?
    fn keys(&self) -> Iterator<Id>;     // all keys at current level
}
```
If all four run in worst-case log time, the join is worst-case optimal. **The novelty is a separate
index structure for AC operators.**

### AC multiset TrieCursor

Implement the cursor with multiset operations (incomplete but efficient):
- `contains(key)` = multiset contains key;
- `keys()` = iterate the **unique** elements of the multiset;
- `select(key)` = remove one copy of `key`; `unselect()` = reinsert it.

To index one multiset at a time, add an auxiliary variable `t` per AC operator that **selects a
multiset** and is forced **first** in the variable ordering.

**Example 2.2.** `x + (−x)` now compiles to `Q(r, x) = R_add(r, x, y, t) ∧ R_neg(y, x)`, `t`
ranging over all multisets in `R_add`, first in the order. Generic join (order `t < x < y < r`):

```
T ← π4 R_add                                 // t selects a multiset
for t ∈ T:
  X ← π2 σ4=t R_add ∩ π2 R_neg               // fixed multiset to search
  for x ∈ X:
    Y ← π3 σ2=x σ4=t R_add ∩ π1 σ2=x R_neg
    for y ∈ Y:
      R ← π1 σ3=y σ2=x σ4=t R_add
      for r ∈ R: yield (r, x)
```
(Algorithm 2 in the paper; the loop-variable labels in the extraction are slightly scrambled —
verify against paper.pdf.)

**Incompleteness:** a pattern variable binds only to a single e-class id, never to a *subset* of a
flattened multiset. Counterexample: matching `x + (−x)` on `a + b + −(a+b)` — after flattening the
outer sum, `x` cannot bind to `a+b`. The authors flag the completeness loss as future work.

### Rebuilding modulo AC

View each e-node as a ground rewrite rule `f(a,b,c) → u` (e-class ids are fresh constants); two
terms are equal iff they rewrite to the same canonical constant. Rebuilding restores convergence of
this ground system, extended to rewriting **modulo AC**. They use **Kapur (2021)**'s *modular* AC
congruence-closure algorithm — modular because each relation rebuilds separately; a new equivalence
found in one relation updates the union-find and triggers the others. Per AC relation:

1. Mark all e-nodes dirty.
2. Take a dirty `f(M) → c`, canonicalize it with the union-find.
3. Simplify `f(M) → c` using clean e-nodes.
4. Collect critical pairs between `f(M) → c` and clean e-nodes; non-trivial ones add new dirty
   e-nodes.
5. Mark `f(M) → c` clean and reduce clean e-nodes with it.
6. Repeat until no dirty e-nodes remain.

Yields a **reduced convergent** rewrite system — only minimal e-nodes, all terms still represented.

## Results

Baseline = egg (Willsey et al. 2021). Insert a term into an empty e-graph, saturate, measure size.
Theory = an abelian group extended with a homomorphism `h(a·b) = h(a)·h(b)`. For eqsat-mod-AC only
**explicitly** represented e-nodes are counted (implicit ones cost no memory).

**Figure 1** (small instances, eqsat-mod-ac vs egg e-nodes/e-classes):

| term | eqsat-mod-ac (nodes/classes) | egg (nodes/classes) |
|------|------|------|
| `h(abcd)` | 30 / 14 | 91? / 30 (~10× fewer, per the ">10×" annotation) |
| `h(abc)`  | 14 / 6  | 24 / 13 |
| `a b a⁻¹ b⁻¹` | 5 / 2 | 18 / 16 |
| `abcd`    | 5 / 2  | 34 / 14 |
| `a·…·a`   | 2 / 2  | 47 / 11 |

(Figure numbers are extracted from a bar chart in the PDF and are unreliable — the pairing of the
counts to bars is ambiguous in the text layer. Treat only the direction of the effect — mod-AC is
much smaller — as trustworthy; verify exact numbers against paper.pdf.)

**Table 1** (asymptotic size bounds):

| Term | egg e-nodes | egg e-classes | mod-ac e-nodes | mod-ac e-classes | Theory |
|------|------|------|------|------|------|
| `x1 + x1 + … + x1` | O(n²) | O(n) | O(1) | O(1) | AC |
| `x1 + x2 + … + xn` | O(2^n) | O(2^n) | O(n) | O(n) | AC |
| `h(x1 + … + xn)` | O(2^n) | O(2^n) | O(2^n) | O(2^n) | AC + homomorphism |
| `x · 0` (with `x·0=0`) | ∞ | ∞ | O(1) | O(1) | AC, `x·0=0` |

Savings are **theory-dependent**; the homomorphism case still blows up exponentially even mod-AC.

## Assumptions & limitations

- **Incomplete e-matching:** pattern vars bind to single e-class ids, not subsets of a flattened
  multiset (see counterexample). Significance of the completeness loss is left open.
- **Theory-dependent gains:** worst case (`h(x1+…+xn)`) is still O(2^n) even with mod-AC.
- **Preliminary evaluation:** small instances only, one theory (abelian group + homomorphism),
  single baseline (egg). No wall-clock times reported here, only sizes.
- Figure-1 exact counts are not reliably recoverable from the PDF text layer.

## Open questions / things to verify

- How badly does the single-id (no-subset) binding incompleteness bite in practice? Which real
  rules need subset binding?
- Where exactly is the "border at which the approach breaks down," and what remedies restore
  scalability for homomorphism-like theories?
- For the e-hyp engine: does our `canon_src` multiset signature + matcher reproduce the same
  asymptotic wins? Does our matcher need the auxiliary `t` (multiset-selector, ordered first)
  variable, and where does it sit relative to our convexity filter?
- Verify the e-node bound `3^n − 2^(n+1) + n + 1` and the Fig. 1 counts against `paper.pdf`.

## References to follow up

- Zhang, Wang, Willsey, Tatlock (2022), *Relational E-Matching*, POPL — the base algorithm this
  extends. doi:10.1145/3498696. [zhang-2022-relational-e-matching]
- Kapur (2021), *A Modular Associative Commutative (AC) Congruence Closure Algorithm*, FSCD 2021 —
  the rebuilding engine. doi:10.4230/LIPIcs.FSCD.2021.15.
- Willsey, Nandi, Wang, Flatt, Tatlock, Panchekha (2021), *egg: Fast and extensible equality
  saturation*, POPL — the baseline. doi:10.1145/3434304. [willsey-2021-egg]
- de Moura & Bjørner (2007), *Efficient E-Matching for SMT Solvers*, CADE-21.
- Nandi et al. (2021), *Rewrite rule inference using equality saturation*, OOPSLA. doi:10.1145/3485496.
- Coward, Drane, Constantinides (2024), *ROVER: RTL Optimization via Verified E-Graph Rewriting*, TCAD.

## File map

- `paper.pdf` — source PDF (authoritative for all math/figures)
- `paper.txt` — PDF text extraction (NOTES.md base; lossy math)
- `source-url.txt` — download URL
- `SOURCE.md` — provenance / fidelity
