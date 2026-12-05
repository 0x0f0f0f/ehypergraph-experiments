# SEMANTICS — the canonical spec for enriched equality saturation on graded complexes

## Status and known issues

> **Status: research draft.** This document records the design of an experimental engine. Tags such as
> [VERIFIED]/[GROUNDED] record design intent and the sources consulted, not checked proofs. Soundness is
> established only for the cartesian, coarity-1 fragment with trivial enrichment. Known issues:
>
> 1. **Multi-output merging is cartesian.** Merging each output wire separately, together with
>    hashconsing, gives the store cartesian semantics — unsound for generators with ≥2 outputs in
>    non-cartesian doctrines (counterexample in a symmetric monoidal category with `b: I→A⊗A`,
>    `m: A⊗A→B`: `(b;m)⊗(b;m)` and `(b⊗b);π;(m⊗m)` get identified). Affected text: §3.5 (*Sufficiency*),
>    §6.2 `(cong-fd)`, §10.1 (WRITE), §10.4.
> 2. **"Directed" saturation is not realised.** Union-find labels are group elements, so every edge is
>    invertible and the relation is symmetric; directedness survives only in proof certificates and
>    destructive mode. Affected text: the thesis below, §2.2, §3.4 (the sign-group bullet and the quote
>    after it), §6.3, §7, §13 step 2.
> 3. **The convexity argument is misapplied.** "Dimension ≤ 2 ⇒ every match is convex" applies a lemma
>    about inclusions of molecules where it does not hold; the shipped per-rule convexity gate
>    (`core/_convex.py::needs_convex_for_rule`) is a conservative approximation. Affected text: §3.5′,
>    §11 (Axis 2), §15 [C3].
> 4. **Quantale on the union-find pointer.** Passages that put a quantale on the union-find pointer
>    contradict the requirement that edge labels be invertible (the shipped `Q_uf` is a group; extraction
>    quantales live off the union-find). Affected text: §3.2 (`value` row), §3.4 (*Quantale-valued*
>    instance and the quote after it), §3.5 (*Necessity*, cost/probability bullet), §12.
> 5. **Completeness, least-fixpoint and order-independence** claims are unproved once guards and
>    canonizers are on. Affected text: §9.3, §10.2, §14.1, §17 (closing paragraph).
> 6. **The Lean export is a placeholder.** The live Lean gate checks a placeholder theorem and only
>    asserts that a boolean verdict comes back, so it passes even when Lean rejects the script; the
>    certificate fold is vacuous because all recorded labels are the identity. Affected text: §7 (the
>    *How the kept proof is CHECKED* box), §14.1.
> 7. **Partial doctrine presentations.** Several presentations in `ehyp/theories/` are partial
>    (see their module docstrings); the doctrine tables in §2 and §4 describe the intended presentations.
> 8. **Box-holes are matched as named constants.** `functors/diagram_carrier.py::_generator_op_sym` keys a
>    `HoleBox('f', …)` on its name, so a schematic law over an arbitrary box (e.g. naturality) fires only on
>    boxes literally named `f`; wire-holes are true pattern variables. Affected text: §3.2 (`iface`), §5,
>    §6.2 `(rule)`.

This is the long-form spec. It draws on the literature and is checked against the code in `ehyp/`: where
the two disagree, the code is the reference and this document is the thing to fix. Pointers of the form
`⟶ path` name the code that realises a passage.

**Epistemic tags.** **[DEF]** a definition we are making; **[VERIFIED]** a theorem in a cited source, read
and checked; **[GROUNDED]** a design choice directly supported by a cited source; **[CONJECTURE]** believed
with reason, proof sketched; **[SPECULATIVE]** a bet not yet grounded; **[OPEN]** a precise gap, not yet
resolved.

> **One-sentence thesis (a design goal).** _There is a single computational object — a directed Hom-arrow on
> a graded directed complex — and a single dynamic — least-fixpoint saturation; every apparent "knob"
> (proofs vs no-proofs, directed vs symmetric, e-class vs trace, cost, schedule, binding, dimension) is a
> choice of **enrichment** of the equality authority, and the type of enrichment is the entire calculus._
> The shipped engine does not realise directed vs symmetric (Status issue 2), and the least-fixpoint reading
> is unproved once guards and canonizers are on (Status issue 5).

> **The carrier corollary — wire ≡ spider = UF vertex.** _One object below, too: every `(n,m)` generator of
> every doctrine is a **vertex** of the one enriched union-find — an e-class of its ordered leg-**darts** —
> a wire is a degree-2 vertex, a phaseless `(1,1)` spider **is** a wire, and an opaque box is the same
> vertex in its degenerate configuration. Spider-vs-box, colour, phase, leg-order and fusion are all read
> off the enrichment `E` — there is no hardcoded spider case anywhere in the calculus (§3.5). The columnar
> incidence-cell store is the **implementation** of this vertex, not a second model._

---

## 1. Introduction (the two traditions, and why they are one machine)

Two research traditions have been computing with "things that are equal but written differently."

**(A) Directed rewriting toward normal forms** — Hadzihasanovic's _directed combinatorial topology_ and its
implementation **alifib** `[hk-book]`, `[alifib]`. Here a _value_ is a diagram = a map out of a directed
cell complex (a face poset + orientation), a _computation step_ is an (n+1)-cell `LHS ⇒ RHS`, and _running a
program builds the whole computational trace as a higher diagram_ — "a computation on n-data **is** (n+1)-data."
This tradition has **topological soundness**: every generator realises as exactly one cell
of a CW complex `[hk-book, geometric.tex:680]`, so the combinatorics never drifts from the geometry, and the
matching problem has real complexity guarantees (polynomial up to dimension 3 `[hk-book, acyclic.tex:1788]`).
It produces **proof-relevant traces** (the witness is the (n+1)-diagram), and to guarantee termination it
**forbids units** (no identity cells, so no rewrite can spin in place).

**(B) Equality saturation toward a least fixpoint** — the egg/egglog line, given algebraic semantics by
Suciu et al. `[suciu]`: an e-graph is a _model_ (a partial algebra), and saturation computes the **least
fixpoint** of a monotone rule-application endofunctor = the **chase** = the **free model** = a **left Kan
extension** `[suciu]`, `[fast-left-kan-chase]`, `[lyon-chase]`. Here you _represent all provably-equal terms
at once_ (the e-class), you _optimize_ by extracting a best member, and equality is a _symmetric quotient_
that **forgets how** two things became equal. It embraces `refl` and identities; it is non-terminating by
design and bounded by fuel/schedulers.

These look opposite — directed reduction vs symmetric saturation, keep-the-trace vs forget-the-trace,
forbid-units vs embrace-`refl`, one-path vs all-paths. **The thesis of this document (a design goal, not a
proved result) is that they are the same machine at different settings of one dial.** The dial is the
_enrichment_ of the equality relation:

- Make the equality `+` **idempotent** (`f + f = f`) and you **forget the trace** → tradition (B), the
  e-graph. Leave it **non-idempotent** and you **keep the (n+1)-witness** → tradition (A), proof-producing
  congruence closure. This is, precisely, the **truncation level (h-level) of the Hom-type** (§7).
- **Ignore the orientation/sign** on the equality edges and you get a _symmetric_ equality `=` (an
  equivalence class); **keep the sign** and you would get a _directed_ `≲` (a rewrite/entailment). This is
  intended, not shipped: union-find labels are invertible, so the shipped relation is symmetric (Status
  issue 2). The grounding is Twisted Type Theory `[ttt]` — _variance is directedness_: the directed
  hom-type `Hom_A(a,b)` takes `a : Aᵒᵖ` (contravariant source) and `b : A` (covariant target).
- **Value** the equality in a group `Q_uf` (a phase, a signed weight) and the label rides each edge,
  `⊗`-accumulated by `canon`. (Cost/probability/mask are NOT groups — they ride a separate extraction
  overlay, §12, not the invertible UF fold.)
- Choose whether the loop is **additive** (`add=T`, keep all equivalents — eqsat) or **destructive**
  (`add=F`, one Noetherian normal form — directed rewriting). This is the coordinate that carves the four
  quadrants Q1–Q4, orthogonal to sign.
- Choose the **supply** `W` — which structure the doctrine provides (symmetric crossings, comonoid
  copy/discard, Frobenius/spider fusion, duals) — and the per-operator leg-symmetry `G_wire` rides with it.

(*Dimension* is not a dial — it is the **grade** `ℓ` of a cell, the carrier's own structure; scaling
e-graphs-with-bindings `[e-graphs-bindings]` to the n-categorical behaviour of alifib is a property of the
graded carrier, not an enrichment coordinate.)

So: **one carrier** (a graded directed complex, stored columnarly), **one generator** (the Hom-arrow),
**one dynamic** (lfp saturation), and a **five-coordinate enrichment** `E=(G,h,Q_uf,add,W)` that is the whole
knob-space (§2.0). The rest of this document builds that precisely, grounds each piece, gives pseudocode,
and sketches the conjectures.

---

## 2. The worlds, side by side (orientation tables)

Before any formalism, the map of who-does-what. **[GROUNDED]** from the cited NOTES/sources. **§2.0 is the
notation reference** — every symbol used in this document is defined there, with the code type that
realises it; the rest of §2 is the cross-school dictionary.

### 2.0 Notation — the master coordinate map, the symbol glossary, the equality authority **[DEF; reference]**

Four slogan-equations name the whole machine (each symbol is unpacked below):

$$\textbf{engine} = E = (G,\,h,\,Q_{\mathrm{uf}},\,\mathrm{add},\,W) \qquad
  \textbf{saturation} = \mathrm{lfp}\,(\mathrm{CC}\circ T_R) \qquad
  \textbf{doctrine} = (\mathfrak{S})^{\!\star} \qquad
  \textbf{proof} = \text{un-truncated } \mathrm{Hom}$$

**The master table — the five enrichment coordinates `E`, each an OBJECT with a spectrum (not a flag).**
The loop READS `E`; it never branches on a doctrine name. The tier (§4) is the **join** of every
coordinate's own `.tier`. This is the one table §4 / §10.4 / §14 point back to.

| coord | symbol | object / spectrum (trivial → richest) | code type (`ehyp/core/`) | what it toggles | tier |
|---|---|---|---|---|---|
| variance / sign | `G` (`G_edge`) | `TRIVIAL → Z2(=Sign) → BRAID` | `enrichment.G : Group` (`_valuegroup.Sign/Trivial/Braid`) | symmetric `=` vs directed `≲` (orientation on each UF edge; intended — labels are invertible, so the shipped relation is symmetric, Status issue 2) | SAFE→OUT |
| truncation | `h` | `−1 (prop) → 0,1,… (proof-relevant)` | `enrichment.h : int` | eqsat (`f+f=f`, no forest) vs proof-producing (keep the witness) | — |
| value | `Q` / `Q_uf` | `{∗}(Trivial) → ℤ(AdditiveInt) → phase(PhaseCodec) → words(FreeProductPhase)` | `enrichment.Q_uf : Group` (**must be invertible** — the fold uses `inverse`) | phase / signed weight on each edge, `⊗`-accumulated by `canon` | SAFE→AMBER |
| operational | `add` | `T (additive, keep all) / F (destructive normal form)` | `enrichment.add : bool` | quadrants Q1/Q2 (keep equivalents) vs Q3/Q4 (one reduced path) | — |
| supply | `W` | `∅ → symmetric → comonoid/frobenius/duals/…` | `enrichment.W : Supply` (absorption flags DERIVE from it) | which structure the doctrine supplies; carries the per-op leg-symmetry `G_wire` | SAFE→RED |

> **Dimension is not a coordinate.** Dimension is a **cell property** `ℓ` (grade), not an enrichment
> coordinate; the coordinates beyond `(G, h, Q_uf)` are `add` and `W`.

**Symbol glossary** (grouped; `⟶` code realisation).

- **Enriched-UF labels.** `σ ∈ G` — the orientation/sign carried up a parent-pointer (XOR for `ℤ/2`, add
  for `ℤ`; `⟶ _valuegroup.Sign.compose`). `v ∈ Q` — the value/phase/weight, `⊗`-accumulated by `canon`
  (`⟶ PhaseCodec`/`AdditiveInt`). `μ` (distinct from the sign `σ`) — a **rule substitution**
  holes→terms (`⟶ proof.ProofStep.subst`). `≈[σ,v]` — the one enriched-equality primitive, read three
  ways: ignore `σ` ⇒ `=`; keep `σ` ⇒ `≲`; use `v` ⇒ weighted.
- **Leg-symmetry `G_wire`** — a *separate* per-operator object from `G` (do **not** conflate: Cartesian/Markov
  are symmetric with `G=TRIVIAL`). `1`(`Free`, exact order) · `Sₙ`(`Symmetric`, multiset/sort) ·
  `Zₙ`(`Cyclic`, rotation, planar). `⟶ _canonizer.WireSymmetry`, resolved per-op by `wire_symmetry_for`.
  (`Bₙ` braided legs are aspirational — no `Braided` subclass yet; the braid lives on the *edge* group `G`.)
- **Grading / boundary.** `ℓ` — grade (0 wire, 1 box, 2 rule, 3 theory). `ℓ+1` — the rule/step/trace cell
  `L⤳R`. `ℓ+2` — a theory (its cells are the ℓ+1 rules). `∂⁻`/`∂⁺` — input/output boundary (`src`/`tgt`
  columns); `∂∂=0` the chain condition.
- **Composition / dynamics.** `#ₖ` — pasting/pushout along the whole shared `k`-boundary; `#ᵏ` — the
  generalised span (a *portion* of boundary; = DPOI). `+` — the join (idempotent iff `h=−1`; else keeps
  the trace); `⊥` — in the shipped store only value-id 0 = "no value"; the ⊥ **e-box** (a tagged row with
  consistency classes, `[e-hyp]`) is a RESERVED device, **not shipped** (§3.5). `T_R` / `CC` — WRITE (fire+insert) /
  REBUILD (congruence). `ICO_R = CC∘T_R` — one round; `(−)^*` — least fixpoint = saturation = chase =
  free model; `(𝔖)^*` — meta-saturation (one grade up). Tiers `SAFE < AMBER < RED < OUT`; quadrants
  `Q1–Q4` (the `(G, add)` carve).
- **Type-theory / proof.** `Hom_A(a,b)` (`a:Aᵒᵖ,b:A`) — variance = directedness; `Id` — symmetric path
  type; `‖−‖₋₁`/`‖−‖₀` — the truncation targets. `Proof` — the first-class certificate object
  (`certificate`/`lhs`/`rhs`/`enrichment`; `⟶ proof.Proof`); `verify_proof` — the store-free replay that
  folds `(σ,v)` via `G`/`Q_uf`.

**The equality authority** (the ONE interface every equality goes through; `⟶ core/_uf.IntUF` — the
shipped abelian fast path, whose `canon` returns the `(rep, σ, v)` triple below; `_valuegroup.ValuedUF` is
the same interface for a general non-abelian `G`, folding one label `canon(x) → (root, g)`;
Zucker `[zucker-2025-omelets-onions]` "EMT = SMT − SAT"):

```
fresh()            -> a new e-id
canon(x)           -> (rep, σ, v)     # walk to root, ⊗-accumulate the labels (σ by G, v by Q_uf)
assert_eq(a,b,σ,v) -> ()              # union under the relation a ≈[σ,v] b
eq(a,b)            -> bool            # same rep
```

### 2.1 The same concept across the worlds

| concept               | alifib / Hadzihasanovic `[hk-book]`               | equality saturation `[suciu]`/egg      | Tiurin/Ghica e-hypergraphs `[e-hyp]`,`[e-graphs-bindings]` | Twisted Type Theory `[ttt]`      | Zucker EMT `[zucker]`            | THIS doc                                      |
| --------------------- | ------------------------------------------------- | -------------------------------------- | ---------------------------------------------------------- | -------------------------------- | -------------------------------- | --------------------------------------------- |
| carrier               | regular directed complex (face poset+orientation) | e-graph (e-nodes+e-classes+union-find) | monogamous-acyclic hypergraph + `+`                        | a type = a category              | e-graph + theory canonizer       | graded directed complex, columnar, enriched   |
| a value               | diagram = functor `Mol(P)→X`                      | an e-class                             | a hypergraph diagram                                       | a term `a:A`                     | an e-id (maybe structured)       | a UF vertex (a cell row ≅ its dart-list)      |
| a step                | (n+1)-cell `LHS⇒RHS`                              | a rewrite `l→r`                        | an EDPOI rewrite                                           | a morphism `Hom_A(a,b)`          | a rewrite                        | a directed Hom-arrow (n+1)-cell               |
| equality              | iso of diagrams (no `+`)                          | symmetric congruence `=`               | the `+` join                                               | `Id`-type (on `Set`-types)       | `assert_eq` in canonizer         | `+` at truncation level h                     |
| "rewrites-to" `≲`     | the directed cell itself                          | (not kept)                             | directed `+`-enrichment                                    | `Hom_A(a,b)`, `a:Aᵒᵖ,b:A`        | —                                | sign-keeping Hom                              |
| composite             | pasting `#k` (pushout)                            | term substitution                      | hypergraph composition                                     | composition of morphisms (Segal) | —                                | pasting `#k` / generalised pasting            |
| substitution          | map pushforward `Mol(p)` / `U[W/ı(V)]`            | `σ` applied to RHS                     | interface gluing                                           | `Π`/subst                        | —                                | partial-map / reindex `σ*`                    |
| proof/trace           | the (n+1)-diagram (kept)                          | optional `explain` (spanning-tree)     | —                                                          | a term of the Hom-type           | —                                | non-idempotent `+` keeps it                   |
| dynamics              | directed reduction to normal form                 | lfp/chase/free model                   | additive saturation                                        | (denotational)                   | KB-completion in UF              | lfp saturation, enrichment-parametric         |
| termination guarantee | **forbid units**                                  | fuel/scheduler; weak-acyclicity        | budget                                                     | —                                | may not terminate (self-healing) | weak-acyclicity tier (§11)                    |
| soundness             | **topological** (1 cell/generator)                | model-theoretic                        | DPO theory                                                 | category model                   | SMT-theory                       | topological _when oriented-thin+acyclic_ (§9) |
| complexity            | poly ≤ dim 3 `[hk-book]`                          | datalog/CQ                             | NP-hard match (Frobenius)                                  | —                                | bespoke per theory               | the §4 tier ladder                            |

### 2.2 The enrichment as engine-choice (the trick) **[DEF]**

The five coordinates and their objects/spectra/code-types are the **master table in §2.0** — not repeated
here. Groundings: `G` variance=directedness `[ttt]` + group-labeled UF `[zucker-2025-omelets-onions]`
(group objects, not enums); `h` Hom-is-a-category `[ttt]` + `[coherent-tietze]`; `Q_uf`
enriched cats `[smoothe]`/`[foresight]`; `add` the additive/destructive split (the four quadrants); `W`
supply `[fong-spivak]`.

> **The trick.** Choosing the enrichment `E = (G, h, Q_uf, add, W)` _is_ choosing the engine — five
> coordinates, read never branched on. "Cartesian hashcons eqsat" = `(G=TRIVIAL, h=−1, Q={∗}, add=T,
> W=symmetric+comonoid)`. "alifib proof-producing directed rewriting" = `(G kept, h≥0, Q={∗}, add=F, …)`;
> in the shipped engine only destructive mode and proof certificates keep the direction (Status issue 2).
> `(G, add)` alone carves the four quadrants **Q1–Q4** (§4); the tier (SAFE/AMBER/RED/OUT) is the **join** of
> every contributor's own `.tier` (the group `G`, each canonizer) — no enum switch. **`G` and `Q_uf` are group
> objects** whose `compose`/`inverse`/`identity` the UF folds; the subclass specialises.
> **[CONJECTURE C1; §15.]** _Reduction target: `W`'s connectivity booleans (`symmetric`/`braided`/
> `duals`) derive from the per-operator groups `(G, Q, G_wire)` — only genuine operator data (which ops fuse,
> the comonoid kind, colour↔σ map) is irreducible; not yet fully built (see §3.5)._

### 2.3 The Rosetta tables — one calculus, read across the neighbouring schools **[DEF + GROUNDED]**

The single biggest accessibility problem is that the three core audiences (equality-saturation/databases,
string-diagram/category theory, and type-theory/logic — with λ-calculus and computability as their
computational shadows) each have their own word for the same thing. The two tables below are the dictionary;
every row is the _same_ object or operation of our calculus, named in each school. Read your column. A cell
marked **≅** is an _isomorphism_ (a theorem in a cited source); one marked **≈** is a _reasoned analogy_
(developed and hedged later, esp. §6.5); an _unmarked_ cell is a standard, uncontroversial dictionary
correspondence. (Citations are to the §16 keys; the rows are unpacked in §3–§10.)

**(a) Structures — what the things ARE.**

| our calculus                                      | equality saturation              | string diagrams (Bonchi/HK)              | directed type theory (TTT)      | λ-calculus               | logic                       | computability           |
| ------------------------------------------------- | -------------------------------- | ---------------------------------------- | ------------------------------- | ------------------------ | --------------------------- | ----------------------- |
| the store `G` (graded directed complex, columnar) | the e-graph                      | a (hierarchical) hypergraph / `Mol(P)`   | a context Γ / a category        | a term-graph environment | a sequent database `Γ⊢Δ`    | a machine configuration |
| wire / 0-cell `•`                                 | a sort                           | an object of the PROP                    | a base type                     | a type                   | an atom                     | a tape symbol           |
| cell / ℓ-diagram                                  | an e-node / term                 | an ℓ-cell of a molecule                  | a term `a:A`                    | a (sub)term              | a formula                   | a datum                 |
| **Hom-arrow `a ⤳ b`** (the (ℓ+1)-cell)            | a rewrite `l→r`                  | a 2-cell / rewrite cell                  | `Hom_A(a,b)`, `a:Aᵒᵖ,b:A` **≅** | a reduction `a→β b`      | an entailment `a⊢b`         | a transition            |
| `+` (idempotent join)                             | e-class merge                    | the `+` ⊥-e-box `[e-hyp]`                | `Id`-type (on `Set`) **≅**      | (αβη-)equality           | `=` / bi-entailment         | "same state"            |
| directed `≲` (sign kept)                          | (not kept)                       | semilattice `≲` / DAFOL                  | `Hom` un-truncated **≈**        | one-step `→`             | one-way `⊢`                 | one move                |
| rule `L⤳R`                                        | a rewrite rule                   | a rewrite 2-cell `[hk-book]`             | a typed Hom-family              | a rewrite schema         | an inference rule           | a production            |
| hole / interface `K`                              | a pattern variable               | the DPO interface `K` `[bonchi-ii]`      | a free variable                 | a metavariable           | an eigenvariable            | a read head             |
| fresh RHS ℓ-hole                                  | a fresh e-class (tgd)            | an open boundary port                    | a fresh `∃`-witness             | a **λ-bound** name       | the `∃R` eigenvariable      | a fresh tape cell       |
| theory `T` (grade ℓ+2)                            | the rule set / a Datalog program | a presentation / 3-polygraph `[guiraud]` | a signature                     | a program                | an axiom set / `s(ρ)` rules | a machine description   |
| enrichment `E=(G,h,Q_uf,add,W)` (§2.0)            | (the implicit "mode")            | the categorical enrichment base          | the truncation/variance         | (evaluation strategy)    | the structural-rule regime  | the resource model      |

**(b) Operations — what the things DO** (the algebraic formulation; expanded in §10.4).

| our calculus               | equality saturation          | string diagrams                                   | type theory / λ                     | logic                                        | computability/complexity             |
| -------------------------- | ---------------------------- | ------------------------------------------------- | ----------------------------------- | -------------------------------------------- | ------------------------------------ |
| `intern ⌜d⌝`               | add an e-node                | name a sub-diagram                                | introduce a term                    | assume a formula                             | write a datum                        |
| **READ** `match_r(G)`      | e-matching                   | convex sub-diagram match                          | unification / pattern-match         | premise search                               | a query / scan                       |
| **WRITE** `T_R(G)`         | apply+insert (don't delete)  | additive EDPOI `[e-hyp]`                          | `∃`-introduction / β-expand         | `s(ρ)` proof-search step `[lyon-chase]`      | a (nondeterministic) step            |
| **REBUILD** `CC(G)`        | congruence rebuild           | colimit / quotient                                | quotient by `Id`                    | structural identification                    | state-merging / minimization         |
| `ICO = CC∘T_R`             | one saturation round         | one rewrite round                                 | one reduction round                 | one proof-search round                       | one transition closure               |
| **lfp** `(−)*`             | equality saturation          | the free model                                    | normalisation to βη-normal-form-set | the chase / saturated sequent `[lyon-chase]` | running to fixpoint (halting?)       |
| **meta-saturation** `(𝔖)*` | self-optimising the rule set | coherent (Tietze) normal form `[coherent-tietze]` | elaborating the signature           | cut-elimination on the theory (§6.5)         | a universal machine (theory-as-data) |
| **extraction**             | min-cost term                | optimal section of the e-box                      | read-back / quote                   | proof-certificate read-off                   | decoding the output                  |
| **truncation `h`**         | proofs off ⇔ on              | drop/keep the coherence cells                     | `‖−‖₋₁` vs un-truncated             | proof-irrelevance vs proof-relevance         | forget vs keep the trace             |

**Reading the tables (prose).** A practitioner of equality saturation should read the **Hom-arrow** row as
"a rewrite `l→r`, except we may _keep_ it (a stored proof step) instead of only using it to merge"; a
category theorist reads it as "a 2-cell of a polygraph"; a type theorist reads it as "an inhabitant of the
directed `Hom`-type, `a:Aᵒᵖ,b:A` — variance is the direction." These are not loose metaphors: TTT makes the
`Hom`/`Id` and directed/symmetric correspondences **≅** (a category vs a groupoid, `[ttt]`), and Suciu makes
the **lfp = chase = free model** correspondence a theorem (`[suciu]`). The rows marked **≈** (e.g.
meta-saturation ≈ cut-elimination) are reasoned analogies, developed and hedged in §6.5.

---

## 3. The carrier: a graded directed complex, columnar, with holes

We start from **the minimal ingredients of alifib's graded complexes** and **tables of integers**, and add
only what is forced.

### 3.1 Oriented graded poset (the shape) **[VERIFIED `[hk-book]` ch.2]**

A finite poset `P` is **graded** if every maximal chain from a cell `x` to the bottom has the same length
`dim(x)+1`. An **orientation** labels each covering edge `{+,−}`, splitting the faces of each cell into an
**input** half `∂⁻` and **output** half `∂⁺`. Data: per dimension, for each cell, its `−`-faces and
`+`-faces (and dually cofaces). **[DEF]** This is exactly a per-dimension **signed incidence relation**:
`face(n, x)[y] = −1` if `y ∈ ∂⁻x`, `+1` if `y ∈ ∂⁺x`, else `0` (`rewalt`'s `as_chain`, `[hk-book]` ch.2,11).

### 3.2 The columnar store (efficient data structure) **[DEF; GROUNDED by columnar eqsat practice]**

We hold the complex as a **struct-of-arrays of `int64`**, one row per cell, sharded by
`(grade ℓ, arity n, coarity m, op)` for vectorised, allocation-free batch operations:

```
ROW (one cell):
  edge   : int64           stable cell id
  src    : int64[n]        input boundary  — ids of (ℓ−1)-cells   (∂⁻)
  tgt    : int64[m]        output boundary — ids of (ℓ−1)-cells   (∂⁺)
  grade  : ℓ               dimension level (0 = wire/object, 1 = box, 2 = step/rule, 3 = theory, …)
  iface  : bitmask         which boundary ports are HOLES (open interface; schematic variables;
                           box-holes currently match by name — Status issue 8)
  parent : int64           enclosing functorial box (binder/scope); −1 = top level
  sign   : G               ENRICHMENT — variance/orientation label (default +1)        [coordinate σ]
  value  : Q_uf            ENRICHMENT — invertible group label (phase/signed weight); default unit  [coordinate v]
                           (cost/mask quantales live off the UF, §12 — Status issue 4)
```

Two departures from a flat hypergraph, both forced by the book:

- **`src`/`tgt` point one grade DOWN to _cells_, not only to wires.** A box's boundary is a list of
  `(ℓ−1)`-cells; their boundaries are `(ℓ−2)`-cells; etc. This _depth_ is what lets structural laws be
  **absorbed into the object** instead of checked as predicates (§9). A purely bipartite box↔wire table is
  the `ℓ≤1` truncation of this. **[GROUNDED `[hk-book]` ch.2.]**
- **`iface` (holes).** A _rule_ is schematic: some boundary ports are variables. A hole is an **open
  sub-boundary** — exactly the interface `K` of a DPO span `L ← K → R`. **[DEF; GROUNDED `[bonchi-ii]` DPOI,
  `[hk-book, constructions.tex:60]` "needs the span".]**

### 3.3 Oriented thinness (so the columns are a chain complex) **[VERIFIED `[hk-book, ogposets.tex:865]`]**

Not every oriented graded poset gives a chain complex. **Oriented thinness** — for all `x ≤ y` with
codimension 2 the interval `[x,y]` is a sign-constrained "diamond" — is the **exact condition** under which
the signed-incidence data forms an **augmented chain complex** `∂∂=0`, functorially `[hk-book, ogposets.tex:21,
935]`. Oriented thinness is *intended* as a store invariant; the shipped store does not yet check or maintain
it (§13 step 5). Where it holds, `(grade, src, tgt, sign)` is _literally_ a chain complex, and Steiner theory
applies (§9).

### 3.4 The equality authority: an _enriched, generalized_ union-find **[DEF; GROUNDED `[zucker]`]**

Equality of wires/cells lives in **one generalized union-find** — whose e-classes are, under the vertex
reading of §3.5, simultaneously the **wires and the spiders/vertices** (a wire is a degree-2 vertex) —
with Zucker's abstract interface `[zucker, §3]`:

```
fresh()        -> eid
canon(x)       -> (rep, accumulated σ ∈ G, accumulated v ∈ Q)     # find, carrying the enrichment
assert_eq(a,b, σ, v)                                              # union, composing the enrichment
eq(a,b)        -> bool
```

- **Plain** instance = ordinary union-find (Cartesian/uninterpreted base case).
- **Group-labeled** instance = each parent pointer carries a group element `σ`; `canon` composes labels up
  the chain, inverts to flip leaf↔root `[zucker, §3.2; Lemerre–Lesbre]`. **With `G = ℤ/2` this is one sign
  bit per edge**: `canon` pointer-chases on `abs(eid)` and flips the bit. Because every label is invertible,
  this instance still yields a symmetric relation (Status issue 2). **[GROUNDED]**
- **Category-labeled** (the GENERAL form; group is the invertible special case) = the edge label need only
  come from a **category** — `identity`/`compose` required, **`inverse` OPTIONAL**. `inverse` is used
  ONLY to flip leaf↔root, so a **groupoid** suffices for symmetric equality and a plain **category/monoid**
  for the *directed*, non-invertible cases (planar / non-symmetric legs, coarity>1 boundary maps,
  thinnings/restrictions). Beyond a group, `assert_eq` gains two powers: it **controls the parent
  direction** (orientation), and it may **mint a fresh class at the labels' MEET** (a `makeset`-parent —
  Zucker's WCT/LCM, which is a **pushout** — the SAME operation as the adhesive/DPO pushout on the
  topological side, §8). Zucker's thinning-UF builds exactly this and refutes the folklore that group
  axioms are necessary. Our `G`/`Q` seam is the invertible-abelian fast path; the general path is the
  same interface with `inverse` dropped. **[GROUNDED `[zucker-2026-lifting-egraphs]`.]**
- **Semantic-e-id** instances = theory-specific canonizers (AC/multiset via sorted reps; linear via
  row-echelon; etc.) `[zucker, §3]` — the _algebraic_ structural cells compiled into the UF instead of left
  as rewrite rules. (The book's _generalised pasting_ handles the _non-algebraic_ structural cells; §8.)
- **Value-labelled** instance = each edge also carries `v ∈ Q_uf`, an element of an invertible group (phase,
  signed weight); `canon` composes `v` up the chain. Cost, probability and scheduling masks are not groups;
  they live in a separate overlay off the union-find (§12, Status issue 4).

> _A plain UF gives an e-graph; group labels give phases and orientation-tracking (orientation survives in
> proof certificates, not in the relation — Status issue 2); a theory canonizer gives AC/linear/multiset
> "modulo theory"._ All of these are the **same** interface with a richer `E`. **[CONJECTURE C1.]**

### 3.5 Why the enriched union-find is _necessary_, _sufficient_ on the cartesian/coarity-1 fragment, and cheap **[GROUNDED `[zucker]`, weighted-UF folklore]**

The columnar store of §3.2 is just integer arrays; on its own it cannot represent the system. The claim of
this subsection is: **on the cartesian/coarity-1 fragment (Status issue 1), the cell columns + an enriched
union-find + one derived hashcons index are _exactly_ enough, and the enrichment adds two integer columns to
the union-find and _no_ new data structure**, so an existing e-graph implementation pays nothing when the
enrichment is off.

**Necessity.** Cells store their boundaries as _wire ids_; "which wires are the same value" is the union-find.
That much is the ordinary e-graph. But the three things this document is about each need _one label carried on
the union-find edges_:

- **proofs/direction** need a **sign** `σ∈G` on each edge (which way the equality was derived; since labels
  are invertible, the orientation is kept in proof certificates, not in the relation — Status issue 2);
- **phases/signed weights** need a **value** `v∈Q_uf` on each edge (cost and probability are not invertible
  and live off the union-find, §12);
- **binders/α-equivalence** need a **permutation** `σ∈Sym` on each edge (slotted-style);
- **leg-ordering / wire-symmetry** rides the same _rank_ machinery but is a **third object, `G_wire`**,
  distinct from the edge group `G` (do NOT conflate: Cartesian/Markov legs are symmetric while the edge
  `G=TRIVIAL`). A generator's legs carry a positional **rank** (the row's `src`/`tgt` index *is* the rank),
  and `G_wire` is the **per-operator symmetry group** by which that rank may be permuted before canon —
  resolved algebraically per operator by `wire_symmetry_for(E, store, op_id)` (`⟶ _canonizer.WireSymmetry`),
  never by a doctrine name. Its instances (`⟶` subclasses): `Sₙ` `Symmetric` ⇒ forget the rank (sort to a
  multiset — spiders already sorted); `1` `Free` ⇒ exact order (= the row); `Zₙ` `Cyclic` ⇒ rotation
  (planar/pivotal). `canonicalize(legs) → (canon, perm)` returns the witnessing permutation, which is
  **recorded as `leg_perm` on the proof step** and replayed by congruence (`_cong_step`), so the leg pairing
  is the recorded witness, not a greedy re-sort. (`Bₙ` braided legs are aspirational — there is no `Braided`
  subclass yet; a braid today lives on the *edge* group `G` as the faithful free-group `Braid` with ℤ
  writhe on `v`.) So "spiders as ranked vertices" IS the already-enriched row store (a row = a hypergraph
  vertex: op + ordered incidence + `(σ,v)` + the operator's `G_wire`), NOT a separate rotation structure.
  There is a SECOND, orthogonal absorbed axis — operator **multiplicity**: `A` ⇒ **sequence**, `AC` ⇒
  **multiset** (the `S_n` quotient above), `ACI` (idempotent) ⇒ **set** (duplicate legs collapse). The
  `ACI`/**set** point is the idempotent refinement of `AC`/multiset; both are canonical-rep quotients at
  hashcons, not new columns `[delmas-2026-semi-persistent-egraph; rosin-2026-ac-equality-saturation]`.

**The one-object model — wire ≡ spider = UF vertex (the carrier half of the thesis).** This is the
primary reading of the carrier, universal — not a Frobenius special case (Bonchi *Frobenius = hypergraph*;
the pyzx graph-like discipline): **every `(n,m)` generator, in every doctrine, is a
UF _vertex_ — an e-class of its ordered leg-darts** (half-edges); **every wire between vertices is an
`α`-edge** (a dart-pairing that preserves multiplicity — `k` parallel wires = `k` α-entries); **every wire
is itself a degree-2 vertex**, and a **phaseless `(1,1)` spider _is_ a bare wire** — the `(σ,v)=(0,0)` UF
edge, shipped literally (lowering unions a phaseless same-colour `(1,1)` spider in→out with its colour on
`σ`, no cell). The enrichment supplies everything the vertex needs; nothing is a doctrine special case:

- **colour / crossing-parity rides `σ ∈ G`** on the pointer (Z/X as σ-parity; a Hadamard is the `σ=1`
  α-edge); **phase / rank / writhe ride `v ∈ Q_uf`** — one value channel, read per doctrine;
- **leg-order is the per-operator match-time quotient `G_wire`** on the dart rank (`S_n` multiset · `1`
  exact = the row order · `Z_n` cyclic · `B_n` aspirational — the `G_wire` entry above) — never a stored
  rotation;
- an **opaque box is the same object in its degenerate configuration** — `G_wire = 1` (the dart rank is
  exact) and not mergeable. Nothing is a different *kind* of thing from a spider: a `Box f`, a Hopf `m`,
  a Markov `Copy`, `eval`/`curry` are all the one `(darts, σ, v)` record under a different quotient +
  fusion flag;
- **mergeability DERIVES from the supply `W`** (`Supply` emits the `SpiderFusion` rung iff `W` provides
  Frobenius structure; its fusable operators are declared data, `SpiderFusion(operators=…, box_kinds=…)`)
  — never an `isinstance`, an op-name sniff, or a colour string. Colour is data the engine is parametric
  over (`colours_on_sign`); ZX is one instance of the `(G, Q_uf, W)` dial, not a hardcoded doctrine;
- **fusion = union of vertices** (edge contraction: phase adds on `v`, wire multiplicity is kept as the
  α/dart count), completed by the **three companion rules** of the pyzx graph-like set: edge contraction
  (same-colour fusion), self-loop removal (same-colour scalar-free; a cross-colour/Hadamard self-loop is
  kept — it is antipode/Hopf structure), identity removal (the phaseless `(1,1)` ≡ wire above).

> **The one sound criterion: the vertex keeps its incidence.** The crude shortcut — "union a spider's `n+m`
> legs (wires) into one e-class, phase on one `v`" — is unsound: a phase is an `(n+m)`-ary property of the
> vertex and cannot ride a binary wire relation (every phase total wrongly proves), and leg-union erases wire
> multiplicity (bialgebra/Hopf collapse `2 wires ≡ 1`; cross-colour wrongly fuses). The dart model is not a
> leg-union — the α-edges are precisely what preserves the incidence. `σ` genuinely rides the pointer
> (colour/Hadamard _is_ a relation between two wires); the phase is the vertex's own value.

> **Storage: `vertex + rank-on-v ≅ row`.** The columnar realisation of the vertex is the SoA **incidence
> cell** — the row's `src`/`tgt` array index _is_ the dart rank, so a store row _is_ the vertex's ordered
> dart-list and the thesis asks for **no store rebuild** (variadic spiders are additionally scanned through
> the tall per-port incidence view, `carrier_matcher/_variadic.py`). Two semantically equivalent
> realisations of **fusion-as-vertex-union** exist; the spec is written so that **no theorem may depend on
> which one is running**, and only (i) runs. **(i) Shipped:** the engine realises it as a **node-merge** —
> the `SpiderFusion` rung re-interns a connected same-operator component as one fused cell carrying the
> summed phase as its value, never unioning boundary wires, with the interchangeable output legs closed by
> the cocommutative boundary reader (`_canonizer.spider_boundary_index`; the hypergraph-node residue that
> single-output term-congruence cannot close, phase-guarded). It was chosen for engineering reasons: one
> numba congruence, no shadow UF, no matcher rewrite (the cell-CQ already reads the dart incidence).
> **(ii) Prototyped, not shipped:** a direct `vertex_union` on the one UF. Representation, structural fusion
> and the cross-colour redexes (bialgebra/Hopf/copy/colour-change) were matched on vertices + α-edges in
> standalone experiments, but an in-engine wiring regressed on cross-colour internals and was reverted. It
> is the realisation to re-attempt if the combinatorial map is wanted as the implementation for its own
> sake. Either way the vertex is the model; the incidence cell (or the tall-variadic view) is its storage.

A plain union-find carries none of these, so it _cannot_ be the carrier for an engine that wants proofs,
phases, and binders at once. The enriched union-find is therefore forced — it is the _minimal_ structure
that holds all three on one set of pointers.

**Sufficiency (cartesian/coarity-1 fragment only — Status issue 1).** Together with the cell columns and a
derived index, nothing else is needed on that fragment. Concretely the whole system is:

```
CELLS    edge:int, src:int[n], tgt:int[m], grade:int, iface:bitmask, parent_box:int   (one row per cell)
WIRES    parent:int, sign:G, val:Q_uf                    (the enriched UF; e-classes = wires ≡ vertices)
INDEX    hashcons : (op, canon(src)) ↦ edge                                            (DERIVED, not stored twice)
E-BOX    RESERVED, NOT SHIPPED — rows with op=⊥ + a consistency-class tag (`[e-hyp]`)
```

Check it against every operation (§10): **READ** groups `CELLS` by `(grade,op)` into per-shape frames and
joins them (a conjunctive query, §3.5′ below) — no new structure; **WRITE** calls `intern` (a hashcons lookup)
and `assert_eq` (a union) — both on the arrays above; **REBUILD** groups `CELLS` by `(op, canon(src))` and
unions congruent rows — `canon` is the enriched-UF find. **The ⊥ e-box is not part of the shipped carrier**
(in the shipped store `⊥` is only value-id 0 = "no value"). The shipped additive WRITE realises the
nondeterministic `+` as a UF union of the two sides' output classes. That union is **not** a substitute for
`[e-hyp]`'s consistency classes: it keeps alternatives apart only on the cartesian / coarity-1 fragment. For a
generator with ≥2 outputs in a non-cartesian doctrine, per-leg wire merges let a match or an extraction mix legs
of different alternatives — a known soundness gap. The ⊥ e-box (`[e-hyp]`'s ⊥-edge with distinct consistency
classes, again just rows) is the RESERVED fix. So `CELLS + enriched UF + derived hashcons` is what ships;
`+ ⊥-rows` is what `[e-hyp]`'s completeness theorem needs. **[GROUNDED for the cartesian/coarity-1 fragment;
e-box completeness is `[e-hyp]`, not shipped.]**

**It costs nothing (the numeric/combinatorial point).** The labels live _on the parent-pointer array itself_
— `sign` is one `int8`/`int` column, `val` one `Q_uf` column, parallel to `parent`. `find(x)` composes the label
to the root while it walks (XOR for `G=ℤ/2`, add for `G=ℤ`, `⊗` for `Q_uf`); path-compression folds the
accumulated label when it relinks, exactly as classical **weighted/labelled union-find** does
(near-inverse-Ackermann, the same asymptotics as a plain UF). When the enrichment is off (`sign≡+1`,
`val≡unit`) the columns are constant and the arithmetic is identity, so the hot loop is **byte-for-byte the
plain union-find** — _no existing implementation is slowed._ There is **no side index, no per-node object, no
pointer chasing beyond the union-find that is already there**: the enrichment is two more `int` columns and a
fold during `find`. This is the design constraint "no extra structures that slow all existing implementations,"
met. **[GROUNDED `[zucker, §3.2]` (group-labelled UF) + Tarjan weighted-UF.]**

### 3.5′ Conjunctive queries and the molecule matcher **[CONJECTURE — `[zhang-2022-relational-e-matching]` + `[hk-book]`; see Status issue 3]**

The matcher has two faces. **Combinatorially**, matching a rule LHS `L` is a **conjunctive query**: its
atoms are `L`'s cells, joined on shared wire-variables; the answer is the set of homomorphisms `L→G`,
computed as a join of the per-`(grade,op)` integer frames (a _limit_/pullback on shared columns).
**Topologically**, a _valid_ rewrite match is a **convex (path-induced) sub-molecule** — the LHS pattern is
**round** (compile-time; `[hk-book, layerings.tex:1326]`) and its image is **path-induced** (runtime;
`[hk-book, layerings.tex:1352,1374]`, decided for a DAG flow graph by "contract the matched set, test
acyclicity", `O(V+E)`).

These are the **same query with one extra predicate**: the conjunctive-query answer (all homs `L→G`) is a
_superset_ of the legal matches, and convexity/roundness is the _filter_ selecting the legal ones.

> **Unproved: when is the filter vacuous?** A string diagram is a `dim-2` molecule (boxes = 2-cells, wires
> = 1-cells), and for inclusions of molecules at `dim ≤ 2` path-inducedness is automatic
> (`[hk-book, acyclic.tex:1691]`). The tempting conclusion — that the convex filter is therefore vacuous for
> object-level string-diagram rewriting — applies the lemma where it does not hold (Status
> issue 3). The shipped engine does not rely on vacuity: it keeps a conservative per-rule gate
> (`core/_convex.py::needs_convex_for_rule`, §6.3, §11).
>
> The `dim-3` convex `Flow₂` check (`[hk-book, acyclic.tex:1788]`, counterexample `layerings.tex:1597`) is
> needed at least for meta-saturation — submolecule-matching a `dim-3` molecule into a `dim-3` molecule,
> i.e. rewriting-on-rewrites of the structural 2-cell laws `𝔖` (§4). It would need codimension-1 boundary
> maps the SoA store does not expose; deferred with meta-saturation.
>
> **Monogamy is a separate hardness axis.** Dropping monogamy makes matching **sub-hypergraph isomorphism**
> (`[bonchi-ii]`, NP-hard) — orthogonal to the convex/dimension story. That, and **braided non-termination /
> unknot-hardness** (`σ;σ⁻¹⤳id`, guarded by `fuel` + special-edge-cycle detection, §11), are where the
> known hardness lives.

The design aim is _one columnar join_ (cheap, vectorised, the eqsat-community's relational matcher) whose
answers are topologically sound. Whether, and for which rules, the post-filter can be dropped is open.

---

## 4. The doctrine ↔ complexity ↔ topology ladder (what "which composites are legal" costs)

A **doctrine** is _not_ a flag bag and _not_ a fibration. **[DEF]** A doctrine is the **coherent normal
form** of a _presentation_ `P = (G, 𝔖)` of structural generators `G` (symmetry σ, copy Δ, discard !, cup/cap
η/ε, spider) and structural 2-cells `𝔖` (their laws); its normal form `P★ = (𝔖)★` is computed by
**meta-saturation** (saturation of the rules-on-rules to a coherent presentation, Squier/Tietze
`[guiraud]`, `[coherent-tietze]`). Two presentations present the same doctrine iff `P★` agree. From `P★` one
**reads off** the connectivity calculus, the canonizer, the matcher plan, and the complexity/topology tier.

The tier ladder is **literal topology, not analogy** `[delpeuch-vicary, Thm 43]`:

| doctrine                      | diagrams = topology  | equality decided by           | tier / complexity                                    | what makes it hard                                |
| ----------------------------- | -------------------- | ----------------------------- | ---------------------------------------------------- | ------------------------------------------------- |
| Cartesian / coarity-1         | trees                | congruence closure (hashcons) | **SAFE**, ~P                                         | (nothing)                                         |
| planar monoidal (no σ)        | planar 2D            | exchange normalization        | **SAFE**, P `O(ve)`                                  | —                                                 |
| symmetric (σ²=1)              | 2D, free crossings   | convex DPOI mod σ²=1          | **AMBER**, P (left-connected)                        | non-left-connected match = NP-hard                |
| compact closed                | 2D + cups/caps       | convex DPOI + snake           | **AMBER**, P (LC)                                    | —                                                 |
| **braided (σ²≠1)**            | **3D tangles/knots** | **3D isotopy**                | **OUT** — UNKNOT-hard; naive saturation **diverges** | crossings self-referential (Reidemeister-II loop) |
| **Frobenius** (drop monogamy) | open hypergraphs     | subgraph-iso match            | **RED** — NP-hard match                              | unrestricted connectivity (spiders)               |
| **ZX** (Frobenius + phases)   | phased open graphs   | subgraph-iso + phase (`v∈Q`)  | **RED** — NP-hard match, phase-carrying              | spiders + a phase group on `v`                    |
| 4-manifold                    | 4D                   | homeomorphism                 | undecidable                                          | Markov                                            |

**Realized by (code) — the tier is a JOIN, not a switch.** Each row's tier is the `.tier` join of its
contributors (§2.2): the edge group `G` (`TRIVIAL` SAFE · `Sign`/`Z2` AMBER · faithful `Braid` OUT), the
per-operator `G_wire` (`Free`/`Symmetric`/`Cyclic` — §3.5), and the supply `W` whose `duals`/monogamy carve
Frobenius/ZX into RED. No doctrine name is switched on: Cartesian/Markov ride `G=TRIVIAL` + a comonoid `W`;
compact/pivotal ride `W.duals`; braided/ribbon ride the `Braid` edge group; Frobenius/ZX drop monogamy (RED;
the conservative per-rule `is_convex` gate runs there, §6.3, §11) and ZX additionally puts a phase group on
`v∈Q_uf`. So the ladder's four tiers are read off `(G, G_wire, W)`.

Two orthogonal hardness axes generate the table **[VERIFIED `[delpeuch-vicary]`, `[bonchi-i/ii]`]**:
**crossing-involutivity** (`σ²=1` ⇒ tractable symmetric; drop it ⇒ braided/3D/UNKNOT) and **monogamy**
(present ⇒ string diagrams as monogamous-acyclic cospans; drop it ⇒ Frobenius/hypergraph-iso). And the
boundary is **dimension**: every molecule of dim ≤ 2 is acyclic, every molecule of dim ≤ 3 is
_frame-acyclic_ `[hk-book, acyclic.tex:1745]`, and **frame-acyclic ⇒ `Mol(P)` is a polygraph** with the
**convex `Flow₂`-subgraph** matching criterion `[hk-book, acyclic.tex:644,1788]`. Above dim 3 / non-acyclic,
that breaks. **The tier is the termination behaviour of meta-saturating `𝔖`** (§11; conjecture C6 —
meta-saturation is not built): SAFE/AMBER = terminates (completeness is unproved once guards and canonizers
are on — Status issue 5); RED = NP-hard, budget-capped; OUT = diverges. Termination has a _syntactic
sufficient criterion_: a rule set is **weakly term acyclic** (no cycle through a "special" edge — the
existential/fresh-hole flow from an lhs position to a fresh rhs subterm) ⇒ `EqSat` converges in
**polynomially many** steps in `|G|` `[suciu, Thm 20]`. So SAFE/AMBER ⊇ weakly-term-acyclic; the
fresh-hole (TGD) rules are exactly the ones that can break it, and braided's `id ⤳ σ;σ⁻¹` is the
archetypal special-edge cycle (OUT).

### 4.1 The same ladder read as computability and complexity **[VERIFIED tiers `[suciu]`,`[delpeuch-vicary]`; the cut↔power link is the standard analytic-fragment fact]**

The doctrine ladder is simultaneously a **complexity ladder** and, at its top, a **computability** statement.
Saturation `(−)*` is a monotone inflationary operator; _reaching its fixpoint is running a computation_, and
asking whether it halts is the **termination problem**, which `[suciu]` pins exactly:

| tier (doctrine)                       | equality decided by      | complexity / computability class        | what makes it that hard                             |
| ------------------------------------- | ------------------------ | --------------------------------------- | --------------------------------------------------- |
| Cartesian / coarity-1                 | congruence closure       | **PTIME** (near-linear)                 | acyclic terms; weak-term-acyclic `[suciu, Thm 20]`  |
| planar / symmetric (left-connected)   | convex CQ match          | **PTIME**                               | left-connected ⇒ every match convex `[bonchi-ii]`   |
| symmetric (general match) / Frobenius | sub-hypergraph iso       | **NP-hard**                             | convex matching = subgraph isomorphism `[bonchi-i]` |
| braided (σ²≠1)                        | 3D isotopy               | **UNKNOT-hard** (∈ NP∩coNP; PTIME open) | knot recognition `[delpeuch-vicary, Thm 43]`        |
| general theory, single instance       | does `(−)*` halt?        | **R.E.-complete**                       | the halting problem `[suciu, §5]`                   |
| general theory, all inputs            | does `(−)*` always halt? | **Π₂-complete**                         | universal halting `[suciu, §5]`                     |
| 4-manifold / unrestricted             | homeomorphism            | **undecidable**                         | Markov                                              |

Three readings make this a genuine computability story, not a slogan:

- **Saturation is general computation.** Because termination is R.E.-/Π₂-complete `[suciu]`, the engine is
  Turing-powerful; "will my theory saturate?" is undecidable in general. The **weakly-term-acyclic** fragment
  (no cycle through a fresh-hole/"special" edge, `[suciu, Thm 20]`) is the guaranteed-PTIME analytic island.
- **The cut/abstraction axis is the (decidable) analytic ↔ (Turing-complete) full axis.** A rule with
  _no_ fresh RHS holes (`vars(R)⊆vars(L)`) is **cut-free/variable-preserving** — it cannot manufacture new
  objects, so saturation grows nothing unbounded and tends to terminate. _Allowing_ fresh RHS holes (§6.5)
  admits **cut** (abstraction-introduction); this is exactly where Turing-completeness and undecidability
  enter, the same way unrestricted cut breaks proof-search termination, and the same way Lafont's three
  cells + six rules become Turing-complete by allowing duplicator/constructor interaction `[lafont]`.
- **Homoiconic meta-saturation is a universal machine.** Since a theory is data (grade ℓ+2, §10.5),
  saturating a theory by its own rules is a machine simulating machines (an s-m-n / universal-TM move);
  `fuel` is then a _resource bound_, and bounding it carves out resource-complexity classes (the
  metered/graded-monad view, §12). _If you fix the doctrine you fix the complexity class; if you make the
  theory itself the data you get a universal evaluator; if you bound the fuel you get a resource class._

---

## 5. Syntax (concise, readable)

We give a single grammar. Sorts/objects are 0-cells; everything else is a cell.

```
wire sorts      X, Y, Z          objects (0-cells); an object is a WORD X ∈ Sort* (contexts X⊗Y⊗…, unit I).
                                 `n→m` is the one-sorted shorthand for `•^n → •^m`
generator       g : X → Y        a box with input word X, output word Y                      (grade 1)
diagram         d ::= g | id_X | d ; d | d ⊗ d | (d)        composites: ; sequential, ⊗ parallel
hole            ?x : X | ?f : X→Y       a schematic variable (a wire-hole / a box-hole; box-holes currently
                                        match by name — Status issue 8)
interface       K                       the shared holes of a rule = the DPOI interface (a first-class object)
rule (span)     L ←l K →r R      a directed (grade ℓ+1)-cell as a SPAN: interface K + legs l:K→L, r:K→R.
                                 l mono ⟺ left-linear (unique pushout complement `[bonchi-iii; baldan-left-linear]`);
                                 fresh RHS holes ∉ K = the existential/tgd case; a merge (e-class union) is a
                                 left-linear rule fired at a non-injective match `[baldan-left-linear]`.
                                 Equal-boundary `L ⤳ R` is the special case K = ∂L = ∂R (l,r the boundary inclusions).
equation        L ≅ R            ≝ (L ⤳ R) ∧ (R ⤳ L)   = a rule span and its converse (the two legs swapped)
theory          T = {r₁,…,r_k}   a set of rules = a grade-(ℓ+2) presentation; itself a diagram (homoiconic)
proof witness   p : a ≈[σ,v] b   p is a Hom-cell witnessing a ≈ b at GRADING (σ,v) ∈ G×Q (the + edge/step)
```

- A **pasting** `d ; e` glues output wires of `d` to input wires of `e` — at the diagram level this is
  composition; at the cell level it is the book's `#k` pushout along the shared k-boundary `[hk-book,
molecules.tex:98]` (§8).
- A **hole** is an open boundary port (`iface` bit set). A rule with holes is _schematic_; matching
  instantiates the wire-holes (box-holes are matched as named constants today — Status issue 8).
- **`p : a ≈[σ,v] b`** is the only equality primitive: a witness `p` (the Hom-cell) whose GRADING is a single
  group element `(σ,v) ∈ G×Q`. Reading it three ways (the central move): ignore the grading → symmetric `=`;
  keep `σ` (orient the witness) → directed `a ≲ b` (intended; the shipped relation is symmetric — Status
  issue 2); read `v` (the phase) → graded/weighted equality. (Cost and
  scheduling masks are NOT this `v` — they are a non-invertible overlay on rows, §12; `v` here is the
  invertible group the UF folds, §3.4.)
- Diagrams are taken up to the **free STRICT monoidal structure** — interchange `(d;e)⊗(d';e')=(d⊗d');(e⊗e')`,
  associativity and units of `;`/`⊗` hold by construction of the diagram, so they are never `≈`-rules; `≈` adds
  exactly the theory `T` and the supplied structural laws `𝔖(W)` (§4) on top.

Judgments (§6 gives the rules):

```
Γ ⊢ d : X → Y                 d is a well-formed diagram of boundary X→Y in context Γ
Γ ⊢ p : d ≈[σ,v] e : X → Y    p (a Hom-cell) witnesses that d,e are enriched-equal at grading (σ,v)∈G×Q
Γ ⊢ d ⤳ e                     d directedly rewrites to e (a kept step — a GENERATING witness of ≈)
```

---

## 6. Deduction rules (the calculus)

We present the calculus as **judgements-in-context** (natural-deduction / type-theoretic style), *not* in
the Gentzen sequent sense: an **enriched equational logic** for the symmetric `≈` (§6.2 — a `G×Q`-graded
groupoid, i.e. Birkhoff equational logic enriched over a group), a **directed generating relation** `⤳`
(§6.3), and its **Hom-elimination** (§6.4). There are deliberately no left/right introduction rules and no
structural/cut rules; `Γ ⊢ J` is a judgement in a context, not a sequent `Γ ⊢ Δ`. The genuine **sequent
calculus of this engine is its dynamics** — the chase read as bottom-up proof-search with the existential
right-rule `s(ρ)` (§6.5, §10.2 `[lyon-chase]`), whose inference steps ARE READ/WRITE/REBUILD; that is the
one place a real `Γ ⊢ Δ` with structural rules appears, and §6 below is its equational/type-theoretic
companion, not a substitute. `Γ` is a signature/context (generators, holes, and the structural generators
of the chosen doctrine). **[DEF; the structural rules grounded as cited.]**

### 6.1 Formation / typing (diagrams compose)

```
(gen)   g:X→Y ∈ Γ                         (id)   ───────────────       (seq)  Γ⊢d:X→Y   Γ⊢e:Y→Z
        ─────────────                            Γ ⊢ id_X : X→X               ─────────────────────
        Γ ⊢ g : X→Y                                                          Γ ⊢ d;e : X→Z

(par)   Γ⊢d:X→Y   Γ⊢e:Z→W                 (hole) ?f:X→Y ∈ Γ
        ─────────────────────                    ─────────────
        Γ ⊢ d⊗e : X⊗Z → Y⊗W                      Γ ⊢ ?f : X→Y
```

Types are object-WORDS `X,Y ∈ Sort*`; `(seq)` composes iff the middle WORDS agree (not merely the arities). The
one-sorted PROP is the case `X=•^n`, where `X→Y` reads as the arity `n→m` (§5). Structural generators (σ, Δ, !,
η, ε, spider) enter as extra `(gen)`s **with their laws as 2-cells in `𝔖`**;
which are present = the doctrine (§4). **No silent flags**: a law is a cell, not a boolean. **[GROUNDED
`[alifib]` — `attach…along` glues structural cells; `[hk-book]` molecules.]**

### 6.2 Enriched equality (the `+`, with the truncation dial)

Every `≈`-judgment carries a **proof term** `p` (the Hom-cell); the GRADING is a single element `g = (σ,v)`
of the group `G×Q`, written multiplicatively with identity `1 = (+1, 0)`. (`μ` is the rule
substitution holes→wires, distinct from the sign `σ`, §2.0.)

> **Scope — this subsection is the ABELIAN-grading fragment `G×Q ∈ Ab`** (the shipped `ℤ/2 × ℤ`).
> `(inv)`/`(trans)` below hold in *any* group (the labels telescope: `λ(a)λ(c)⁻¹ = (λ(a)λ(b)⁻¹)(λ(b)λ(c)⁻¹)`),
> but `(cong)` folds two independent factor-gradings into one "global scalar" `g·g'`, which is well-defined
> only when `G×Q` commutes. The non-abelian cases — `G = Braid` (OUT tier, §4) and a multi-colour value group
> `Q = ⁎_c (ℚ/2ℤ)` (`⟶ _valuegroup.FreeProductPhase`, a RED-tier ZX residue) — do **not** ride this fragment;
> they use the general groupoid of §3.4 (one label in a possibly-non-commutative group, `(cong)` needing the
> interchange law), carried by `ValuedUF`, not the fast abelian `IntUF`. The shipped ZX stays in the fragment
> by restricting to the per-σ-sector abelian phase (`PhaseCodec`).

```
(refl)   ─────────────────────           (inv)  Γ ⊢ p : a ≈[g] b            (g = (σ,v) ∈ G×Q)
         Γ ⊢ refl_a : a ≈[1] a                  ─────────────────────────
                                                Γ ⊢ p⁻¹ : b ≈[g⁻¹] a        (g⁻¹ = (σ⁻¹, v⁻¹))

(trans)  Γ ⊢ p : a ≈[g] b   Γ ⊢ q : b ≈[g'] c    (cong-;) Γ⊢p:a≈[g]a'  Γ⊢q:b≈[g']b'
         ─────────────────────────────────────            ─────────────────────────────────
         Γ ⊢ p;q : a ≈[g·g'] c                            Γ⊢ cong(p,q): a;b ≈[g·g'] a';b'   (similarly cong-⊗)

(rule)   r:(L←K→R) ∈ Γ  μ a match   (idem^{h=−1})  Γ ⊢ p : a ≈[g] b   Γ ⊢ q : a ≈[g] b
         ─────────────────────────────────────    ───────────────────────────────────────────────────
         Γ ⊢ apply(r,μ) : μ*L ≈[1] μ*R                          Γ ⊢ p ≡ q   (witnesses identified)

(cong-fd)  c₁ = f(a⃗; b⃗) ∈ Γ    c₂ = f(a⃗'; b⃗') ∈ Γ    a[i] ≈ a'[π(i)]  (leg-wise, π ∈ G_wire(f))
           ─────────────────────────────────────────────────────────────────────────────────────
           Γ ⊢ b[j] ≈[1] b'[j]   (∀ j ≤ m)  —  the (I1) functional-dependency congruence,
                                                witnessed by leg_perm = π  (REBUILD §10, opcode CONGRUENCE)
           [per-leg output merging for m ≥ 2 is sound only in cartesian doctrines — Status issue 1]
```

- **Witnesses are first-class.** Each `≈`-judgment carries a proof term `p` — the Hom-cell of §6.3, built by
  the live certificate opcodes {`refl`, `trans` (`p;q`), `apply` (a rule firing), `cong`, `definition` (an
  absorbed canonizer law)} = the shipped `ProofOp` {REFL, TRANS, APPLY, CONGRUENCE, DEFINITION}
  (`⟶ core/proof.py`), with `(inv)` realised as the orientation/`direction` bit on a step, not a separate
  opcode. The GRADING `(σ,v)` is **not** the witness: two distinct witnesses can share a grading, and that is
  exactly what `(idem)` collapses. A bare-judgment calculus (no `p`) cannot even state the truncation dial.
- **`(inv)`** inverts the WHOLE grading (`g ↦ g⁻¹ = (σ⁻¹, v⁻¹)`), so `≈` is a **groupoid enriched in `G×Q`**:
  every recorded edge is invertible, exactly as the union-find requires — `canon` folds `(σ,v)` and re-bases on
  flip (`⟶ core/_uf._union_with_composed_sign` NEGATES the edge value; `_valuegroup.AdditiveInt.inverse = −`,
  `Sign.inverse = id`). For the shipped `ℤ/2×ℤ`, `σ⁻¹=σ` and `v⁻¹=−v` — so inverting `σ` alone would drop
  the `v`-inversion and be unsound for any non-zero-phase or non-abelian `G`. Its
  grounding is Zucker's group/category-labelled UF (§3.4), **not** TTT — TTT grounds the *directed* `⤳` (§6.3),
  which has *no* `(inv)`. The two relations are one object: **`≈` is the `(inv)`+`(trans)`+`(cong)` groupoid
  closure of the generating `⤳`-steps**; forgetting orientation (ignore `σ`) gives symmetric `=`, keeping it
  would give `≲` (intended; Status issue 2). On discrete/Set (Cartesian, coarity-1) data `⤳` and `≈`
  coincide — the hashcons case (§6.4, §9.3).
- **`(rule)`** asserts the **identity** grading `≈[1]`: firing relates the two sides at the SAME enrichment;
  colour and phase live in the endpoints' `canon`, composed by the canonizer (spider fusion adds `v` in `Q`,
  §10), **never on the rewrite edge** (`⟶ core/proof.record_apply` defaults `(σ,v)=(0,0)`; `_ematch.py`
  fires `assert_eq` at the identity). A phase-on-the-edge grading `≈[+1, v_r]` is rejected by the one-object
  thesis (§3.5) and not implemented.
- **Two congruences, and which one the engine actually runs.** `(cong-;)`/`(cong-⊗)` are congruence of the
  **term-formers** `;`/`⊗` (combine two proven equalities under composition/tensor); they use the same `g·g'`
  as `(trans)`, and — per the scope box — that global-scalar combination is the abelian fragment (`G=Braid`
  rides `G` differently via the interchange law). A *non-identity* such grading is meaningful only for the
  **σ-coordinate** (a colour/orientation flip is a genuine involutive functor that composes); the
  **v-coordinate is local** (a per-spider phase), so it never carries a non-identity `(cong)` grading —
  v-differences appear only in the endpoints' `canon` (spider fusion, `α+β`), never on a cong edge. **The
  congruence the engine actually runs is `(cong-fd)`** — the functional-dependency closure `f(x⃗)≈f(y⃗)` from
  `x⃗≈y⃗` (the `(cong-fd)` rule above) — realised by REBUILD/(I1) (§10): it asserts the **identity**
  output-merge and replays the recorded `leg_perm = π` witness (`⟶ proof.record_congruence`, opcode
  CONGRUENCE, re-checked by `check_congruence`). `(cong-;)`/`(cong-⊗)` are rarely the operative step;
  `(cong-fd)` is the one the loop closes under every round.
- **`(idem^{h=−1})`** is the **truncation dial**. With `h = −1` it is _active_: any two witnesses `p,q` of the
  same equality are identified (`p ≡ q` — propositional truncation `‖Hom(a,b)‖₋₁`, i.e. `f+f=f`; `≡` is the
  meta-level identity of proof _terms_, distinct from the object `=`, which is symmetric `≈`) and the
  witnesses are forgotten — **equality saturation**. With `h ≥ 0` it is _removed_: parallel witnesses are kept
  distinct — **proof-producing congruence closure** (the trace). **[CONJECTURE C2 = the truncation theorem,
  §7.]**

### 6.3 Directed rewriting and the step-as-Hom-cell

```
(step)   r: L ←l K →r R ∈ Γ    Γ⊢_E μ: L→d  (legal — open, below)    C = pushout-complement of (K→L→d)
         ──────────────────────────────────────────────────────────────────────────────────────
         Γ ⊢ d ⤳ d'   (d' = pushout of C ←K→ R)    apply(r,μ) : μ*L ⤳ μ*R   recorded at grade ℓ+1
```

**This is the heart — and it is a double pushout, not a substitution.** One firing builds the two DPOI
pushout squares `[bonchi-i; bonchi-iii]`:

```
        L  ←l──  K  ──r→  R
        │        │        │
       μ│        │        │        first the PUSHOUT COMPLEMENT C (deletes μ(L∖K)),
        ▼        ▼        ▼        then the PUSHOUT of C ←K→ R (glues in R along K).
        d  ←───  C  ───→  d'
```

The interface is **preserved** — holding it fixed across the step is the "with Interfaces" of DPOI; a
plain DPO that fixes no interface is the degenerate, less-decidable case `[bonchi-iii]`. The
substitution `d[μ*R/μ*L]` names this same object — the book's `U[W/ı(V)] = ∂⁺(U ∪ (V⇒W))`
`[hk-book, layerings.tex:284]` specifies exactly this complement-then-pushout in an adhesive category of
diagrams (`μ` = the hole substitution of §2.0; the older `σ*` of §8 is the same partial map).

**Existence/uniqueness of the complement IS the well-formedness side-condition.** A left-linear rule (`l` mono)
⇒ `C` unique up to iso, so the match determines `d'` `[bonchi-iii; baldan-left-linear]`; in the SMC tier the
required **boundary complements** are likewise unique when they exist `[bonchi-ii, Prop 31]`. Non-left-linear
`l` (Frobenius wire-merge) ⇒ `C` may be non-unique — intentional `[bonchi-i]`. EGGs are **M-adhesive**
`[eggs-adhesive]`, so these pushouts and complements are well-behaved there; that *this* carrier (labelled UF +
hashcons + (n,m)-cell store) is M-adhesive is **not proved**.

**Open problem — the legal-match judgment `Γ ⊢_E μ : L→d` is not yet formalised** (no formation rules; the
`(step)` premise above is prose). Its intended content is the **Bonchi I vs II split (§4)**: Frobenius/RED:
**full DPOI**, no convexity needed `[bonchi-i]`. Bare SMC/AMBER: plain DPOI is UNSOUND — the match must be a
**convex mono match** and `C` a **boundary complement** (inputs glue only to outputs), keeping the result
monogamous acyclic; this is **convex DPOI**, sound and complete for string diagrams
`[bonchi-ii, Def 30/33, Thm 35]`. **Left-connected** rules (left-linear with a strongly connected LHS,
`[bonchi-ii, Def 37]`) make every match convex `[bonchi-ii, Thm 38; bonchi-iii, Thm 5.3]`.

**As shipped** (`core/_convex.py::needs_convex_for_rule`): the runtime `is_convex` filter is gated per rule.
At AMBER it runs only for a rule whose LHS is not strongly connected (the walk-level check covers strong
connectivity, not left-linearity). At RED/OUT it runs for every rule — conservative, since Bonchi I needs no
convexity under Frobenius, so it can reject legal matches (incompleteness, not unsoundness). SAFE never runs it.
`is_convex` works on the e-graph's data-flow graph at e-class granularity — a conservative approximation of
convexity in one represented diagram.

**Additive vs destructive = whether you take the complement.** Destructive: the full double pushout — `C`
deletes `μ(L∖K)`, one current term (Knuth–Bendix `[schifferer-2026-augmenting-knuth-bendix]`). Additive
eqsat: SKIP the delete — keep `μ(L∖K)` live, pushout `R`, **merge the boundaries along `K`** (`assert_eq`).
In the shipped engine that merge is a plain UF union of output classes. `[e-hyp]`'s EDPOI — firing `d ↦ d + R`
inside a ⊥ e-box with distinct consistency classes, sound and complete for enriched-morphism equality — is the
reference semantics; its ⊥ e-box is **not shipped** (§3.5), and the two agree only on the cartesian/coarity-1
fragment. So additive-vs-destructive is not a flag but the DPO **left-leg**: keep `C` or discard it
`[zhang-2025-destructive-egraph-rewrites]`.

`apply(r,μ) : μ*L ⤳ μ*R` recorded one grade up is _identical_ to alifib's `MatchResult.step` (pushout-gluing
the rule's (n+1)-generator at the match; `δ⁻ₙ = μ*L`, `δ⁺ₙ = μ*R`) `[alifib, matching.rs:475,537]`; the
**trace/proof** is the n-fold pasting of steps `[alifib, engine.rs:790]`. So **rule, proof step, and execution
trace are literally one object — the Hom-arrow at grade ℓ+1**; the directed `⤳` here is the *generator* of
which the symmetric `≈` of §6.2 is the `(inv)`/`(trans)`/`(cong)` groupoid closure. TTT's Hom (no symmetry
rule) grounds **this** `⤳`, not the groupoid `≈`. **[GROUNDED: the step-as-cell reading `[alifib]`+`[hk-book]`;
DPOI `[bonchi-i; bonchi-ii; bonchi-iii]`; directedness `[ttt]`. In the shipped engine the `⤳` steps survive
only in proof certificates and destructive mode — Status issue 2.]**

### 6.4 The Hom-elimination (directed induction) — the type-theoretic backbone

TTT `[ttt]` gives the _formation_ of the directed arrow `Hom_A(a,b)` with `a:Aᵒᵖ, b:A` (variance = the source
in the opposite category, interp. `⟦Hom_A⟧(γ,x,y) = hom_{A(γ)}(x,y)` via the opposite functor, `[ttt,
src/main.tex:345]`; Hom-Intro `[ttt, src/main.tex:807]`) — inhabited by the morphisms `a→b`, _with no
symmetry rule_ (so a type is a category, not a groupoid; TTT is a theory of "non-symmetric directed equality",
`[ttt, src/main.tex:122]`). The novelty is the **twist** (`twist(Hom_A) = A^→`, the arrow category = the
directed path object, `[ttt, src/main.tex:869]`) which licenses a **Hom-elimination** rule — the directed
analogue of HoTT's `J`/path-induction — whose computation reduces on `refl_a`, and which "is essentially a
generalization of the Yoneda lemma" `[ttt, src/main.tex:1213]` (Yoneda `[ttt, src/main.tex:1158]`).
**[GROUNDED `[ttt]`.]** Substance for the engine: to prove a property of an arbitrary arrow `f : a ⤳ b` it
suffices to prove it for `refl_a` and transport along `f`; this is the **type-theoretic backdrop for
transport-along-a-rewrite** (REBUILD): a property stable under `refl` and composition holds of every derived
equality. (Congruence closure itself needs only `(refl)`+`(cong-fd)`+`(trans)`, *not* the full strength of
Hom-elimination — the engine exploits only the induction principle's computational content, not directed
induction as a primitive; the `≈`/`⤳` split, not `J`, is what it runs.) And on **discrete/Set types** the category model validates `A^ᵒᵖ ≡ A` and makes
`Hom_A(a,b)` discrete (`[ttt, src/main.tex:942]`), so `Hom` degenerates to symmetric `Id` there — **the
directed `≲` degenerates to e-graph `=` precisely on discrete/Cartesian (coarity-1) data, the hashcons case**
(§9.3). _(The exact glyph form of Hom-elim is the directed `J` of the TTT appendix, `[ttt,
src/main.tex:900]`; we use only its computational content above. Citation line-anchors are to the TTT LaTeX
source `references/papers/twisted-type-theory/src/main.tex`, fetched by `scripts/fetch_references.py`; its
results are named, not numbered.)_

### 6.5 Fresh RHS holes = abstraction-introduction = _cut_; meta-saturation = cut-elimination **[VERIFIED chase=proof-search `[lyon-chase]`; the cut identification is a reasoned analogy, hedged]**

A rule `r : L ⤳ R` at grade ℓ+1 normally has `vars(R) ⊆ vars(L)`: the right-hand side mentions only holes
already bound on the left. **Relax this** — _allow `R` to carry fresh ℓ-holes not in `L`_. Intuitively, **the
right-hand side now introduces a new bound name one layer down — a fresh λ-abstraction / a fresh wire/object
that did not exist before.** What is this, precisely?

**It is a tuple-generating dependency (an existential rule), and firing it is a chase step `[VERIFIED, lyon-chase]`.**
A fresh RHS hole `?z` is exactly the `∃z̄` of an existential rule `β(x̄,ȳ) → ∃z̄. α(ȳ,z̄)`; firing the rule is
the chase trigger `trig(I) = I ∪ α(σȳ, z̄)` with `z̄` fresh `[lyon-chase, §Method]`, and — read bottom-up — this is
the sequent rule `s(ρ)` whose side-condition "`z̄` fresh" _is_ the freshness of the hole `[lyon-chase, Thm 5/8]`.
So **the relaxation = upgrading the rule language from egd-only (merges) to egd+tgd (merges + fresh
introductions); the dynamics becomes the chase = bottom-up proof-search.** The cut-free fragment is exactly
`vars(R)⊆vars(L)` (variable-preserving, no fresh introduction); allowing fresh holes is leaving it.

**The cut reading.** Lyon proves the chase = proof-_search_, and explicitly leaves cut-elimination as a
_different_ correspondence `[lyon-chase, Open questions]`; so we do **not** claim "a chase step is
cut-elimination." The claim is about the _lifecycle of the fresh object_:

- **Introducing** a fresh `?z` and **later consuming** it by another rule is the analogue of **cut**: the
  sequent cut `Γ⊢A   A,Δ⊢B ⟹ Γ,Δ⊢B` introduces an intermediate `A` (a lemma / a β-redex / an abstraction)
  and then uses it. A fresh RHS hole is that intermediate; it makes the presentation **non-analytic** (it
  loses the subformula property — the RHS contains material not in the LHS).
- **Cut-elimination = grounding + meta-saturation.** The _restricted_ chase only mints `?z` when no existing
  term already satisfies the head `[lyon-chase, Def 6]`; when an existing e-class _does_ satisfy it, the fresh
  introduction is replaced by the present witness — the intermediate is removed, restoring analyticity. That
  replacement, iterated by meta-saturation (§10.4), is the **cut-elimination/normalisation** procedure: it
  terminates iff the doctrine is weakly-term-acyclic / convergent, exactly as cut-elimination terminates on
  the analytic fragment. The _destructive-confluent_ realisation of "computation = cut-elimination" is
  Lafont's interaction nets `[lafont]` (annihilation removes the introduced cell); our additive engine keeps
  both the cut and its elimination as cells (the trace), and `extraction` reads off the **cut-free
  certificate** (§14.1). **[CONJECTURE — the introduce-then-ground = cut/cut-elim identification is our
  analogy; the chase-step = proof-search half is `[VERIFIED, lyon-chase]`; the computation-as-cut-elimination
  realisation is `[lafont]`.]**

**Why the relaxation "opens horizons."** Fresh RHS holes are what let the calculus express **λ-abstraction
and binder-introducing rules** (β-expansion, `let`-introduction, lemma-introduction), i.e. the genuinely
_creative_ steps of computation; without them the engine is a (terminating, analytic) congruence-closure
machine, with them it is **Turing-complete** (the cut/abstraction power, §4.1) at the price of
semi-decidability — bounded back to a decidable fragment by weak-term-acyclicity, fuel, or a convergent
doctrine. This is one dial — _admit cut or not_ — and it is the `iface`-on-RHS bit of the rule cell, nothing
more. (Binders specifically use the `parent`/`Sym` machinery of §14; this subsection is about the _logical_
content of allowing them.)

---

## 7. The truncation theorem (the central new claim)

> **[CONJECTURE C2 — Truncation.]** Let `Hom_ℓ(L,R)` be the (proof-relevant) type of grade-`ℓ` rewrite
> witnesses from `L` to `R`. Activating idempotence of the join (`f + f = f`, rule `(idem^h)` with `h=−1`)
> is exactly **propositional (−1-)truncation** of `Hom_ℓ(L,R)` — collapsing all parallel witnesses to a
> single inhabitant. Therefore:
> _classic equality saturation = the (−1)-truncated theory (keep that L,R are equal, forget how);_
> _proof-producing congruence closure / alifib traces = the untruncated theory (keep the witness cell)._
> The h-level of the Hom is the single dial between the two computational regimes.

**Proof sketch.** Three facts line up. **(i)** A proof-relevant Hom is a _set/category_ with
possibly-many parallel morphisms `[ttt, §2]`. **(ii)** In the e-hypergraph model, the join `+` has
**idempotence (and associativity) as _explicit rewrite rules_, only commutativity being free** `[e-hyp,
"Associativity/idempotence of + via rewrite, not quotient"]` — so "turn `+` idempotent" is _literally
including the rewrite `f+f ⤳ f`_, which identifies any two parallel witnesses `p,q : L⤳R` (same boundary) and
quotients `Hom(L,R) ↠ ‖Hom(L,R)‖₋₁` (propositional truncation). **(iii)** Coherent-presentation theory makes
the kept structure precise: _equivalence proofs are exactly coherent rewrite paths_ (`P∼(x,y) ≃ (ιx=ιy)`,
`[coherent-tietze, Thm 5]`), and a presentation is **coherent iff its set-truncation collapses to its
prop-truncation** (`‖P̄‖₀ = ‖UP‖₋₁`, `[coherent-tietze, §1.1]`) — i.e. coherence _is_ a statement about the
truncation level agreeing. Putting (i)–(iii) together: activating `(idem^h=−1)` is the propositional
truncation of the Hom; the witnesses it forgets are exactly the coherent rewrite paths / Squier homotopy
basis `[guiraud]` that egg's `explain` reconstructs and alifib's trace keeps. So the two engine modes are the
(−1)-truncated and untruncated theories of one calculus. ∎(sketch) **[CONJECTURE C2: the _identification_
"idempotent `+` = (−1)-truncation of Hom" is our synthesis on top of (i)–(iii); (ii) and (iii) are
`[VERIFIED]` in the cited sources, (i) is `[GROUNDED]`.]**

**Consequences.**

- _If you turn idempotence ON_ you get e-graph behaviour: minimal memory, optimization-by-extraction, no
  proof — and you may still recover _a_ proof post-hoc by spanning-tree `explain` (egg) at extra cost.
- _If you turn it OFF_ you get Hadzihasanovic behaviour: the trace is the (n+1)-diagram, checkable by a
  kernel in principle (the shipped Lean export is a placeholder — Status issue 6),
  and **units must be controlled** (else infinitely many parallel witnesses — the non-termination alifib
  forbids by dropping units; we instead bound by fuel/quantale, §12). **[CONJECTURE C2b: the "forbid units"
  of alifib and the "fuel" of eqsat are the two ways to keep an untruncated Hom finite.]**

> **How the kept proof is CHECKED — a store-free replay (intuition).** An untruncated witness is a
> `certificate` (§14.1): a small DAG over the FIVE live opcodes {`REFL`, `TRANS`, `APPLY`, `CONGRUENCE`,
> `DEFINITION`} (the reserved `INJECTIVE`/`ABSURD`/`CASES` are rejected by `verify`), each node carrying its
> enriched grading `(σ ∈ G, v ∈ Q_uf)`. The SPEC of checking is one **fold**: walk the DAG from the endpoints,
> `compose` the `σ`'s in `G` and the `v`'s in `Q_uf` step by step (a `CONGRUENCE` node also folds its children
> and replays the `leg_perm` to pair legs), and accept iff the accumulated `(σ,v)` matches the claimed relation
> `lhs ≈[σ,v] rhs` — the SAME `compose`/`inverse` arithmetic as `(trans)`/`(inv)` (§6.2) and `canon` (§3.5).
> The shipped `verify_proof` (`⟶ core/proof.py`) enforces the store-free SOUND SUBSET of this fold: endpoints
> chain along `TRANS`, `REFL`/leaves are identity-graded or carry a justifying label (the silent-hole check),
> and `CONGRUENCE` recurses (nullary congruence store-checked); the full accumulate-and-compare is the spec it
> is completed to. **Completing it is gated on proof-edge labelling, not on verifier code:** today every
> recording site (`record_apply`/`record_congruence`/`record_canonizer`) passes the identity `(0,0)` — phase
> and colour live in the endpoints' `canon`, not on edges (the `(rule) ≈[1]` design, §6.2) — so a fold over
> the stored labels would currently be **vacuous** (`0 = 0` everywhere). The fold acquires teeth only once
> edges carry their real `(σ,v)`, which is not implemented; until then the sound subset above is the
> checker, and the store-free certificate check is complete only for the trivial enrichment. The checker
> touches **only the certificate**, never the e-graph that produced it — `verify_proof` is **store-free**
> (`⟶ proof.py`), so a proof travels and re-checks on its own, as a De Bruijn / LCF kernel wants
> (`[wang-completeness]`); the Lean gate that would supply such an independent kernel is a placeholder
> (Status issue 6). This is
> the same `compose`/`inverse` arithmetic the union-find already runs (§3.5) — checking a proof and canon-ing
> a wire are the _one_ group fold, read on two different carriers (the certificate vs. the pointer array).
> The `CONGRUENCE` leaves are additionally re-checkable against the store, independently of the verdict:
> `carrier_matcher.make_congruence_checker` → `check_congruence` re-derives
> each congruence as a **checked witness** — same op, canon-`src` under the operator's `G_wire`, and the
> **phase/value guard** (a cocommutative-spider congruence requires equal `v`; `Z(0,1,α) ≢ Z(0,1,β)`) —
> never as a trusted definition leaf.

---

## 8. Composites, substitution, and the connectivity calculus (the book, made operational)

### 8.1 Composite = pasting = pushout **[VERIFIED `[hk-book, molecules.tex:98]`]**

`U #ₖ V` is the pushout of `U` and `V` along an iso `φ : ∂⁺ₖU ≅ ∂⁻ₖV` (glue output-k-boundary of `U` to
input-k-boundary of `V`); boundaries `∂⁻ₖ(U#ₖV)=∂⁻ₖU`, `∂⁺ₖ(U#ₖV)=∂⁺ₖV`. n-fold composites are organised by
**layerings** (`U ≅ U⁽¹⁾#ₖ…#ₖU⁽ᵐ⁾`, one maximal >k-cell per layer), enabling **induction on layering
dimension** — the book's master method `[hk-book, layerings.tex:460,615]`. The whole iso-class category of
molecules `Mol(P)` is a strict ω-category with `[U]#ₖ[V]=[U#ₖV]` `[hk-book, omegacats.tex:419]`; a _diagram_
is a strict functor `Mol(P)→X` determined by a labelling `[hk-book, omegacats.tex:787]`.

### 8.2 Substitution = glue the rewrite cell at a match, take ∂⁺ **[VERIFIED `[hk-book, layerings.tex:284]`]**

For a match `ı : V ↪ U` and a rule `V ⇒ W`, `U[W/ı(V)] := ∂⁺(U ∪ (V⇒W))` = the pushout of
`U∖int(ı(V)) ← ∂V ≅ ∂W → W` ("cut the matched interior, glue in `W` along the shared boundary"). **As a
specification this is the DPOI double pushout of §6.3** — interface `K` = the shared boundary = our holes:
`∂⁺(U ∪ (V⇒W))` is the pushout-complement-then-pushout of `L ←K→ R` over `d ←C→ d'`, unique when the rule is
left-linear (else non-unique, à la Frobenius) `[bonchi-iii; bonchi-ii, Prop 31]`, well-defined in an M-adhesive
setting `[eggs-adhesive]` (proved there for EGGs, not for this carrier). The additive engine computes no
pushout complement and deletes nothing — it realises only the pushout half. Maps act on diagrams by
pushforward `Mol(p)` (pseudomonic, so the shape is reconstructible) `[hk-book, maps.tex:759,800]`; in
implementation terms substitution is **partial-map application** `[alifib, partial_map.rs:276]` =
reindexing `σ*`.

### 8.3 Legality of a composite = generalised pasting (the connectivity calculus) **[VERIFIED `[hk-book, constructions.tex:40,60]`]**

Gluing along a _portion_ of boundaries is a **generalised pasting** `U #ᵏ V`; it produces a molecule under a
submolecule criterion, and it is **not an operation**: _"one needs the entire span `U∩V ↪ U,V`
to specify it"_ `[hk-book, constructions.tex:60]`. **This span is exactly the DPOI span `K↪L, K↪G`.** So
"which composites are legal" = generalised pasting = the matcher's convexity condition; in the low-dimensional
regime the legal matches are precisely the **convex (`path-induced`) `Flow₂`-subgraphs** `[hk-book, acyclic.tex:1788]`,
a polynomial check. In the engine this is **Axis-2** (§11): the `is_convex(W(μ), store)` filter, gated **per
rule** by `needs_convex_for_rule(E, rule)` — at RED/OUT for every rule (conservative, §6.3), at AMBER only for
rules whose LHS is not strongly connected (`[bonchi-ii, Def 37/Thm 38]` make it vacuous for the rest), never at
SAFE. The tier-only `needs_convex_filter(E)` remains for callers without a rule in hand. **The connectivity
calculus is therefore not flags but the generalised-pasting span + convexity, read off the doctrine `P★` and
gated by its tier and the rule's connectivity.** **[GROUNDED.]**

### 8.4 The directed tensor (Gray product) for the braided/Gray tier **[VERIFIED `[hk-book, constructions.tex:333]`]**

`P⊗Q` carries the orientation `∂ᵅ(x,y) = ∂ᵅx×{y} + {x}×∂^{(−)^{dim x}α}y`; the sign `(−)^{dim x}` makes it
**non-symmetric** — the home of braided/Gray structure (where `σ²≠1`, the OUT tier). The cartesian/funny
tensor is its orientation-forgetful shadow. Relevant when we represent braided diagrams (we _represent_ but
decline completeness, §11).

---

## 9. Soundness — topological, when we can get it; and the faithfulness boundary

### 9.1 Topological soundness (inherit it when oriented-thin) **[VERIFIED `[hk-book, geometric.tex:680]`]**

For a **regular directed complex** `P` (locally an atom), the realisation `|Δ[P]|` is a **regular CW complex
whose generating n-cells are exactly the n-elements of `P`** — each generator `x` is one closed n-ball
`|Δ[↓x]|`, glued along its boundary sphere (needs regular + **round** + **PL**). This is the precise sense in
which _the combinatorics never drifts from the geometry_: a diagram **is** a homotopy, a rewrite **is** a
cellular map. **This would apply to the part of the store that is a regular directed complex** — i.e.
oriented-thin + round generators; the shipped store maintains neither property (§3.3, §13 step 5).
**[GROUNDED. Action: maintain roundness of generators at intern time (§13).]**

### 9.2 The chain/columnar faithfulness boundary (Steiner) **[VERIFIED `[hk-book, steiner.tex:619,639]`]**

Our `(grade, src, tgt, sign)` is an **augmented directed chain complex** (chain complex + a _direction_ = the
positive cone, our sign). Steiner's theorem: the functor `ν` from directed chain complexes to ω-categories is
**full & faithful on Steiner complexes**, and `dfreeab(P)` is a Steiner complex with `Mol(P) ≅ ν(dfreeab(P))`
**iff `P` is dimension-wise acyclic** — _beyond acyclic the chain reading is a degenerate quotient that loses
information._ **Therefore the columnar/signed-incidence reading is faithful exactly on the dimension-wise
acyclic (SAFE/AMBER) tier** (§4). Braided (3D)/Frobenius (cycles) are non-acyclic: we represent them but the
flat chain reading is lossy, so we keep the full directed complex there and **never claim `saturated_complete`**
(the OUT/RED policy). **[GROUNDED — this is the precise statement of "does the columnar model cover string
diagrams": yes on SAFE/AMBER, no on RED/OUT, and that is the complexity correspondence, not a bug.]**

### 9.3 Adequacy of the dynamics **[CONJECTURE C3; GROUNDED `[suciu]`]**

The saturation dynamic (§10) is intended to be **sound** (every derived `≈` provable in the calculus §6): each
WRITE records a `(rule)`/`(cong)` instance; REBUILD records `(cong)`/`(trans)`. Soundness is established only
on the cartesian/coarity-1 fragment (Status issue 1). It is conjectured **complete** for the SAFE fragment by
the eqsat-completeness/chase results `[suciu]`, `[wang-completeness]` (the lfp is the free model = all and
only the provable equalities), provided REBUILD's canonizer is _sound for the doctrine_ (hashcons iff
Cartesian; convex-DPOI for SMC; budget for RED/OUT); with guards and canonizers on this is unproved (Status
issue 5). **The per-doctrine soundness obligation is
one lemma per fibre of `P★`** — but stated as "the canonizer enacts only admissible structural laws," not as
an opaque flag.

---

## 10. The dynamics: least-fixpoint saturation, enrichment-parametric

### 10.1 The loop (READ / WRITE / REBUILD) **[DEF; GROUNDED `[suciu]`]**

```
def saturate(store, theory T, enrichment E, fuel):
    repeat until fixpoint or fuel exhausted:
        # READ — one interpreted conjunctive-query matcher over the theory (§11); the
        # int64 mask selects which rules fire this call (scheduling = mask reweighting, §12)
        matches = []
        for (r, μ) in TheoryMatcher(T).run(store, mask):   # backtracking CQ join on the canon root
            if label_sound(μ, r, E) and (not needs_convex_for_rule(E, r)
                                         or is_convex(W(μ), store)):  # Axis 1 + Axis 2 (§11)
                matches.append((r, μ))
        # WRITE — apply every match additively (record the step as a Hom-cell)
        for (r, μ) in matches:
            L, R = μ*r.lhs, μ*r.rhs
            intern(store, R)                               # add RHS (fresh holes -> fresh ids: the tgd case)
            assert_eq(store.uf, out(L), out(R),
                      sign = 1, value = 1)                 # the + edge asserts the IDENTITY relation:
                                                           # colour/phase live in the endpoints' canon,
                                                           # composed by the canonizer (§10.4), NOT here
            if E.h >= 0:  record_step(store, L, R)         # PROOF: keep the (n+1) witness (truncation off)
        # REBUILD — close under congruence (the canonizer)
        rebuild(store.uf, doctrine)                        # proof-producing (h>=0) or quotient (h=-1)
    return store
```

- **WRITE is additive** (never delete): keep `L`, add `R`, join them by a **UF union of their output
  classes** (the shipped realisation; no ⊥-row). Tiurin's EDPOI — a **⊥-labelled hierarchical edge** whose
  children are the two carriers placed in **distinct consistency classes** `☺`, a rewrite being a DPOI step on
  extended cospans `L ← i+j → R` with a **convex, down-closed** match, sound _and complete_ for
  enriched-morphism equality (`f=g ⟺ ⟦f⟧ ⇛* ⟦g⟧`) `[e-hyp, §4–6]` — is the reference semantics; its ⊥ e-box
  is RESERVED, **not shipped**, and the UF union matches it only on the cartesian/coarity-1 fragment (§3.5).
  _Destructive_ DPO = additive + a pushout-complement delete
  — an orthogonal sub-mode (a GC, semantically unobservable up to `=`), used only when a doctrine wants
  reduction rather than saturation. **The structural laws of `+` (assoc, idempotence) are themselves rewrite
  rules in this model — only commutativity is free `[e-hyp]`** — which is exactly why the truncation dial
  (§7) is "include/exclude the `f+f⤳f` rule," not a metalevel hack.
- **`assert_eq` carries `(sign, value)`, but a firing passes the IDENTITY.** The op _can_ carry a non-identity
  `(σ,v)` — and does at lowering (a Hadamard edge, `sign=1`) and where the canonizer chooses a twist — but a
  rule firing relates its two sides at the same enrichment, so it asserts `(1,1)`; recording the step (when
  `h≥0`) in the proof forest is the trace. _One WRITE, all behaviours by `E`._
- A rule whose RHS has **fresh holes** (`vars(R) ⊄ vars(L)`) is a **tgd** (insert fresh ids); one that only
  merges is an **egd**. Termination of the tgd case = the **chase weak-acyclicity** condition `[suciu]`,
  `[fast-left-kan-chase]` = the doctrine tier (§11). **[GROUNDED.]**

### 10.2 The fixpoint **[VERIFIED `[suciu]`]**

Suciu et al. make this exact. WRITE+REBUILD is the **immediate-consequence operator `ICO_R = CC ∘ T_R`**
(`T_R` = fire all rules / insert RHS; `CC` = congruence-closure rebuild), which is **monotone and
inflationary** on the order of stores (you only add cells/merges). Saturation is its **least fixpoint**
`EqSat(R,G) = ⊔_{i≥0} ICO_R^{i}(G)`, which always exists (even when iteration never stabilises — an infinite
store) and equals the procedural loop when finite `[suciu, §3]`. By the **universal-model theorem
`[suciu, Thm 9]`**, `EqSat(R,G)` is the unique model of `(G,R)` up to e-graph homomorphism and represents
**exactly** the identities `R` implies over `G` — i.e. it is the **free model = the chase = a left Kan
extension** `[suciu, §4]`, `[fast-left-kan-chase]`, `[lyon-chase]`. For the engine, the intended reading is
`equiv(a,b)` ⟺ `canon(a)=canon(b)` in the lfp; this is unproved once guards and canonizers are on (Status
issue 5). The TGD/EGD split is the engine's tgd/egd split: a rule with fresh-hole RHS is a **TGD** `λ→∃z.ρ`
(insert fresh ids), a pure merge is an **EGD** `λ→x_i=x_j`; `EqSat` terminates iff some EGD-fair chase
sequence does `[suciu, Thm 17]`. **[VERIFIED for Suciu's model; the engine-level reading is conjectural.]**

### 10.3 Substitution / instantiation as a functor

`σ*` (instantiate a rule at a match) is **partial-map application** = a functor of polygraphs `[alifib]`,
`[hk-book, maps.tex:759]`; holes are the open ports it fills. `attach…along` (importing a structural
sub-theory) desugars to a partial map `[alifib, include.rs:303]` — _structural absorption is partial-map
gluing_, not a flag.

### 10.4 The algebraic operations of the calculus (the formulation eqsat lacks) **[DEF + GROUNDED `[suciu]`]**

Equality saturation is almost always given as _pseudocode_ (the §10.1 loop). Here is the **algebraic
formulation**: each sub-operation is an operator on `ECom_E`, the category of `E`-enriched graded directed
complexes (objects = stores `G`; morphisms = label- and enrichment-preserving maps). The point of naming the
signatures is that the loop is then a _composite of standard categorical operations_, and the three schools
can each recognise it.

Let `R` be the rule set and `L_r, R_r` the sides of rule `r`.

| op                  | algebraic signature                                 | categorical nature                                                                                       | what it computes (prose)                                                                            | eqsat               | chase / DB            | TTT / λ                 | logic                                |
| ------------------- | --------------------------------------------------- | -------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------- | ------------------- | --------------------- | ----------------------- | ------------------------------------ |
| `intern ⌜d⌝`        | `Diagram → ECom_E`                                  | coproduct injection (free extension)                                                                     | add a diagram as cells, sharing existing sub-cells via hashcons                                     | add e-node          | add a fact            | introduce a term        | assume                               |
| **READ** `match_r`  | `ECom_E → 𝒫_fin(Subst)`                             | the hom-functor `Hom_conv(L_r,−)` — a **limit** (pullback of frames on shared wires), convexity-filtered | _observe_ `G` through `L_r`: the finite set of legal substitutions `σ` (a conjunctive query, §3.5′) | e-matching          | trigger search        | unify / pattern-match   | find premises                        |
| **WRITE** `T_R`     | `ECom_E → ECom_E`, `G ↦ G ⊎ ⊕_{(r,σ)} σ*R_r`        | specified as a **colimit** (pushout per match, then the semilattice join `+`); shipped as a UF union with no pushout and no ⊥ join (Status issue 1); inflationary, monotone | fire every match, glue in each RHS, join LHS-output to RHS-output (additive, never delete)          | apply+insert        | chase trigger `s(ρ)`  | `∃`-intro / β-expand    | `s(ρ)` step `[lyon-chase]`           |
| **REBUILD** `CC`    | `ECom_E → ECom_E`, idempotent (`CC∘CC=CC`)          | a **coequalizer / reflective localization**; the unit of an idempotent monad on equality                 | merge all congruent cells until none remain (the enriched-UF closure)                               | rebuild             | merge nulls           | quotient by `Id`        | structural id.                       |
| `ICO_R`             | `ECom_E → ECom_E`, `ICO_R = CC ∘ T_R`               | a monotone inflationary **endofunctor**                                                                  | one full round: fire+insert, then re-canonicalise                                                   | one round           | one chase step+merge  | one reduction           | one search round                     |
| **lfp** `(−)^* `    | `ECom_E → ECom_E`, `G^* = ⊔_{i≥0} ICO_R^{i}(G)`     | the **least fixed point** = colimit of the ω-chain = the free `ICO`-algebra                              | saturate: run rounds to the fixpoint (the universal model `[suciu, Thm 9]`)                         | equality saturation | the chase / `Ch_∞`    | normal-form _set_       | saturated sequent                    |
| **meta-saturation** | `(−)^*` _applied to the rule cells_ `𝔖` (grade ℓ+2) | the lfp **one grade up** = reflection onto the coherent normal form                                      | rewrite the theory by its own rules to its coherent (Tietze) normal form (§4 doctrine)              | self-optimise rules | normalise the program | elaborate the signature | cut-elimination on the theory (§6.5) |
| `equiv(a,b)`        | `ECom_E → 𝔹`, `canon(a)=canon(b)` in `G^*`          | equality in the free model                                                                               | "are `a,b` provably equal under `R`?"                                                               | e-class check       | certain-answer        | judgemental `=`         | `⊢ a=b`                              |

**Reading it (prose).** `READ` is a _probe_ (a limit; it observes, it does not change `G`); `WRITE` is a
_free extension_ (a colimit; it only adds); `REBUILD` is a _quotient_ (a localization; it only identifies).
Their composite `ICO = CC∘T_R` is one round, and **saturation is literally the least fixed point of that
endofunctor** — `G^* = ⊔_i ICO^i(G)` — which `[suciu, §3, Thm 9]` proves equals the chase, the free model,
and a left Kan extension. _If you have a monotone inflationary `ICO`, you have a least fixpoint by
Kleene/Knaster–Tarski; if your `+` is idempotent the lfp is a closure operator (an idempotent monad); if your
rules are weakly-term-acyclic the lfp is reached in polynomially many rounds `[suciu, Thm 20]`._ That is the
algebraic content the pseudocode hid.

**Breaking the step into three operators opens design horizons.** Because `step = REBUILD ∘ WRITE ∘ READ`
_factors_, each factor can be varied independently — this is where new engines live:

- **READ alone** is a pure query: side-effect-free, so it **parallelises and plans** freely (Foresight's
  parallel matching; and — as a parked future optimisation — a per-shape molecule/bottom-up/WCOJ plan choice,
  §11) — you may run all rules' READs at once via the one `mask`-selected `TheoryMatcher`.
- **WRITE alone** (additive, rebuild deferred) is a **speculative free-extension**: expand many rounds, then
  prune — a "breadth-first" saturation that batches the expensive `REBUILD`.
- **REBUILD alone** is a **compaction/GC**: run it on demand to shrink the store; destructive rewriting is
  exactly `WRITE` + `REBUILD` + a reachability GC (semantically invisible up to `=`, §10.1).
- **Per-phase enrichment.** The five coordinates of `E` (§2.0) need not be the same at each factor: carry the
  **sign** only through `WRITE` (record proofs) while reading sign-blind; put the **quantale** only on `READ`
  (schedule which matches to take, §12) ; keep **truncation** as a `REBUILD`-time choice (quotient parallel
  witnesses or not). _The "one knob = the enrichment" of §2.2 refines to "one knob per factor."_
- **e-matching modulo the e-box** is precisely "a `READ` that respects `REBUILD`'s canonizer" — matching up
  to the congruence/`+` already computed — the open algorithmic frontier (§15, OPEN-D).

### 10.5 Worked example, end to end (the algebra on integer arrays) **[illustrative; checks §3, §6, §8, §10]**

We make three things concrete and check that they fit together: (a) a **theory is a grade-(ℓ+2)
presentation**; (b) the **READ/WRITE/REBUILD** operators run as integer-array operations; (c) an
**ℓ-dimensional composite** is a pasting.

**(a) A theory is a grade-(ℓ+2) presentation.** Take the commutative-monoid theory. The grade tower (type 0,
diagram 1, rule 2, theory 3) instantiates with data at `ℓ=1`:

| grade | object                                                    | example                                                                             |
| ----- | --------------------------------------------------------- | ----------------------------------------------------------------------------------- |
| 0     | wire sort                                                 | `•`                                                                                 |
| 1     | box generators (the signature `Σ`)                        | `m : 2→1` (multiply), `e : 0→1` (unit)                                              |
| 1     | diagrams (the **data**, `ℓ=1`)                            | `m(m(a,b),c)` — a value to rewrite                                                  |
| 2     | rules as 2-cells (`ℓ+1`)                                  | `assoc : m(m(x,y),z) ⤳ m(x,m(y,z))`, `comm : m(x,y) ⤳ m(y,x)`, `unitL : m(e,x) ⤳ x` |
| 3     | the **theory** `T={assoc,comm,unitL}` as a 3-cell (`ℓ+2`) | a presentation whose _cells are the grade-2 rules_                                  |

So **"a theory is a grade-(ℓ+2) presentation" is literally the statement that the rules (grade ℓ+1) are the
cells of one grade-(ℓ+2) object** — and meta-saturation (§10.4) acts _here_, rules-on-rules: saturating `T`
derives, e.g., the confluence/coherence cell relating `assoc` and `comm` (a Squier 3-cell), the
doctrine-defining content of §4. The arithmetic `ℓ=1 ⇒ rules at 2 ⇒ theory at 3` matches the tower.
(For string-diagram data `ℓ` can be higher; the relation "theory = data-grade + 2" is invariant.)

**(b) READ / WRITE / REBUILD as integer-array operations.** Represent wires as ints and `m`-cells as rows
`(edge, src=[i,j], tgt=[k])`. Start with `d = m(m(a,b),c)`; let `a=0,b=1,c=2`, interior wire `u=3` (`=m(a,b)`),
output `t=4` (`=m(u,c)`). The `CELLS` table for op `m`:

```
edge  src    tgt
 e0   [0,1]  [3]     # m(a,b)=u
 e1   [3,2]  [4]     # m(u,c)=t
```

Fire `assoc : m(m(x,y),z) ⤳ m(x,m(y,z))`.

| phase       | algebraic op                     | concretely on the arrays                                                                                                                                                                                                 | result                            |
| ----------- | -------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | --------------------------------- |
| **READ**    | `match_assoc(G)=Hom_conv(L,G)`   | conjunctive query: join `m`-rows where one row's `tgt` = another's `src[0]` → row `e1` has `src[0]=3=tgt(e0)` ⇒ `σ = {x↦0, y↦1, z↦2}`                                                                                     | one substitution `σ`              |
| **WRITE**   | `T_{assoc}(G)=G ⊎ σ*R`, then `+` | `intern` the RHS `m(x,m(y,z))`: mint fresh interior `w=5` for `m(y,z)`, output `t'=6` for `m(x,w)`; add rows `e2=([1,2],[5])`, `e3=([0,5],[6])`; then `assert_eq(t, t')` i.e. `union(4,6)` with `sign=+1` (the `+` edge) | rows `e2,e3` added; `4 ≈ 6`       |
| **REBUILD** | `CC(G)`                          | group `CELLS` by `(op, canon(src))`; `canon` via the enriched UF makes `4` and `6` one class, propagating to any cell using them; no two rows now share a canonical signature, so the closure is reached                 | congruence-closed store; `t = t'` |

After the round, `G^*` contains both parses of the product in one e-class — equality saturation, computed by
**a join (READ), a colimit (WRITE), and a coequalizer (REBUILD)**, all as integer-array operations on the
columnar store + enriched UF (§3.5), no per-node objects. The `union(4,6)` edge itself carries only the
identity label (§10.1); when `h≥0` the firing is also recorded as the proof step `assoc : t ⤳ t'` (§6.3) in
the proof forest (`core/proof.py` `ProofForest`, side tables beside the store — §14.1).

**(c) An ℓ-dimensional composite — and it exhibits _both_ pasting flavours.** The diagram `m(m(a,b),c)` is a
**composite** of the boxes `e0=m(a,b)` and `e1=m(u,c)` glued along the single wire `u`. Note `e0`'s output
0-boundary is `{u}` but `e1`'s input 0-boundary is `{u,c}` — so the gluing is along a _portion_ of `e1`'s
input. This is therefore a **generalised pasting** `e0 #⁰ e1` (gluing along part of the boundary, the span
`{u} ↪ e0,e1`, §8.3), not a full `#₀`; it is the operadic/partial composition `(m ⊗ id_c) ; m`, and it is a
molecule by the generalised-pasting lemma `[hk-book, constructions.tex:82]`. One grade up, the _proof_
`step₁ ; step₂ : t ⤳ t' ⤳ t''` (say `assoc` then `comm`) glues two **(ℓ+1)-cells** along their _entire_
shared `ℓ`-boundary — the whole intermediate diagram `t'` (`∂⁺₁ step₁ = t' = ∂⁻₁ step₂`) — so this _is_ a
**full pasting** `step₁ #₁ step₂`, exactly alifib's `assemble_proof` (§6.3). So composition at grade `ℓ`
builds data and composition at grade `ℓ+1` builds proofs/traces, via **the one pushout operator `#ₖ` (full
when the whole boundary matches, generalised when only a portion does), one grade apart** — the homoiconic
composition law (§14.1). So the partial-boundary data composite (`#⁰`, generalised) and the full-boundary
proof composite (`#₁`) are both instances of the single boundary-gluing pushout of §8.

### 10.6 Enrichment Descent via `opaquify` (proof production for absorbed steps) **[IMPLEMENTED — `functors/opaquify.py`]**

Proof production has to explain the absorbed (`*`) steps: a canonizer merged `A ≡ B` silently (spider
fusion, snake yank, `S(1,1)=id`), so the certificate says "by definition" but shows no explicit
generator firings. **Enrichment Descent** expands such a `*`-step into an explicit sub-proof.

The algorithm works on diagrams, not carriers, through discopy functors. Once a proof contains a structural
`*`-leaf, extract the `A` and `B` sub-diagrams for that step and apply a functor that turns each structural
generator into an opaque box — `opaquify` — to `A`, to `B`, and to the rules of the theory. Then saturate
`opaquify(A) ≟ opaquify(B)` under `opaquify(relevant_axioms)` in a fresh carrier. This is a proof strategy
for a smaller step (divide and conquer), and it shrinks the bag of axioms, which narrows the search. The
relevant axioms are attached statically, from the theory modules, to the enrichments and canonizers, so the
opaque (boxes) versus non-opaque (spiders, wires) sub-theory relevant to a canonizer is known in advance.
The same can be done directly in the carrier when recursing into a proof: add opaque row boxes for the
generators alongside the wires-as-spiders, select the relevant sub-axioms, and saturate only the affected
sub-graph until the structural steps are discharged.

**Why it is sound.** `opaquify` is an invertible relabeling (structural generator ⇄ opaque box) — a
functor `F_c` with a retraction `F_c⁻¹ ∘ F_c = id` on the relevant fragment. A derivation
`F_c(A) ≡ F_c(B)` from `F_c(relevant_subtheory(c))` therefore maps back under `F_c⁻¹` to `A ≡ B` from
`relevant_subtheory(c)`. The opaque box is a **functorial box** in the sense of `[e-graphs-bindings]` (an
opaque relabelled generator), not the ⊥ e-box of the nondeterministic join (not shipped, §3.5):
"de-absorbing the meta-spider into opaque generator rows" is realised by *this functor*, not by carrier
surgery. Completeness is a policy dial — too small a `relevant_subtheory` leaves the sub-goal unprovable,
and Descent then trusts the `(σ,v)` certificate (the `expandable=False` fallback).

**The seam is polymorphic (no flags).** The canonizer that absorbs a law is the authority on de-absorbing
it: `Canonizer.opaque_generators()` (its structural generators → the `opaquify` targets;
`enrichment_opaque_generators(E)` unions the rungs). The minimal explicit axiom bag —
Rossel's `egg_basket` for this `*`-step — is DISCOVERED generically as `relevant_subtheory(theory,
opaque)`: the theory's rules that mention those generators, each `opaquify`-ed (no second per-rung method,
no flag table). Read polymorphically off the rung; a multi-rung doctrine unions them.

**As implemented (`functors/opaquify.py`).** `opaquify(diagram, opaque_kinds)` rebuilds the diagram in
`symmetric`, relabelling each structural box `Spider(2,1,X)` to an opaque box `⟦Spider|2→1⟧` (invertible
by `de_opaquify_name`), keeping swaps. The `Theorem` matrix (§11 test seam) gained a **`descent="opaquify"`
config**: it re-proves `opaquify(A) ≟ opaquify(B)` under `opaquify(relevant_subtheory)` at the SYMMETRIC
base rung — a **granular** proof (explicit axiom firings, `matches > 0`) of a law that at the home rung
fused *silently*, under a *smaller* axiom bag. This is the same one algorithm used two ways: `Proof.descend`
(proof production) and a matrix config (prove-at-another-rung). Non-convergence is a **policy** fallback
(SKIP → trust the home `(σ,v)` certificate), never a soundness failure. This is the same
"what does the doctrine supply, which generators are structural" knowledge as the PROP-presentation
detection (`Supply`), read two ways — a relation that may admit a single unifying treatment.

**Lineage.** The strategy is an assembly of
`[rossel-2026-pen-paper-eqsat-lean]` `egg_basket`/guided saturation (the proof strategy + restricted
sub-theory), `[gupta-2026-e-stitch]` library learning (opaquify → rebuild a smaller graph), and
`[tiurin-2024-e-hypergraphs]` / `[tiurin-2025-e-graphs-bindings]` (Melliès **functorial boxes** as
`opaquify`'s target). The carrier-level variant draws on
`[soi-2025-incremental-equality-saturation]` **version-gated region saturation** (proven sound:
incremental matches ⊆ standard), `[thune-2026-predicate-egraphs]` (scoped sub-congruence sharing the
carrier), `[delmas-2026-semi-persistent-egraph]` `mark`/`restore`, and
`[coward-2026-rewriting-to-fixpoints]` link-but-don't-merge.

---

## 11. Matching: one interpreted conjunctive-query join + a topological filter

> **Intuition.** A match is a homomorphism from the rule's LHS pattern into the store — a **conjunctive
> query** over the columnar shards. We run one interpreted such join (readable Python/numba, no codegen),
> and guard it on the **two soundness axes**: the join itself is **label-sound** (Axis 1) and a cheap
> post-filter makes it **topologically-sound** (Axis 2).

**The live matcher (`⟶ functors/carrier_matcher/_ematch.py`; `build_matcher(carrier, theory_gid)` reads
the homoiconic theory cell via `walk_theory_cell` into a `TheoryWalk` and returns the one
`TheoryMatcher`; `TheoryMatcher.run(carrier, mask)`).** One
interpreted **bottom-up conjunctive-query** matcher: scan the live cells (`store.scan`),
backtracking-join the LHS conjuncts on the enriched-UF **canon root**, and value-filter each binding.
Note the vertex reading (§3.5) costs the matcher nothing: a cell conjunct **is** a vertex's ordered
dart-list, so the cell-CQ already joins on dart incidence — no second, vertex-walking matcher exists or
is needed. It is the theory, not the rule, that is the unit — one `TheoryMatcher` per theory; an `int64`
**mask** selects which rules fire this call (scheduling = mask reweighting). Two soundness gates, both
reading the abstract enrichment, never a doctrine name:

- **Axis 1 — label soundness.** The join keeps only bindings whose `(σ, v, G_wire)` agree between pattern
  and redex (the σ-diff colour signature `colour_matches` + the value filter + the `G_wire` leg quotient).
- **Axis 2 — topological soundness.** A post-match predicate `is_convex(W, store)` (`⟶ core/_convex.py`):
  the matched cell set `W` must be a **convex (path-induced) sub-molecule** — contract `W` and test for a
  cycle, `O(V+E)`. It runs **only when `needs_convex_for_rule(E, rule)` says so** (the tier-only
  `needs_convex_filter(E)` remains for callers without a rule in hand): never at SAFE; at AMBER only for
  rules whose LHS is not strongly connected (left-connected rules are covered by Bonchi II); at RED/OUT —
  the drop-monogamy doctrines (Frobenius/ZX), where matching is subgraph-iso-hard, and braided — for every
  rule. That is conservative and may reject legal matches (§6.3). The argument that dimension ≤ 2 makes the
  filter vacuous is misapplied (§3.5′, Status issue 3).

**A possible future specialisation (OPEN, not built).** The one interpreted join could be specialised
per-rule into three plans by cheap meta-stats — **WCOJ** (relational, shallow many-variable patterns),
**bottom-up** (Zucker: scan a term-bank, hashcons-lookup the instantiated LHS; best for deep few-variable
towers), and a **molecule/layering** matcher (Hadzihasanovic, for oriented-thin round regions). The cost
model motivating such a choice is exact `[zucker-2025-omelets-onions, src/toy.tex]`: top-down
`O(E·(N/E)^d)` (exponential in depth `d`), bottom-up `O(E^V·d·ln N)` (exponential in #vars `V`); `N/E`=1
for ground terms (top-down dominates), `N/E≫1` under theories (bottom-up wins) — **[VERIFIED]**. This is a
**future optimisation of the SAME interpreted plan**, not the current design. **[CONJECTURE C4; OPEN.]**

---

## 12. Extraction and scheduling as quantale enrichment

Put a quantale `Q` on a read-only overlay of cell rows — not on the union-find (see the box below and Status
issue 4) — and the _same_ store supports optimization and scheduling.

- **Cost extraction.** `Q =` tropical `(min, +)`: extraction is the cost fixpoint over the e-classes, which
  picks the min-cost section (`⟶ core/_additive.py` `TropicalQuantale`). **[GROUNDED.]**
- **Differentiable extraction (SmoothE).** `Q = ([0,1], ·)` lifted to **log-probabilities**: lift the graded
  poset to a relaxed log-prob assignment, run gradient descent on extraction, round. _"Lift to
  log-probabilities of the graded poset"_ = enrich over the log-prob quantale `[smoothe]`. **[GROUNDED.]**
- **Learnable scheduling / masking.** `Q ⊇ {0,1}`: mask rule `r` by multiplying its `value` by `0`
  (disable) or `1` (enable), or a probability for stochastic scheduling; learnable by a Foresight-style
  `Strategy` or a neural mask over `[0,1]` `[foresight]`, `[smoothe]`. Scheduling is then _not loop control_
  but a `Q`-reweighting of rule cells — algebraic. **[GROUNDED.]**
- _If you want a proof you turn truncation off; if you want the best program you put a cost quantale on and
  read the section; if you want to learn the schedule you put `[0,1]` on the rule cells and differentiate._

**The unifying point: extraction and scheduling are the _same_ overlay, on different cells.** A read-only
`val` overlay on cell rows (not the union-find's `Q_uf`; box below) carries a quantale element; _which cells
it lives on_ and _which quantale_ selects the behaviour:

| you put `val ∈ Q` on …           | with quantale `Q`                     | extraction/READ does                                                  | you get                                                 |
| -------------------------------- | ------------------------------------- | --------------------------------------------------------------------- | ------------------------------------------------------- |
| **data cells** (e-class members) | tropical `(min,+)`                    | accumulate the min-cost representative per class                      | classical **min-cost extraction** (egg's "Analysis")    |
| **data cells**                   | `([0,1],×) ≅ (log-prob,+)` via `−log` | keep a _soft_ distribution over members; gradient-descend, then round | **SmoothE-style differentiable extraction** `[smoothe]` |
| **rule cells**                   | `{0,1}` (Boolean)                     | skip rule `r` in READ when `val(r)=0`                                 | a **hard schedule / rule mask** (ban/ration a rule)     |
| **rule cells**                   | `[0,1]` (probability)                 | take rule `r`'s matches with weight `val(r)`                          | a **learnable/stochastic scheduler** (BackOff, neural)  |

**Why it is one mechanism (prose + example).** A _section_ of the saturated store picks, for each e-class, one
representative; its total cost is the `⊗`-product (in `Q`) of the chosen cells' `val`s, and **extraction is the
`Q`-fixpoint that minimises it** — for tropical `Q` this is Dijkstra/Bellman over the e-classes, the standard
extractor. Now _relax_ `Q` from the tropical semiring to `([0,1],×)`: instead of a hard argmin, `val` is a
probability and the section becomes a _distribution_; `−log` turns `×` into `+` so the objective is
differentiable, and back-propagating through the saturated graph is exactly **SmoothE** `[smoothe]` — _same
fixpoint, smoother quantale._ Example: with two e-nodes in a class, costs `c₁,c₂`, hard extraction takes
`min(c₁,c₂)`; the log-prob relaxation takes a softmax `−log(e^{−c₁}+e^{−c₂})` and anneals toward the min — so
"turn the temperature down" interpolates from SmoothE to exact extraction in one knob.

**Scheduling is the dual placement.** Put the _same_ `val` on **rule** cells instead of data cells and feed it
into READ: `match_r` is skipped (or down-weighted) when `val(r)` is `0` (or small). A fixed `{0,1}` mask is a
hand schedule; a learned `[0,1]` mask is a neural/Foresight `Strategy` `[foresight]` — and because READ is a
pure probe (§10.4), masking a rule is _just not running its query this round_. The intent is that this
changes only the order and speed of reaching `G^*`, which assumes order-independence — unproved once guards
and canonizers are on (Status issue 5). So **extraction (which member to keep) and scheduling (which rule to
fire) are one read-only overlay, read at READ-time for rules and at extract-time for data** — separate from
the `Q_uf` coordinate of `E`.

> **Two different `Q`'s — a distinction the code enforces.** The `Q_uf` that rides the **union-find pointer**
> (§3.4–§3.5) MUST be an **invertible group**: `canon` folds `v` up the chain and _inverts_ it to flip
> leaf↔root, so a non-invertible element would break `find` (`⟶ enrichment.py` types `G`/`Q_uf` as `Group`;
> realised by `PhaseCodec`/`AdditiveInt`). The **cost/mask quantale of this section is NOT invertible** —
> tropical `(min,+)` has no additive inverse, and `{0,1}`/`[0,1]` masks are idempotent, not group elements.
> So it does **not** live on the UF pointer; it is a **read-only overlay on cell rows** (data cells for
> extraction, rule cells for scheduling), consumed by the extraction fixpoint / READ mask and never fed back
> through `assert_eq`. Same _slogan_ ("it's the value coordinate"), two _algebraic homes_: an invertible group
> on the pointer (dynamics-critical) vs. a semiring overlay on rows (analysis-only). Do not merge them.

| `value` lives on … | algebra required        | invertible? | folded by `canon`? | role                                  |
| ------------------ | ----------------------- | ----------- | ------------------ | ------------------------------------- |
| **UF pointer** `Q_uf` | invertible **group**    | yes         | yes (compose+inverse) | phase/orientation of an equality (dynamics) |
| **cell-row overlay** `Q` | quantale / semiring | no          | no (read-only)     | cost extraction · schedule mask (analysis)  |

---

## 13. Implementation steps (status per step)

Each step removes a "flag" by making it the output of reading the enrichment / the coherent normal form.

1. **The columnar store + enriched canonizer interface — shipped.** The SoA rows (§3.2) and the
   `fresh/canon/assert_eq/eq` canonizer (§3.4) with `E` pluggable. Plain cartesian eqsat is
   `E=(G=TRIVIAL, h=−1, Q_uf={∗}, add=T, W=symmetric+comonoid)`.
2. **Group-label the canonizer (`sign`) — partly shipped.** `G` and `Q_uf` are group objects that `canon`
   composes and inverts. Every firing records the identity label and every label is invertible, so directed
   `≲` is not realised and proofs are not oriented by the union-find (Status issue 2).
3. **Doctrines as explicit presentations + meta-saturation — partly done.** Doctrines are written as
   presentations in `ehyp/theories/` (several partial — Status issue 7). Saturation of rules-on-rules,
   computing `P★`, testing doctrine identity (`P★₁=P★₂`) and reading the tier from its termination are not
   built.
4. **The interpreted theory-matcher — shipped.** Read `P★` into a `TheoryWalk` (`_walk.walk_theory_cell`,
   called by `build_matcher(carrier, theory_gid)`) and run the one interpreted conjunctive-query
   `TheoryMatcher.run(carrier, mask)` (§11): a backtracking join over the live cells (`store.scan`) on the
   enriched-UF canon root (Axis-1 label soundness), gated per rule by the topological `is_convex` filter
   (Axis-2). Rule selection is the `mask : int64` argument; scheduling (§12) is mask reweighting. _(A
   per-shape WCOJ/bottom-up/molecule plan compiler is a possible later specialisation — OPEN, not built; see
   §11.)_
5. **Oriented-thin, round carrier (deepen `src`/`tgt` to cells) — not started.** Maintain oriented thinness
   and roundness at intern time ⇒ absorb ∂∂=0/roundness/monogamy into the object (§9.1), inherit topological
   soundness on SAFE/AMBER. The largest step.
6. **Extraction/scheduling overlay + truncation dial — shipped in part.** The quantale overlay on rows
   (`⟶ core/_additive.py`; tropical min-cost extraction is the live adapter) (§12); the truncation level `h`
   is selectable per run (`enrichment.h`).

---

## 14. The six roles of the Hom-arrow (one object, read under enrichment)

| role                         | reading of the Hom-cell `h : a ⤳ b`            | enrichment setting               |
| ---------------------------- | ---------------------------------------------- | -------------------------------- |
| rewrite rule                 | `h` with holes in its boundary (interface `K`) | `iface` set                      |
| proof-certificate step       | `h` recorded at grade ℓ+1                      | `h ≥ 0` (untruncated)            |
| execution trace              | the pasting composite of `h`-cells             | `h ≥ 0`, n-fold `#ₙ`             |
| equivalence class `+`        | `h` symmetrized + truncated                    | `h=−1`, sign ignored             |
| nondeterministic alternative | join of parallel `h`-cells into one target     | additive WRITE, UF union (⊥ e-box reserved, not shipped) |
| binder / λ-abstraction       | `h` as an internal-hom object (functorial box) | `parent` scope; closed structure |

**Is Hom→arrow all we need?** **[CONJECTURE C5.]** Almost: the Hom-arrow + the five enrichment coordinates
generate all six roles, **but** three pieces of carrier structure are _not_ derivable from Hom alone and must
be primitive: (a) the **objects/wires** (the graded poset the arrows connect — the boundaries `∂⁻,∂⁺`); (b)
the **holes/interface** (schematic variables); (c) the **legality/pasting criterion** (generalised pasting —
which composites are valid). TTT supplies (Hom + variance + truncation); Hadzihasanovic supplies (poset +
pasting + soundness); Zucker supplies (enriched canonizer); Suciu supplies (the lfp dynamic). **The minimal
kit = oriented graded poset + directed Hom-cells + holes + enrichment base `E` + generalised-pasting
legality + a `parent`/hierarchy column.**

**Binders/scope are carrier hierarchy, not a 5th equality coordinate (OPEN-A resolved).** Tiurin–Ghica's
_e-graphs with bindings_ `[e-graphs-bindings]` realise λ-abstraction as a **functorial box** (Melliès) = a
**hierarchical layer** in a hierarchical hypergraph (our `parent`/`<` child column), with α-equivalence
handled by topology (a shared bound variable is one wire/contraction node, not `%0`-vs-`%1`), and the closed
structure `A⊸B` (curry/apply) is the categorical "closedness enrichment" the binder needs. So scope rides the
**`parent` column** (carrier structure) and α-equivalence rides the **permutation-group case of the sign
coordinate** (`G = Sym`, slotted-e-graph style) — _not_ a new dial. This keeps the enrichment base exactly
five-coordinate `E=(G,h,Q_uf,add,W)` while covering binders. **[GROUNDED `[e-graphs-bindings]` for the CCC/2-cat
case; the n-categorical scaling is `[OPEN]`.]**

### 14.1 Full homoiconicity — one store is program, datum, and proof at once **[DEF + GROUNDED `[alifib]`,`[e-hyp]`]**

The carrier is **homoiconic in the strong sense**: the _same_ columnar store, the _same_ kind of cells, is
read as a **program** (a theory of rules), a **datum** (a diagram to rewrite), and a **record of proof** (the
trace) — distinguished only by _which grade the matcher currently treats as target vs as rule_, a predicate
on `grade`, **not a type**. There is no separate AST for rules: a rule is a higher cell (`[alifib]`: "a
rewrite rule is just a higher generator"). The proof-as-stored is _intended_ to be grade-ℓ+1 cells of the
same store. In the shipped engine proofs are not store rows: `core/proof.py`'s `ProofForest` keeps them in
`dict` side tables beside the store.

**Store-side vs. extracted proof — two representations of one thing.** The homoiconic reading above is the
intended proof _in the store_ (today: the `ProofForest` side tables). When `prove` is called, the engine also
**materialises** a first-class, representable `Proof` object (`core/proof.py`): _proposition_ = the
endpoints `lhs`/`rhs`; _justification_ = a `certificate` (the `explain` `ProofTree`, a `ProofOp` DAG over the
five live opcodes {`REFL`, `TRANS`, `APPLY`, `CONGRUENCE`, `DEFINITION`} — `INJECTIVE`/`ABSURD`/`CASES`
reserved and rejected by `verify` — each carrying its `(σ,v)` grading and any `leg_perm` witness);
_representation_ = a `.draw`/text/markdown view. The checker `verify_proof` is **store-free** — it replays
the certificate against the claimed relation (SPEC: fold the `(σ,v)` labels and confirm they compose, §7;
SHIPPED: the sound store-free subset — endpoint chaining + the silent-hole label check), so a proof is
checked without the carrier that produced it (`[wang-completeness]`). The label fold is vacuous today and
the Lean gate is a placeholder (Status issue 6). The stored record is how a proof _lives in_ the engine; the
`Proof` object is how it is _extracted, replayed, drawn, and checked_. Same derivation, two faces.

| reading of the store `G`       | which cells                                                      | role of the Hom-arrow there                             | classical analogue                             | how it is produced/consumed                          |
| ------------------------------ | ---------------------------------------------------------------- | ------------------------------------------------------- | ---------------------------------------------- | ---------------------------------------------------- |
| **PROGRAM** (a theory `T`)     | grade ℓ+1 rules, packaged as a grade-(ℓ+2) presentation (§10.5a) | the Hom-arrow **is the rule** `L⤳R` (the thing applied) | source code / a Datalog program / an axiom set | the _rules_ argument of READ; meta-saturable as data |
| **DATUM** (a diagram `d`)      | grade-ℓ cells                                                    | the Hom-arrow is a **step acting on** `d`               | the input value / a database                   | the _target_ argument of READ; rewritten by WRITE    |
| **PROOF / RESULT** (the trace) | grade ℓ+1 cells _recorded_ by WRITE (intended; today `ProofForest` side tables) | the Hom-arrow is the **recorded witness** `σ*L ⤳ σ*R`   | a derivation / an execution log                | emitted by WRITE (`h≥0`); read by `extract`          |

**Prose.** Because all three are the same cells, the operations close on the store: `intern` puts a diagram in
(datum), a theory is just more cells (program), and WRITE adds the proof step (result; intended as another
cell, today a `ProofForest` entry). The
**computation step is the central, binary, algebraic operation** and it is _homoiconic in, homoiconic out_:

```
apply :  (PROGRAM/rule)  ×  (DATUM)   ⟶   (DATUM′)   ×   (PROOF)
         a Hom-cell at ℓ+1    cells at ℓ        cells at ℓ        a Hom-cell at ℓ+1
```

It takes **two** homoiconic arguments and returns **two** homoiconic results, all cells of the _same_ `G`.
And here is the unification with §10.4–§12: **what you compose on the left (rule vs theory vs program — the
same thing at different grades) and which enrichment `E` you choose together determine the behaviour.** Same
`apply`, different `E`: with `h=−1` it is e-graph merging (forget the proof output); with `h≥0` it keeps the
proof; with the **sign** on, the proof would be oriented (intended; Status issue 2); with a tropical **`Q`**, the result carries a cost; with a
`[0,1]` **`Q`** on the left (the rule), the step is _scheduled_. _Composition of arguments + choice of
enrichment = the engine's behaviour_ — there is one operation, parameterised, not a zoo of modes.

**Extraction from the proof gives a proof certificate (intended, not implemented).** When `h≥0`, the recorded
steps form a proof e-computad (the trace). `extract` on it — the same min-cost section of §12, now over
_proof_ cells — would read off a **smallest derivation** `a ⤳ … ⤳ b`, i.e. a **cut-free certificate**
(§6.5): a sequence of rule-applications witnessing `a = b`, with the fresh-hole/cut intermediates grounded
away. So the _same_ extraction operator, pointed at _data_ cells, yields the optimal program (§12), and
pointed at _proof_ cells, would yield a smallest proof. Today the certificate is the spanning-tree `explain`
walk over the `ProofForest` (§7), and the Lean check is a placeholder (Status issue 6).

---

## 15. Open conjectures

- **[C1] Enrichment = knobs.** Every doctrine/mode = a choice of `E=(G,h,Q_uf,add,W)`. (§2.0.) _Sketch:_ exhibit
  each named engine as an `E`; show the loop never branches on anything but `E`. _Carrier side:_
  the one-object vertex model (§3.5) exhibits spider-vs-opaque, colour, phase, leg-order and mergeability
  as reads of `E` across the doctrine coverage matrix, with no branching on doctrine names (several
  presentations are partial — Status issue 7). _Resolved risks:_
  **scope/binder is carrier hierarchy (the `parent` column) + α via `G=Sym`, NOT a 5th coordinate** (§14,
  `[e-graphs-bindings]`); **destructive DPO is a GC sub-mode** (semantically unobservable up to `=`), not an
  enrichment. So `E` stays exactly five-coordinate.
- **[C2] Truncation theorem.** Idempotent `+` = (−1)-truncated Hom = eqsat; untruncated = proof-producing.
  (§7.) _Grounded:_ `[e-hyp]` makes idempotence of `+` an _explicit rule_ (so toggling it is including
  `f+f⤳f`), and `[coherent-tietze, Thm 5 + §1.1]` makes equivalence-proofs = coherent paths and coherence =
  set/prop-truncation collapse. The _identification_ "idempotent `+` = (−1)-truncation of the Hom" is our
  synthesis on top of these `[VERIFIED]` facts — the one remaining genuinely-conjectural step.
- **[C3] Faithfulness boundary = complexity tier.** dim-wise acyclicity (Steiner) ⟺ columnar reading
  faithful ⟺ SAFE/AMBER ⟺ matching poly ≤ dim 3. (§4, §9.2.) _The Steiner half is VERIFIED `[hk-book]`; the
  link to the matcher relies on the convexity argument of §3.5′, which is misapplied (Status issue 3)._
- **[C4] _(OPEN, parked)_ A per-shape plan compiler would be correct + cost-optimal** given meta-stats (§11).
  _Sketch:_ Zucker cost model + per-shape choice of WCOJ/bottom-up/molecule; _risk:_ meta-stats staleness
  across rounds. **Not built:** the live engine is the one interpreted `TheoryMatcher` (§11); this conjecture
  concerns a possible later specialisation, not current behaviour.
- **[C5] Hom + enrichment generate the six roles; the extra carrier structure is necessary.** (§14.)
- **[C6] Meta-saturation = doctrine identity = canonizer construction = one computation** (§4, §10) — and its
  termination is the SAFE/RED/OUT tier (= Zucker's possibly-non-terminating absorption = the Reidemeister-II
  divergence).
- **[C7] Quantale extraction/scheduling are fixpoints in `Q`** (§12); SmoothE/Foresight as enrichment.
- **[C8 / OPEN] Units vs fuel.** alifib forbids units to keep an untruncated Hom finite; we want fuel +
  quantale to do the same without forbidding `refl`. Is there an enrichment that makes "bounded untruncated"
  well-defined (a graded/metered monad on `Q`)? **[OPEN — needs reasoning.]**
- **[OPEN-D] The unified e-matcher.** One matcher that is simultaneously the relational/WCOJ join, Zucker
  bottom-up, and the molecule/convex matcher — choosing the plan from `E` + meta-stats (§11) and matching
  _modulo the e-box_ (READ that respects REBUILD's canonizer, §10.4). The principal engineering risk; the
  conjunctive-query ↔ molecule-soundness identification (§3.5′, unproved — Status issue 3) would be the
  bridge. **[OPEN — engineering + theory.]**
- **[OPEN-binders] n-categorical binders.** §14 grounds binders = functorial boxes = hierarchical layers for
  the 2-cat/CCC case `[e-graphs-bindings]`; scaling the closed/internal-hom binding story to full n-categories
  (alifib's setting) is open. **[OPEN.]**

---

## 16. References (keys + links)

Paths `references/papers/<slug>/` and `references/repos/<name>/` below hold reading notes in this repository
(`references/repos/<name>.md` for repositories); the paper texts and repository clones themselves are not
distributed and are downloaded by `scripts/fetch_references.py`.

- `[hk-book]` Hadzihasanovic, _Combinatorics of higher-categorical diagrams_ (2024). https://arxiv.org/abs/2404.07273 — notes in `references/papers/combinatorics-higher-categorical-diagrams/` (LaTeX source fetched by `scripts/fetch_references.py`).
- `[alifib]` Hadzihasanovic, Kavvos (with contributions from de Weijer), _alifib_ (2026). https://github.com/ahadziha/alifib — notes in `references/repos/alifib.md` (canonical key `hadzihasanovic-alifib`).
- `[ttt]` Chu & North, _Directed type theory, with a twist_ (Twisted Type Theory) (2026). https://arxiv.org/abs/2602.17480 — notes in `references/papers/twisted-type-theory/`.
- `[zucker]` Zucker, _Omelets Need Onions: E-graphs Modulo Theories via Bottom-up E-Matching_ (2025). https://arxiv.org/abs/2504.14340 — notes in `references/papers/omelets-onions/` (canonical key `zucker-2025-omelets-onions`).
- `[zucker-2026-lifting-egraphs]` Zucker, _Lifting E-Graphs: A Function Isn't a Constant_ (EGRAPHS 2026). https://arxiv.org/abs/2606.22734 — notes in `references/papers/lifting-egraphs/`. The UF edge label is a **category** (thinnings), not necessarily a group: `union` controls parent direction + mints a fresh class at the labels' meet (WCT = a pushout); `inverse` optional. Grounds the "Category-labeled" instance of §3.4.
- `[rosin-2026-ac-equality-saturation]` Rosin, Ullrich, Hack, _Associativity and Commutativity in Equality Saturation_ (EGRAPHS 2026). https://compilers.cs.uni-saarland.de/papers/ullrich_egraphs2026-paper17.pdf — notes in `references/papers/ac-in-equality-saturation/`. AC = multiset e-node (the §3.5 quotient); auxiliary `t`-selector-first Free-Join plan; Kapur (2021) modular AC rebuild; single-id (no-subset) binding incompleteness.
- `[delmas-2026-semi-persistent-egraph]` Delmas, _A Semi-Persistent E-Graph with Native AC Canonization and Leapfrog AC Matching_ (EGRAPHS 2026). https://github.com/yaspar-org/semi-persistent — notes in `references/papers/semi-persistent-egraph/`. A/AC/ACI = sequence/multiset/**set** canonical reps (the ACI/set point of §3.5); proof-producing dual-parent UF with compile-time opt-out.
- `[brookie-2026-egraphs-modulo-theories]` Brookie, _E-graphs modulo theories_ (EGRAPHS 2026). https://pldi26.sigplan.org/details/egraphs-2026-papers/6/E-graphs-modulo-theories — notes in `references/papers/egraphs-modulo-theories-brookie/` (abstract only). AC-operator combinatorial explosion tamed by canonization-modulo-theory, connected to the **word problem** — a third witness (with Rosin/Delmas) that our AC quotient belongs in the **canonizer** (`⟶ core/_canonizer.py` `SpiderFusion`/`SnakeYank`), not as fired rules.
- `[schifferer-2026-augmenting-knuth-bendix]` Schifferer, Ullrich, Hack, _Augmenting Rewrite Rule Sets via Knuth-Bendix Completion_ (EGRAPHS 2026). https://compilers.cs.uni-saarland.de/papers/ullrich_egraphs2026-paper12.pdf — notes in `references/papers/augmenting-rules-knuth-bendix/`. Knuth-Bendix completion (via twee) derives rules from critical pairs. Grounds the **destructive `add=OFF` (Q3/Q4) path** (`⟶ functors/proof_replay.py` `saturate_destructive`): a Noetherian, orientation-based reduction to normal form is exactly classical KB completion — the opposite design point to additive saturation (§1 quadrants).
- `[e-hyp]` Tiurin, Barrett, Ghica, Hu, _Equivalence Hypergraphs: DPO Rewriting for Monoidal E-Graphs_ (2024). https://arxiv.org/abs/2406.15882 — notes in `references/papers/e-hypergraphs/` (canonical key `tiurin-2024-e-hypergraphs`).
- `[e-graphs-bindings]` Tiurin, Ghica, Hu, _E-Graphs With Bindings_ (2025). https://arxiv.org/abs/2505.00807 — notes in `references/papers/e-graphs-bindings/` (canonical key `tiurin-2025-e-graphs-bindings`). Binder = functorial box = hierarchical layer; CCC/closed structure for λ; α by topology.
- `[bonchi-i]` Bonchi, Gadducci, Kissinger, Sobociński, Zanasi, _String Diagram Rewrite Theory I_ (2022). https://arxiv.org/abs/2012.01847 — notes in `references/papers/bonchi-string-diagrams-i/`.
- `[bonchi-ii]` _String Diagram Rewrite Theory II_ (2022). https://arxiv.org/abs/2104.14686 — notes in `references/papers/bonchi-string-diagrams-ii/`. `S_Σ ≅` monogamous-acyclic cospans (Thm 25); **convex match** (Def 33) + **boundary complement** (Def 30, unique when exists Prop 31) = **convex DPOI**, sound & complete (Thm 35); left-connected ⇒ convex = full DPOI (Thm 38).
- `[bonchi-iii]` Bonchi, Gadducci, Kissinger, Sobociński, Zanasi, _String Diagram Rewrite Theory III: Confluence with and without Frobenius_ (2022). https://arxiv.org/abs/2109.06049 — notes in `references/papers/string-diagram-rewrite-iii/`. DPO rule = span `L←K→R` in an adhesive category (l.222); left-linear = `K→L` mono (l.247); Plump: plain-DPO confluence undecidable (Thm 2.1); DPOI joinable pre-critical pairs ⇒ locally confluent (Thm 3.1) because the interface forces distinct identities (≅ e-class ids); left-connectedness (Def 5.6/Thm 5.3); path-joinability (§5.5).
- `[baldan-left-linear]` Baldan, Castelnovo, Corradini, Gadducci, _Left-Linear Rewriting in Adhesive Categories_ (2024). https://arxiv.org/abs/2407.06181 — notes in `references/papers/left-linear-rewriting-adhesive/`. left M-linear rule = `l:K→L ∈ M` (Def 2.7); the e-class **merge** is a left-linear rule fired at a **non-injective match** (§1); Church–Rosser needs *well-switching*.
- `[eggs-adhesive]` Biondo, Castelnovo, Gadducci, _EGGs are adhesive!_ (2025). https://arxiv.org/abs/2503.13678 — notes in `references/papers/eggs-adhesive/`. EGGs form an **M-adhesive** category (l.97) ⇒ the full DPO toolbox (pushouts, complements, parallelism, NACs) is legal on e-graphs. Proved for EGGs; transfer to this carrier is not proved (§6.3).
- `[zhang-2025-destructive-egraph-rewrites]` Zhang & Wang, _Destructive E-Graph Rewrites_ (EGRAPHS 2025). https://github.com/paulzzy/egg/raw/018d2e081b59f2594fdf07b50b24782d84beff85/egraphs2025.pdf — notes in `references/papers/destructive-egraph-rewrites/`. Additive vs destructive = the DPO **left-leg** (take the pushout complement or skip it); destructive = e-match LHS, remove the redundant node, GC — guarded by groundedness.
- `[delpeuch-vicary]` Delpeuch & Vicary, _The word problem for braided monoidal categories is unknot-hard_ (2021). https://arxiv.org/abs/2105.04237.
- `[suciu]` Suciu, Wang, Zhang, _Semantic foundations of equality saturation_ (ICDT 2025). https://arxiv.org/abs/2501.02413 — notes in `references/papers/semantic-foundations-eqsat/` (canonical key `suciu-2025-semantic-foundations-eqsat`). `ICO=CC∘T_R`; lfp; universal model Thm 9; weak-term-acyclicity Thm 20.
- `[fast-left-kan-chase]` Meyers, Spivak, Wisnesky, _Fast Left Kan Extensions Using The Chase_ (2022). https://arxiv.org/abs/2205.02425 — notes in `references/papers/fast-left-kan-chase/` (canonical key `meyers-2022-left-kan-chase`).
- `[lyon-chase]` Lyon & Ostropolski-Nalewaja, _Connecting Proof Theory and Knowledge Representation: Sequent Calculi and the Chase with Existential Rules_ (KR 2023). https://arxiv.org/abs/2306.02521 — notes in `references/papers/proof-theory-chase-existential/`. The chase = bottom-up proof-search with `s(ρ)` (Thm 5/8); a fresh RHS existential = the `z̄ fresh` side-condition. (NB: equates the chase with proof-search, _not_ cut-elimination — see §6.5.)
- `[zhang-2022-relational-e-matching]` Zhang, Wang, Willsey, Tatlock, _Relational E-Matching_ (POPL 2022). https://arxiv.org/abs/2108.02290. E-matching as a conjunctive query / worst-case-optimal join — the relational matcher of §3.5′, §11.
- `[lafont]` Lafont, _Interaction Combinators_ (Information and Computation 137(1), 1997). https://doi.org/10.1006/inco.1997.2643 — notes in `references/papers/interaction-combinators/`. Three symbols + six rules = a universal (Turing-complete) model of local, atomic, deterministic graph rewriting; computation = cut-elimination on nets (destructive-confluent — the opposite design point to additive saturation).
- `[wang-completeness]` Wang, _Completeness of Equational Proofs with Equality Saturation_ (2025). https://remy.wang/blog/birkhoff.html.
- `[guiraud]` Guiraud et al., _Polygraphs: From Rewriting to Higher Categories_ (2023). https://arxiv.org/abs/2312.00429 — notes in `references/papers/guiraud-2023-polygraphs-book/`.
- `[coherent-tietze]` Mimram & Oleon, _Coherent Tietze Transformations of 1-Polygraphs in Homotopy Type Theory_ (FSCD 2025, LIPIcs 337:30). https://doi.org/10.4230/LIPIcs.FSCD.2025.30 — notes in `references/papers/coherent-tietze-polygraphs-hott/` (canonical key `fscd-2025-coherent-tietze-polygraphs-hott`). Thm 5 (coherent paths = path space); coherence ⟺ set/prop-truncation collapse; Tietze T0/T1.
- `[foresight]` Van der Cruysse, Zayed, Peng, Dubach, _Parallel and Customizable Equality Saturation (Foresight)_ (2026). Notes in `references/repos/foresight.md`, `references/papers/parallel-customizable-eqsat/`.
- `[smoothe]` Cai, Yang, Deng, Yu, Zhang, _SmoothE: Differentiable E-Graph Extraction_ (ASPLOS 2025). https://doi.org/10.1145/3669940.3707262 (canonical key `cai-smoothe-asplos-2025`).
- `[selinger]` Selinger, _A survey of graphical languages for monoidal categories_ (2011). https://arxiv.org/abs/0908.3347 — notes in `references/papers/selinger-string-diagrams-survey/`.
- `[fong-spivak]` Fong & Spivak, _Supplying bells and whistles in symmetric monoidal categories_ (2019). https://arxiv.org/abs/1908.02633 — the **supply** notion behind the `W` coordinate (§2.0, §2.2).
- `[rossel-2026-pen-paper-eqsat-lean]` Rossel, _Towards Pen-and-Paper-Style Equational Reasoning in ITPs by Equality Saturation_ (2026). https://doi.org/10.1145/3776667. `egg_basket` guided saturation — the restricted-sub-theory proof strategy of §10.6.
- `[gupta-2026-e-stitch]` Gupta, Bowers, Solar-Lezama, _E-Stitch: Top-Down Library Learning for E-Graphs_ (EGRAPHS 2026). https://pldi26.sigplan.org/details/egraphs-2026-papers/7/E-Stitch-Top-Down-Library-Learning-for-E-Graphs. Library learning (opaquify → rebuild a smaller graph), §10.6.
- `[soi-2025-incremental-equality-saturation]` Soi, _Incremental Equality Saturation_ (EGRAPHS 2025). https://rupanshusoi.github.io/pdfs/egraphs-25.pdf. Version-gated region saturation (incremental matches ⊆ standard), §10.6.
- `[thune-2026-predicate-egraphs]` Ågren Thuné, _Predicate E-Graphs with Symbolic Conditional Rewriting_ (EGRAPHS 2026). https://pldi26.sigplan.org/details/egraphs-2026-papers/3/Predicate-E-Graphs-with-Symbolic-Conditional-Rewriting. Scoped sub-congruence sharing the carrier, §10.6.
- `[coward-2026-rewriting-to-fixpoints]` Coward, Zhang, Zucker, Silva, _From Rewriting to Fixpoints: Solving Recursive Equations with E-Graphs_ (EGRAPHS 2026). https://pldi26.sigplan.org/details/egraphs-2026-papers/12/From-Rewriting-to-Fixpoints-Solving-Recursive-Equations-with-E-Graphs. Link-but-don't-merge, §10.6.

---

## 17. What is explicitly NOT carried over from the predecessor prototype's spec (not published)

- the **doctrine fibration** as a foundation (an unbuilt experiment) → replaced by **doctrine = coherent
  normal form of a structural presentation** (§4);
- **flags** (symmetry/comonoid/snake/spider booleans, `congruence` enum) → replaced by **enrichment `E` +
  structural cells in `𝔖`** (§2.2, §6.1);
- the **plain unused `sign`/`alt_id` columns** → replaced by the **group-labeled enriched canonizer** (§3.4),
  where `sign` is a real (invertible) label;
- the **flat box↔wire 2-layer carrier** → to be replaced by the **deep oriented-thin graded complex** (§3.2,
  §9; not built — §13 step 5);
- **no meta-saturation** → meta-saturation is intended to be _central_ (it would compute the doctrine, §4,
  §10; not built — §13 step 3);
- the assumption that **eqsat and proof-tracing are different engines** → they are one engine at two
  truncation levels (§7; conjecture C2).

_The keystone sources are folded in (§6.4 Hom-elim `[ttt]`; §7 truncation grounded by `[e-hyp]`
idempotence-is-a-rule + `[coherent-tietze]` Thm 5/coherence-collapse; §8/§10 the EDPOI `+`-box and the
`ICO`/lfp/universal-model/weak-term-acyclicity of `[suciu]`; binders via `[e-graphs-bindings]`). What is
established and what is not is recorded in the **Status and known issues** block at the top of this
document, which takes precedence over any tag in the body. Beyond those issues, the open research items
are: **(C2-final)** the precise identification "idempotent `+` = (−1)-truncation of the Hom" (synthesis,
sketch in §7); **(OPEN, n-cat bindings)** scaling the functorial-box/CCC binding story from 2-cat
`[e-graphs-bindings]` to full n-cat; **(OPEN-D, matcher)** the single e-matcher unifying
molecule/bottom-up/WCOJ (§11, the principal engineering risk); and the SmoothE/Foresight quantale-fixpoint
details (§12). Treat `[CONJECTURE]`/`[SPECULATIVE]` items as the research frontier, not settled fact._
