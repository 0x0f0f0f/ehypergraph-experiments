---
type: paper
key: meyers-2022-left-kan-chase
title: "Fast Left Kan Extensions Using The Chase"
authors: [Meyers, Spivak, Wisnesky]
year: 2022
venue: "arXiv:2205.02425 [cs.DB] (journal version not verified — see SOURCE.md)"
arxiv: "2205.02425"
url: "https://arxiv.org/abs/2205.02425"
slug: fast-left-kan-chase
summary: >
  Reduces computing a left Kan extension Σ_F(I) of a Set-valued functor to
  computing the FREE MODEL of a cartesian (finite-limit / exists-unique) theory
  — the cograph theory cog(F) — on an input instance, and shows the standard /
  parallel CHASE computes that free model. Proves the parallel chase computes
  weakly free models of regular theories and free models of cartesian theories,
  gives a fairness condition for completeness and a 4-condition termination
  theorem, and describes a bulk/columnar parallel-chase left-Kan algorithm (in
  CQL) ~10x faster than prior left-Kan algorithms.
consult_for: >
  The formal bridge for e-hyp engine's categorical semantics: saturate = least
  fixpoint of an immediate-consequence operator = chase = free model of a
  cartesian theory = left Kan extension. Cartesian (∃!) vs regular (∃) theories,
  the chase-step-as-pushout, fresh-hole/Skolem rules as tgds, and the precise
  fairness + termination conditions that govern whether fresh-hole saturation
  halts.
---

# Fast Left Kan Extensions Using The Chase

**Cite as:** Meyers, Spivak & Wisnesky (2022), *Fast Left Kan Extensions Using The Chase* · **arXiv:** [2205.02425](https://arxiv.org/abs/2205.02425) · **Source:** see `SOURCE.md`

## TL;DR

A left Kan extension `Σ_F(I) : D → Set` of `I : C → Set` along `F : C → D` is
exactly the **free model of a cartesian theory** — the theory `cog(F)` of the
*cograph* of `F` — on the instance `I`. Free models of cartesian theories are
computed by the **chase** (existential-Horn / embedded-dependency saturation from
database theory). The paper proves the standard and parallel chase compute weakly
free models of *regular* theories and free models of *cartesian* (`∃!`) theories;
proves a **fairness** condition under which the chase is complete and a
4-condition **termination** theorem; and gives a bulk, deterministic,
parallel-chase left-Kan algorithm (in CQL) ≈10× faster than prior algorithms.

## When to consult this paper

A bridge paper for e-hyp engine's ground-up categorical semantics. Read
it when working on:

- **Saturation as a least fixpoint of an immediate-consequence operator.** A
  chase sequence `I_0 → I_1 → ⋯` is exactly an iterated immediate-consequence
  operator; its colimit (when fair) is the free model = least fixpoint. This is
  the natural model for "one step of equality saturation ⟦T⟧ is monotone and
  Scott-continuous, and `saturate` = its least fixpoint" (a claim not proved
  for the e-hyp engine). Each chase step is a **pushout**; the saturant would
  be the (filtered) colimit of the chase sequence.
- **Fresh-variable / fresh-hole rules (open interface wires).** A rewrite rule
  whose RHS introduces *fresh* variables is precisely a **tuple-generating
  dependency (tgd)** `∀x. φ(x) ⇒ ∃y. ψ(x,y)` — an *existential rule*. The fresh
  `g(v)` Skolem symbols the chase invents (§Conclusion) are exactly our
  "holes" / fresh interface wires. This paper is the rigorous account of what
  those rules mean and when they terminate.
- **Applying a theory functorially = left Kan extension.** The conjecture that
  "applying ⟦T⟧ as a functor freely completes an e-graph" is *literally* the
  paper's main result: applying the theory `cog(F)` to instance `I` and reading
  off the result is `Σ_F(I)`. `Mod(Ax)` for a cartesian `Ax` is a **reflective
  subcategory** of `σ-Inst`, and free-model construction is its left adjoint
  (`Lemma coollemma` + the reflectivity remark) — i.e. a left Kan extension /
  free completion.
- **Termination conditions for fresh-hole saturation.** The egd/tgd split,
  fairness, and `chasecompleteness` give concrete sufficient conditions for
  such saturation to halt (see "Method → Fairness & termination").

## Key contributions

- **Reduction:** computing left Kan extensions of `Set`-valued functors ⇒
  computing **free models of cartesian theories** on an input instance, via the
  cograph construction (`Lemma quadruple`).
- The standard and parallel chase compute finite **weakly free** models of
  *regular* theories and finite **free** models of *cartesian* theories
  (`chasecomputesweaklyinit`, `chasecomputesinit`).
- A **fairness** condition under which the (possibly infinite) parallel chase's
  colimit is the (weakly) free model (`coollemma`, `existence`), and a
  4-condition **termination/completeness** theorem (`chasecompleteness`).
- A bulk-oriented, deterministic-up-to-iso **parallel-chase left-Kan algorithm**
  (implemented in CQL), ≈10× faster than prior left-Kan algorithms on benchmarks.
- Clarifies the **free model vs. universal model** correspondence and the
  constant / labelled-null distinction between category theory and database
  theory.

## Method

### Signatures, instances, regular vs. cartesian theories (§2.2)

A *signature* `σ = (S, R)` has sorts `S` and sorted-arity relation symbols `R`.
An *instance* `I` gives a set `Is` per sort and a relation `Ir ⊆ Is_0×⋯×Is_n` per
relation symbol. (`Lemma instancesascopresheafs`: `σ-Inst` embeds as a full
subcategory of `Set^C` — instances are essentially copresheaves, just as the
carrier's SoA shards are relations over canonical ids.)

A *regular formula* is a finite conjunction of **equational atoms** `x = y` and
**relational atoms** `r(x_0,…,x_n)`.

An **embedded dependency (ED)** / regular sequent is:

```
∀ (x_0:s_0) ⋯ (x_n:s_n).  φ(x_0,…,x_n) ⇒ ∃ (x_{n+1}:s_{n+1}) ⋯ (x_m:s_m). ψ(x_0,…,x_m)
```

with `φ, ψ` regular formulas. If `ψ` is all equational atoms it is an
**equality-generating dependency (egd)**; if all relational, a
**tuple-generating dependency (tgd)**. *Every ED ≡ a conjunction of egds and
tgds* (`EDisegdsandtgds`).

A **regular theory** is a set of EDs. A **cartesian theory** (a.k.a. finite-limit
theory) is a set of constraints of the *exists-unique* form:

```
∀ (x_0:s_0) ⋯ (x_n:s_n).  φ(x_0,…,x_n) ⇒ ∃! (x_{n+1}:s_{n+1}) ⋯ (x_m:s_m). ψ(x_0,…,x_m)
```

`cartisreg`: every cartesian ED is logically equivalent to a regular ED (the tgd
above) **plus** a functionality egd

```
∀ x̄ (x_{n+1},x'_{n+1}) ⋯ (x_m,x'_m).
  φ(x̄) ∧ ψ(x_{n+1},…,x_m) ∧ ψ(x'_{n+1},…,x'_m) ⇒ x_{n+1}=x'_{n+1} ∧ ⋯ ∧ x_m=x'_m
```

> **For e-hyp engine:** a *normal rewrite rule* (RHS reuses only LHS vars) is an
> egd-flavoured equation; a *fresh-hole rule* (RHS introduces new wires) is a tgd;
> a rule that must produce a **unique** witness — the typical case for a function
> symbol / coarity-1 collapse — is a **cartesian `∃!`** ED = tgd + functionality
> egd. The `∃` (regular) vs `∃!` (cartesian) distinction is exactly weakly-free
> vs free, i.e. whether the freshly-introduced element is forced to be merged
> with any existing witness.

### The cartesian theory of a category presentation (§2.2, theoryofcat)

A presentation `(Q,E)` of a category becomes a cartesian theory axiomatizing
functors `C → Set`: sorts = objects, relation symbols = morphisms `f:c→d` (arity
`c,d`), with axioms making each `f` **total and functional**:

```
∀ (x:c). ∃! (y:d). f(x,y)
```

and, for each path equation in `E`, an egd forcing the two path-evaluations equal:

```
f_0(x,y_0) ∧ ⋯ ∧ f_m(y_{m-1},y_m) ∧ g_0(x,z_0) ∧ ⋯ ∧ g_n(z_{n-1},z_n) ⇒ y_m = z_n
```

This is *exactly* an e-graph: relation symbols = functions to be made total +
deterministic, path equations = congruence/rewrite axioms producing unions.

### The cograph and the left-Kan reduction (§2.3–2.4)

The **cograph** `cog(F)` of `F : C → D` is presented by taking `C ⊔ D`, adding a
generator `α_c : c → F(c)` for each `c ∈ C`, and an equation
`F(f)∘α_c = α_{c'}∘f` for each `f : c → c'` in `C`. (Categorically: the *collage*
of the profunctor `D(F-,-)`.) `prop:cograph_cat`: functors `cog(F) → Set` are
equivalent to triples `(I:C→Set, J:D→Set, f:I→Δ_F(J))`.

**Main reduction (`Lemma quadruple`):** view `I : C → Set` as a `σ`-instance `𝓘`
on the signature of `cog(F)` (empty on the `D`-part and on `α`); compute the free
model `init_{cog(F)}(𝓘)`; then

```
init_{cog(F)}(𝓘) ≅ (I, Σ_F(I), η_I)
```

where `η` is the unit of the `Σ_F ⊣ Δ_F` adjunction. Project the `D`-part to get
`Σ_F(I)`. So **left Kan extension = free model of a cartesian theory**.

### The chase as a pushout (§3.2)

For an ED `ξ : φ ⇒ ∃ψ`, let `front` be the *frozen* `φ`-instance (variables of
`φ` quotiented by its equational atoms, with the smallest relations satisfying its
relational atoms) and `back` the frozen `(φ∧ψ)`-instance; there is a canonical
`h : front → back` — the **categorical interpretation of the ED**.

A **trigger** of `ξ` in `I` is a morphism `f : front → I` (a match of the
premise). It is **inactive** if `f` factors through `h` (the conclusion already
holds), **active** otherwise. `satisfiesED`: `I ⊨ ξ` iff every trigger factors
through `h` (i.e. `σ-Inst(h,I)` surjective = *weakly orthogonal*); `I` satisfies
the cartesian `∃!` form iff that factorization is **unique** (`σ-Inst(h,I)`
bijective = *orthogonal*).

The **chase step** `I ⟶ I'` for an active trigger `f` is the **pushout**:

```
  front  --f-->  I
   |             |
   h             | C(ξ,f)
   v             v
  back  ------>  I'      (pushout)
```

After the step, `C(ξ,f)∘f` is inactive (the rule has fired). Explicitly: for a
**tgd** add fresh elements `foo_{n+1},…,foo_m` and minimally extend relations
(the `s`-components of `C(ξ,f)` are inclusions `Is ↪ I's`) — **this is the
fresh-hole introduction**. For an **egd** quotient each sort by the
generated equivalence and push relations through (`Is ↠ I's`) — **this is the
union-find merge**.

The **parallel chase step** `I ⟶ I'` fires a whole set `𝓕` of triggers at once
via the pushout of the copairing:

```
  ⊔_{f∈𝓕} front_f  --⊕f-->  I
       |                     |
   ⊔ h_f                     | C(𝓕)
       v                     v
  ⊔_{f∈𝓕} back_f  -------->  I'   (pushout)
```

The standard chase is the parallel chase with all `|𝓕| = 1`.

### Free vs weakly free; what the chase computes (§3.3)

A **(weakly) free model** of theory `Ax` on instance `I`: a model `A` with
`h:I→A` such that for any model `A'` and `h':I→A'` there is a *(not necessarily)
unique* `g:A→A'` with `g∘h = h'`. ("Free" = unique = initial in `I/Mod(Ax)`;
"weakly free" = exists-but-maybe-not-unique = weakly initial.) This is the
universal property a `saturate` result must satisfy.

- `chasecomputesweaklyinit`: a **terminating** parallel chase of a *regular*
  theory computes a **weakly free** model on `I_0`.
- `chasecomputesinit`: if `Ax` is **cartesian**, a terminating parallel chase
  computes a **free** model.

### Fairness & termination (§3.3 — the part that governs halting)

A parallel chase sequence is **fair** if every active trigger is eventually
fired:

```
A parallel Ax-chase sequence I_0 ⟶ I_1 ⟶ ⋯ is fair if, for every n, every ED
ξ∈Ax, and every active trigger f:front→I_n of ξ, there is m≥n such that the
trigger C(n,m)∘f is not active.
```

`coollemma`: if the sequence is **fair**, its colimit `I` is a weakly free model
(and a **free** model if `Ax` is cartesian). `existence`: a fair sequence always
exists (fire *all* triggers each round) — so free models always exist; and (via
`lemma:adjunction`) `Mod(Ax)` is a **reflective subcategory** of `σ-Inst` for
cartesian `Ax` (the free-model functor is the left adjoint / left Kan extension).

**Termination theorem (`chasecompleteness`).** For a cartesian `Ax` (rewritten to
egds + tgds), a parallel chase sequence `I_0 → I_1 → ⋯` **terminates** if:

1. each `𝓕_n` contains at least one active trigger (don't stall);
2. the sequence is **fair**;
3. for every `n` there is `m ≥ n` such that `I_m` satisfies **all egds** in `Ax`
   (egds are eventually saturated — i.e. union/merge catches up to insertion);
4. there **exists a finite weakly free model** of `Ax` on `I_0`.

> **For e-hyp engine — sufficient conditions for fresh-hole termination** (not
> established for the engine). A saturation loop halts when: it keeps firing
> while active (1); it uses a fair schedule that eventually fires every pending
> match (2) — a rule mask must not *permanently* starve a rule; it runs
> congruence/egd merging to quiescence between tgd rounds (3) (the inner egd
> loop of the fast algorithm, analogous to rebuild-to-fixpoint); and a finite
> saturant exists (4).
> Condition (4) is the real obstruction: fresh-hole (tgd) rules can build
> infinite models (cf. `Σ_F(I)(d)` need not be finite). Sufficient *syntactic*
> termination criteria come from **acyclicity of the existential firing pattern**
> (weak acyclicity of the tgds; §4.2 cites onet:DFU:2013:4288) — general chase
> termination is **undecidable**, as is left-Kan termination, but the paper notes
> one can transfer termination between the two.

### The fast deterministic parallel-chase left-Kan algorithm (§4)

The canonical algorithm (`alg:fast`) alternates: an **outer** loop firing *all
active tgd triggers in parallel* (adds one fresh "layer"), each followed by an
**inner** loop firing *all active egd triggers* to quiescence. It terminates iff
the free model is finite, and then computes it. The specialized left-Kan state
(§4.2) per target object `d ∈ D` holds: a carrier set `J(d)`, an equivalence
relation `~_d` (a **union-find**), per-edge relations `J(f) ⊆ J(d_1)×J(d_2)`, and
the unit components `η(c) : I(c) → J(F(c))`. One round applies five bulk actions:

- **α — add new elements:** for every edge `g:d_1→d_2` and `u∈J(d_1)` lacking an
  image, add a fresh `g(u)` to `J(d_2)` and `(u,g(u))` to `J(g)`. *(= tgd /
  fresh-hole introduction; the `g(u)` are Skolem/labelled-null symbols.)*
- **β_D — coincidences from `D`'s equations:** for each `p=q` in `DE` and `u`,
  union `p(u)` with `q(u)`. *(= path-equation congruence.)*
- **β_F — coincidences from `F`:** for each `f:c→c'` in `C`, union `(c',f(u))`
  with `f((c,u))`. *(= naturality of `η`.)*
- **δ — coincidences from functionality:** if `(u,v),(u,v')∈J(f)` with `v≠v'`,
  union `v,v'`. *(= the `∃!` functionality egd: makes each edge deterministic.)*
- **γ — merge:** replace every entry in `J,η` by its `~`-representative.
  *(= rebuild / canonicalize by union-find rep.)*

This α/β/δ/γ vocabulary is close to the e-hyp engine's WRITE / REBUILD loop
(insert fresh, union, congruence, canonicalize), but cast as the chase. The
win is **bulk (table-at-a-time) execution** of these actions instead of one
row at a time — matching the columnar numba design.

## Results

- Implemented in CQL (categoricaldata.net) in Java 11. Memory-optimized state
  stores cardinalities + path-compressed union-finds (a functor to the
  **skeleton** of `Set`) rather than sets of terms.
- ≈ **10×** faster than the three prior left-Kan algorithms benchmarked in the
  same tool (Carmody–Walters / Knuth–Bendix "monoidal", congruence-closure
  "substitute & saturate", and the sequential Bush–Wells chase-like algorithm),
  on random instances of a running "quotient of a set" example (Figures 4–5,
  `src/sigma_scalability.png`, `src/old_scalability.png`).
- Source of the speedup (per jvisualvm): the **bulk/collection-oriented**
  (parallel) actions avoid the per-row read/write overhead that dominates the
  innately sequential prior algorithms — consistent with the database literature
  preferring parallel chase. Scales to multi-gigabyte real-world migrations.

## Assumptions & limitations

- **Termination is undecidable** in general (both chase and left Kan). The
  finite-free-model assumption (`chasecompleteness` cond. 4) is exactly where an
  infinite saturant can defeat you; only *sufficient* syntactic criteria
  (weak acyclicity of existential firing) guarantee halting.
- The general theory assumes the input is made of **labelled nulls** (no
  constants), sidestepping *chase failure* (`n=c` collapses null to constant;
  `c=c'` for distinct constants **fails**). For left Kan specifically the input
  is untouched, so the constant/null status doesn't matter (`dataexchange`).
- "Free model" (category theory) vs "universal model" (database theory) differ;
  the paper uses **weakly free / free** and a *categorical core chase* variant
  to align them. Replacing instance elements with constants can invalidate a
  previously-valid universal model (`universalcounterexample`).
- The fast algorithm targets the **skeleton** of `Set` (works up to iso, tracks
  cardinalities not concrete element identities).

## Open questions / things to verify

- Map e-hyp engine's `saturate` ↔ this chase precisely: is its immediate-consequence
  operator the *parallel* chase (fire-all-matches-per-round), and is the rule-mask
  schedule **fair** in this paper's sense? A schedule that starves a rule would
  break completeness.
- Which rule shapes are genuinely cartesian (`∃!`, force a unique witness /
  coarity-1 collapse) vs merely regular (`∃`, weakly free / a formal-join e-box)?
  The (unshipped) additive ⊥ e-box for coarity-m looks like the *regular* (weakly
  free) case; the coarity-1 term fragment is the *cartesian* collapse.
- Borrow a concrete **weak-acyclicity / firing-acyclicity** termination check for
  fresh-hole rules from the cited chase-termination literature
  (onet:DFU:2013:4288).
- Confirm "applying ⟦T⟧ as a functor = left Kan extension" lines up with
  `Lemma quadruple`'s cograph construction for our specific theory functors.

## References to follow up

- Bush, Walters et al. (BUSH2003107) — sequential left-Kan / "substitute &
  saturate" actions α/β/δ/γ this algorithm parallelizes. (The action names and
  state design come from here.)
- Carmody–Walters (CARMODY1995459) — earlier left-Kan algorithm; left-Kan
  termination undecidable.
- Deutsch, Nash & Remmel (Deutsch:2008:CR…) — the **core chase**, completeness;
  basis for §Appendix categorical core chase.
- Onet (onet:DFU:2013:4288) — **chase termination** survey; weak-acyclicity /
  firing-pattern acyclicity criteria — a candidate source for termination checks.
- Johnstone, *Sketches of an Elephant* (johnstone_2002) — cartesian / finite-limit
  theories, essentially algebraic theories.
- Abiteboul, Hull & Vianu (abiteboul_hull_vianu_1996) — egds/tgds, the chase in
  database theory.
- Benedikt et al. (Benedikt:2017:BC…) — Skolem chase, bounded-chase benchmarking.

## File map

- `alphaxiv.md` — readable full text (NOTES.md base)
- `paper.html` — ar5iv HTML, exact equations via MathML `alttext`
- `src/fastlk.tex` — LaTeX source: verbatim equations + TikZ/xymatrix diagram code
- `src/*.png` — scalability plots (Figs 4–5)
- `SOURCE.md` — provenance
- `arxiv-id.txt` — for re-fetching
