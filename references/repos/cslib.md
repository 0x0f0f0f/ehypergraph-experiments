---
type: repo
key: cslib
name: cslib
title: "cslib — The Lean 4 library for Computer Science"
authors: [Fabrizio Montesi, Kenny Lau, contributors]
year: 2026
version: "d0c137a (last commit on main pinning lean v4.30.0, 2026; #608)"
repo_url: "https://github.com/leanprover/cslib"
commit: "d0c137a2e65bb13d906be55bcde4fecaa7972c0b"
toolchain: "leanprover/lean4:v4.30.0"
mathlib_rev: "c5ea00351c28e24afc9f0f84379aa41082b1188f"
entry_points:
  - "Cslib/Foundations/Semantics/LTS/Basic.lean"
  - "Cslib/Foundations/Semantics/LTS/Bisimulation.lean"
  - "Cslib/Foundations/Semantics/LTS/TraceEq.lean"
  - "Cslib/Foundations/Syntax/Context.lean"
  - "Cslib/Foundations/Syntax/HasAlphaEquiv.lean"
  - "Cslib/Foundations/Syntax/HasSubstitution.lean"
  - "Cslib/Foundations/Syntax/Congruence.lean"
  - "Cslib/Foundations/Data/HasFresh.lean"
  - "Cslib/Foundations/Data/Relation.lean"
  - "Cslib/Foundations/Logic/InferenceSystem.lean"
  - "Cslib/Foundations/Control/Monad/Free.lean"
  - "Cslib/Logics/LinearLogic/CLL/Basic.lean"
  - "Cslib/Logics/LinearLogic/CLL/CutElimination.lean"
  - "Cslib/Logics/LinearLogic/CLL/MLL.lean"
  - "Cslib/Logics/LinearLogic/CLL/PhaseSemantics/Basic.lean"
  - "Cslib/Languages/LambdaCalculus/LocallyNameless/Untyped/Basic.lean"
  - "Cslib/Languages/CCS/Semantics.lean"
fetch: "python3 scripts/fetch_references.py --repos --only cslib"
summary: >
  Lean 4 library for Computer Science (leanprover org). Formalises operational
  semantics (LTS, FLTS, bisimulation, trace equivalence), syntactic typeclasses
  (HasFresh, HasAlphaEquiv, HasSubstitution, single-hole Context, Congruence),
  inference systems, classical linear logic (CLL with cut elimination, MLL,
  phase semantics), Hennessy-Milner Logic, lambda calculus (locally-nameless +
  named), CCS, combinatory logic, automata (DA/NA/εNA/Büchi), regular and
  ω-regular languages, URM, single-tape Turing machines, Shamir secret sharing,
  perfect secrecy, PAC learning. Mathlib-based.
consult_for: >
  functors/carrier_as_proof_lean/ — exporting e-hyp engine proofs into Lean 4 with
  semantics that match a CS-domain target rather than pure algebra. CLL (with
  cut elimination + phase semantics) is the natural target for the rigid/closed
  monoidal doctrines; LTS + bisimulation/trace-equivalence ground the
  operational meaning of e-graph rewriting steps; HasFresh + locally-nameless
  STLC/Fω are the binder-aware infrastructure if/when the carrier ever exits
  the coarity-1 fragment. Companion to [mathlib4]: cslib is the *CS-flavoured*
  Lean target while mathlib4 is the *category-theory* target.
---

# cslib (upstream reference)

**Upstream:** https://github.com/leanprover/cslib · **Site:** https://www.cslib.io/ · **Commit:** `d0c137a` · **Toolchain:** `leanprover/lean4:v4.30.0` · **Mathlib pin:** `c5ea00351c28e24afc9f0f84379aa41082b1188f`

> **Why this commit, not `main`?** The project pins lean `v4.30.0` (final),
> matching `[mathlib4]`. cslib's `main` is already past that (currently
> `v4.31.0-rc1`, bumped in PR #609 — commit `2f677bf`). `d0c137a` is the
> immediate parent of that bump — the last `main` commit that still pinned
> `v4.30.0`. Pinning here keeps the Lean toolchain + mathlib rev across all
> three Lean repos (mathlib4, LeanInteract, cslib) on the same
> base. Re-pin when the project moves off `v4.30.0`.

The official Lean 4 library for Computer Science. Distinct from Mathlib in
emphasis: cslib formalises *CS-domain* artefacts (operational semantics,
process calculi, logics, automata, crypto protocols, learning theory), whereas
Mathlib is pure-mathematics-first. Both share the same Lean 4 + Mathlib base
and interoperate as Lake dependencies.

License: Apache-2.0. Fetch a local clone with `python3 scripts/fetch_references.py --repos --only cslib` (into `references/repos/cslib/`, gitignored; pinned in `references/repos.toml`). The clone is a
detached HEAD on `d0c137a` (~3 MB).

---

## Why this matters for `ehyp`

`functors/carrier_as_proof_lean/` emits Lean 4 source for carrier-level rewrite
proofs (experimental; the live check currently covers only a placeholder theorem).
`[mathlib4]` is pinned for the *categorical* target (`Mathlib.CategoryTheory.Monoidal.*`,
`Braided`, `Rigid`, `Closed`, `Frobenius`). **cslib is a candidate second Lean target**:
when a doctrine has a CS-domain reading (linear-logic resource semantics, LTS
bisimilarity, process-calculus equivalence), the proof obligations are stated
more idiomatically in cslib than mathlib.

| e-hyp engine doctrine | mathlib target | cslib target |
|---|---|---|
| symmetric / closed monoidal | `Mathlib.CategoryTheory.Closed.Monoidal` | `Cslib.Logics.LinearLogic.CLL` (⊗, ⅋, &, ⊕, !, ?) |
| rigid / compact closed | `Monoidal.Rigid.Basic` | CLL with dual-atoms + `PhaseSemantics` |
| traced (operational reading) | — | `Cslib.Foundations.Semantics.LTS` + `Bisimulation` / `TraceEq` |
| equality saturation soundness (operational) | — | `LTS.MTr` (multistep transitions) + congruence |
| binder-aware coarity-1 fragment | (mathlib `LocallyNameless` is partial) | `Languages.LambdaCalculus.LocallyNameless.*` (full STLC, Fω, untyped β/η, confluence, SN) |

For the linear/rigid doctrines, a faithful export could target CLL in cslib, so
that both an algebraic statement (mathlib) and a resource-sensitive statement
(cslib) are available.

---

## Top-level layout

```
Cslib/
  Foundations/
    Data/
      HasFresh.lean             ← computably-infinite types (matches the project's UF fresh-name need)
      Relation.lean             ← Mathlib.Relation extras
      RelatesInSteps.lean       ← n-step closures
      FinFun/                   ← finitely-supported functions (decidable substitution domain)
      OmegaSequence/            ← infinite sequences (for Büchi / LTL)
      Nat/Segment.lean          ← interval types
      Set/Saturation.lean       ← saturation of a relation (the EqSat-of-Datalog analogue)
      BiTape.lean · StackTape.lean   ← Turing-machine tapes
      DecidableEqZero.lean
    Control/Monad/
      Free.lean · Free/{Effects,Fold}.lean   ← free monad, algebraic effects
    Semantics/
      LTS/                      ← Labelled Transition Systems (CORE for operational soundness)
        Basic.lean              ← `structure LTS (State Label) where Tr : State → Label → State → Prop`
        Bisimulation.lean       ← strong + weak bisimilarity
        Simulation.lean         ← simulation preorder
        TraceEq.lean            ← trace equivalence
        Divergence.lean · Termination.lean
        Execution.lean · OmegaExecution.lean   ← finite + infinite executions
        HasTau.lean             ← internal / silent actions
        LTSCat/Basic.lean       ← the *category of LTSs* — directly relevant to our category-functor view
        Notation.lean · Relation.lean · Total.lean · Union.lean
      FLTS/                     ← Functional LTSs (deterministic refinement)
        Basic.lean · LTSToFLTS.lean · FLTSToLTS.lean · Prod.lean
    Syntax/
      Context.lean              ← `HasContext α` / `HasHContext α β` — single-hole contexts, congruence base
      HasAlphaEquiv.lean        ← α-equivalence typeclass
      HasSubstitution.lean      ← capture-avoiding substitution typeclass
      HasWellFormed.lean        ← well-formedness predicate typeclass
      Congruence.lean           ← context-closure (the rewriting-modulo-contexts machinery)
    Logic/
      InferenceSystem.lean      ← inductive inference systems (sequents, derivations)
      LogicalEquivalence.lean
    Combinatorics/InfiniteGraphRamsey.lean
    Lint/Basic.lean             ← cslib-local linters
  Languages/
    LambdaCalculus/
      LocallyNameless/
        Untyped/                ← full β, η, βη + confluence + strong normalisation (typed fragments)
        Stlc/                   ← simply-typed: Basic, Safety, StrongNorm
        Fsub/                   ← System F<:  (Basic, Opening, Reduction, Safety, Subtype, Typing, WellFormed)
        Context.lean
      Named/Untyped/Basic.lean  ← named-variables variant
    CCS/                        ← Milner's Calculus of Communicating Systems
      Basic.lean · Semantics.lean · BehaviouralTheory.lean
    CombinatoryLogic/           ← SKI: Basic, Defs, Confluence, Evaluation, List, Recursion
    Boole/                      ← boolean expressions
  Logics/
    LinearLogic/CLL/            ← CLASSICAL LINEAR LOGIC — direct target for rigid/closed doctrines
      Basic.lean                ← `Proposition (Atom)`: atom, atomDual, 1, 0, ⊤, ⊥, ⊗, ⅋, ⊕, &, !, ?
      MLL.lean                  ← multiplicative fragment
      CutElimination.lean       ← Gentzen-style cut elimination (rewrite-soundness theorem)
      EtaExpansion.lean
      PhaseSemantics/Basic.lean ← phase-space model
    HML/                        ← Hennessy-Milner Logic (LTS modal logic)
      Basic.lean · LogicalEquivalence.lean
    Modal/                      ← Basic, Cube, Denotation
    Propositional/              ← Defs + NaturalDeduction/Basic.lean
  Computability/
    Automata/                   ← DA, NA, EpsilonNA, Acceptors, Büchi (NA/BuchiEquiv, NA/BuchiInter)
    Languages/                  ← Language, OmegaLanguage, RegularLanguage, OmegaRegularLanguage,
                                  Congruences/{RightCongruence, BuchiCongruence}
    Machines/SingleTapeTuring/Basic.lean
    URM/                        ← Unlimited Register Machines: Basic, Defs, Execution, StandardForm,
                                  StraightLine, Computable
    Distributed/FLP/            ← Fischer-Lynch-Paterson impossibility (Algorithm, Consensus)
  Crypto/Protocols/
    PerfectSecrecy/             ← OneTimePad + Internal proofs
    SecretSharing/Shamir.lean   ← Shamir + Polynomial helpers
  MachineLearning/PACLearning/  ← Defs, VCDimension, VersionSpace
  Probability/PMF.lean
  Algorithms/Lean/
    MergeSort/MergeSort.lean    ← verified merge-sort (Lean-flavoured algorithm formalisation)
    TimeM.lean                  ← time-cost monad

CslibTests/   ← integration tests; pattern to mirror in `tests/functors/carrier_as_proof_lean/`
```

---

## Pinned facts (re-check before relying on them)

- **Lean toolchain:** `leanprover/lean4:v4.30.0` (`lean-toolchain` file at the
  pinned commit `d0c137a`). This MATCHES `[mathlib4]`'s `v4.30.0` pin and
  what `scripts/setup_lean.sh` expects (`leanprover/lean4:v4.30.0`). Lean is
  famously version-locked — do not bump cslib without bumping mathlib4 +
  `setup_lean.sh` together.
- **Mathlib rev:** `c5ea00351c28e24afc9f0f84379aa41082b1188f` (from `lakefile.toml`
  at `d0c137a`). Cross-check against `references/repos/mathlib4/`'s pinned rev
  before relying on a Lake dep — they should match for a clean
  `lake exe cache get`.
- **`HasFresh` typeclass (`Cslib/Foundations/Data/HasFresh.lean`)** is the
  Lean-side analogue of the carrier's fresh-name need (UF + SymbolTable
  `intern`). If/when we lower symbols into Lean for a proof, this is the right
  typeclass to hand the lowered theory.
- **`LTS` is a plain `structure` with one field** `Tr : State → Label → State → Prop`.
  This is the simplest possible operational target — perfect for stating
  "rewrite step ⟹ LTS transition" lemmas on the carrier.
- **CLL `Proposition` is an `inductive` parameterised by an `Atom : Type u`** with
  all the standard connectives (⊗, ⅋, ⊕, &, !, ?, 1, 0, ⊤, ⊥) and `deriving
  DecidableEq, BEq`. `CutElimination.lean` is the substantive rewriting result.

---

## Adding cslib as a Lake dependency (when the time comes)

```toml
# lakefile.toml — pin to the v4.30.0 commit (NOT main; main is past v4.30)
[[require]]
name = "cslib"
scope = "leanprover"
rev = "d0c137a2e65bb13d906be55bcde4fecaa7972c0b"
```

Or for `lakefile.lean`:

```lean
require cslib from git "https://github.com/leanprover/cslib" @ "d0c137a2e65bb13d906be55bcde4fecaa7972c0b"
```

Then `lake update cslib`. Order of operations for `carrier_as_proof_lean`: add
the dep, write a tiny smoke-test that opens `Cslib.Foundations.Semantics.LTS`
and elaborates, gate it behind `EHYP_LEAN_LIVE=1` (the standard live
gate). Don't pull cslib into CI until the offline mathlib oleans cache is
proven sufficient — `scripts/setup_lean.sh` may need a parallel
`scripts/setup_cslib.sh` short-circuit.

---

## Alignment to e-hyp engine modules

| cslib module | e-hyp engine consumer | use |
|---|---|---|
| `Foundations/Semantics/LTS/Basic.lean` | `core/` (the EqSat loop) | a possible soundness statement: every WRITE step refines the underlying LTS |
| `Foundations/Semantics/LTS/Bisimulation.lean` | `functors/carrier_as_proof_lean/` | export "two e-classes are equal ⟹ bisimilar under the doctrine's reading" |
| `Foundations/Semantics/LTS/TraceEq.lean` | `theories/traced.py` (the traced doctrine) | a trace-equivalence target for traced-monoidal soundness |
| `Foundations/Syntax/Context.lean` + `Congruence.lean` | `rewrite/` | the congruence-closure machinery — mirror our hole-substitution semantics |
| `Foundations/Syntax/HasFresh.lean` | `core/_symbols.py` (SymbolTable + intern) | model carrier fresh-name semantics in Lean |
| `Foundations/Syntax/HasAlphaEquiv.lean` · `HasSubstitution.lean` | `rewrite/_trace.py` (the tracer) | binder-aware lowering if/when coarity-1 sees binders |
| `Foundations/Logic/InferenceSystem.lean` | `theories/<doctrine>.py` | sugar for stating doctrine axiom sets as inference systems |
| `Logics/LinearLogic/CLL/*` | `theories/{closed,rigid,compact_closed}.py` + `functors/carrier_as_proof_lean/` | the CLL target for the *resource-sensitive* reading of closed/rigid monoidal categories |
| `Languages/LambdaCalculus/LocallyNameless/*` | (future) coarity-1 binder fragment | if the term tracer ever needs to lower λ-terms with binders |
| `Foundations/Control/Monad/Free.lean` | `core/` (the WRITE log) | the free-monad presentation of a WRITE trace, if that's the right shape |
| `Algorithms/Lean/TimeM.lean` | (benchmarks; not in this repository) | time-cost monad for proven cost bounds on rewriting (speculative) |

---

## Don't

- Don't pull cslib *and* mathlib4 with inconsistent Lean toolchains — they
  must agree on the `lean-toolchain` file. The pinned cslib commit uses
  `v4.30.0`; cslib `main` has moved to `v4.31.0-rc1`, so check
  `references/repos/mathlib4/lean-toolchain` before re-pinning.
- Don't formalise into cslib *namespaces* — write our doctrine lemmas in an
  `Ehyp.*` namespace and `open Cslib` only where needed. Future cslib
  refactors will move things around (the README says "organisation … subject
  to change").
- Don't treat cslib as a substitute for mathlib4 in the algebraic doctrines.
  cslib's `CategoryTheory` coverage is intentionally minimal (it depends on
  mathlib for it). The split is: *algebraic structure → mathlib*, *operational
  / resource semantics → cslib*.
