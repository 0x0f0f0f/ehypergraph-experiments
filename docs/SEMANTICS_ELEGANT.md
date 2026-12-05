---
title: Enriched Directed Equality Saturation
---

## Enriched directed equality saturation

*The minimal definition. Rationale, grounding, and proofs live in `SEMANTICS.md`; reference keys are its §16. Statements marked **[shipped: …]** name the current specialisation of a generic construct; statements marked **[specialized]** are residues not yet generic.*

> **Status: research draft.** This document records the design of an experimental engine. Tags such as [VERIFIED]/[GROUNDED] (in `SEMANTICS.md`) record design intent and the sources consulted, not checked proofs. Soundness is established only for the cartesian, coarity-1 fragment with trivial enrichment. Known issues (details and pointers: `SEMANTICS.md`, *Status and known issues*):
>
> 1. Merging each output wire separately, together with hashconsing, gives the store cartesian semantics — unsound for generators with ≥2 outputs in non-cartesian doctrines (counterexample in a symmetric monoidal category with $b: I \to A \otimes A$, $m: A \otimes A \to B$: $(b;m) \otimes (b;m)$ and $(b \otimes b);\pi;(m \otimes m)$ get identified). Affected here: (I1), `rebuild`, P2–P3.
> 2. "Directed" saturation is not realised: union-find labels are group elements, so every edge is invertible and the relation is symmetric; directedness survives only in proof certificates and destructive mode. Affected here: the title, (I3), P10.
> 3. The "dimension ≤ 2 ⇒ every match is convex" argument misapplies a lemma about inclusions of molecules; the shipped per-rule convexity gate (`core/_convex.py::needs_convex_for_rule`) is a conservative approximation. Affected here: E-matching guard 2, P3.
> 4. Passages that put a quantale on the union-find pointer contradict the requirement that edge labels be invertible (this document keeps quantales off the pointer; see `SEMANTICS.md` §3.4, §12).
> 5. Completeness, least-fixpoint and order-independence claims are unproved once guards and canonizers are on. Affected here: Denotation, P4, P5.
> 6. The Lean export checks a placeholder theorem, and the live test only asserts that a boolean verdict comes back (it passes even when Lean rejects the script); the certificate fold is vacuous (all recorded labels are the identity). Affected here: `verify`.
> 7. Several doctrine presentations in `ehyp/theories/` are partial (see their module docstrings). Affected here: P8.
> 8. Box-holes are matched as named constants: `functors/diagram_carrier.py::_generator_op_sym` keys a `HoleBox('f', …)` on its name, so a schematic law over an arbitrary box (e.g. naturality) fires only on boxes literally named `f`; wire-holes are true pattern variables. Affected here: E-matching (patterns).

Fix a **doctrine presentation** $\mathfrak{D} = (\Sigma, \mathfrak{S})$: a set $\Sigma$ of generators $f : n \to m$ over wire sorts (a PROP presentation `[selinger]`), and structural laws $\mathfrak{S}$ (symmetry, copy/discard, Frobenius, duals, …). Terms are the coarity-1 fragment ($m = 1$).

Fix an **enrichment** $E = (G,\, h,\, Q_{\mathrm{uf}},\, \mathrm{add},\, W)$:

|  |  |  |
| --- | --- | --- |
| $G$ | a group | orientation / sign / colour on equality edges &nbsp; **[shipped: $\mathbb{Z}/2$, XOR]** |
| $Q_{\mathrm{uf}}$ | a group | value label on equality edges &nbsp; **[shipped: $\mathbb{Z}$, addition]** |
| $h$ | $-1$ or $\ge 0$ | truncation: forget witnesses ($-1$) vs record proofs ($\ge 0$) |
| $\mathrm{add}$ | $\mathsf{T}/\mathsf{F}$ | additive saturation vs destructive normalisation |
| $W$ | a supply `[fong-spivak]` | which of $\mathfrak{S}$ the doctrine supplies: $(\textsf{symmetric},\ \textsf{comonoid} \in \{\varnothing, \textsf{affine}, \textsf{cartesian}\},\ \textsf{frobenius} \subseteq \Sigma,\ \textsf{duals},\ \textsf{braided},\ \textsf{trace},\ \textsf{involutions},\ \textsf{colours\_on\_sign})$ |

$W$ derives, with no further input: the **canonizer ladder** $K_W$ (an ordered tuple of absorption passes — spider fusion iff $W.\textsf{frobenius} \neq \varnothing$, snake-yank iff $W.\textsf{duals}$, π-commute), the per-operator **leg-symmetry group** $G_{\mathrm{wire}}(f) \in \{S_n, 1, Z_n\}$, the **hashcons switch** ($\mathsf{off}$ iff $W.\textsf{comonoid} = \textsf{affine}$), and the **tier** $\in \{\textsf{SAFE}, \textsf{AMBER}, \textsf{RED}, \textsf{OUT}\}$ as the join of the contributions of $G$ and each canonizer. No operation below branches on a doctrine name. **[shipped: the $Z_n$ quotient is defined but no doctrine drives it, and it enters the proof witness, not the congruence key; a $B_n$ braided leg quotient is aspirational — a braid today rides the edge group $G$, not $G_{\mathrm{wire}}$]**

Let $\mathrm{Id}$ be a countable set of _wire ids_ and $\mathcal{V}$ a set of _values_ with a distinguished $\bot$ (id $0$).

**Definition (Cell).** A **cell** at grade $\ell$ is $c = f(a_1, \dots, a_n;\ b_1, \dots, b_m)[v]$ with $f \in \Sigma$, input boundary $\partial^- c = \vec{a} \in \mathrm{Id}^n$, output boundary $\partial^+ c = \vec{b} \in \mathrm{Id}^m$, and value $v(c) \in \mathcal{V}$ (default $\bot$). Grades stratify one store: $\ell = 1$ boxes over wires, $\ell = 2$ rules over grade-1 cells, $\ell = 3$ theories over rules. A classical e-node is the $\ell = 1$, $m = 1$, $v = \bot$ case.

**Definition (Carrier).** A **carrier** is a triple $G = (U, S, H)$ where

- $U$ is a $(G \times Q_{\mathrm{uf}})$-**labelled union-find** over $\mathrm{Id}$ `[zucker; zucker-2026-lifting-egraphs]`: besides $\operatorname{find}$ it maintains a root-relative label $\lambda : \mathrm{Id} \to G \times Q_{\mathrm{uf}}$, giving $\operatorname{canon} : \mathrm{Id} \to \mathrm{Id} \times G \times Q_{\mathrm{uf}}$, $\operatorname{canon}(a) = (\operatorname{find}(a), \lambda(a))$;
- $S$ is the _cell store_: one row per cell, sharded by $(\ell, n, m, f)$;
- $H$ is the _hashcons_: canonical cells $\rightharpoonup$ cell ids.

Notation ($g, g'$ range over $G \times Q_{\mathrm{uf}}$, written multiplicatively with identity $1$; the shipped groups are additive):

|                     |                                                                                                                              |
| ------------------- | ---------------------------------------------------------------------------------------------------------------------------- |
| enriched relation   | $a \approx_g b \iff \operatorname{find}(a) = \operatorname{find}(b)\ \wedge\ \lambda(a)\,\lambda(b)^{-1} = g$                |
| equality            | $a \equiv b \iff a \approx_1 b$ &nbsp; (identity label; $\operatorname{find}$ alone does **not** decide equality)            |
| leg canonicalization| $\vec{a}{\downarrow_f} \;=\; [\operatorname{canon}(a_1), \dots, \operatorname{canon}(a_n)]$ quotiented by $G_{\mathrm{wire}}(f)$ (multiset-sort for $S_n$, identity for $1$, cyclic-min for $Z_n$) |
| signature           | $\operatorname{sig}(c) = \bigl(f,\ m,\ \partial^-c{\downarrow_f},\ v(c)\bigr)$ &nbsp; (when hashcons is off, also $c$'s own id — suspending congruence) |
| cell congruence     | $c_1 \simeq c_2 \iff \operatorname{sig}(c_1) = \operatorname{sig}(c_2)$                                                       |
| liveness            | cells are append-only; congruence duplicates are marked **dead** (invisible to matching and extraction), never removed        |
| program/datum       | cells lowered from rule patterns are **program**; the rest are **datum**; matching scans datum only                           |

Each e-class carries a $(G \times Q_{\mathrm{uf}})$-torsor of labels: any two members have a well-defined relative label, so one relation $\approx_g$ simultaneously encodes equality ($g = 1$) and a Hadamard/colour twist ($\sigma \neq 1$). Reading of the coordinates: $\sigma \in G$ is colour/crossing-parity (a Hadamard is a $\sigma$-nontrivial edge), $v \in Q_{\mathrm{uf}}$ is an invertible value label; spider phases are cell values $v(c)$ (below), not edge labels — a rule firing always asserts the identity label.

**The one-object reading (wire ≡ spider = UF vertex).** Every generator is a vertex — an e-class of its ordered leg-darts; the cell row *is* that vertex ($\text{vertex} + \text{rank} \cong \text{row}$); a wire is a degree-2 vertex; a value-free $(1,1)$ generator in $W.\textsf{frobenius}$ *is* a wire (lowered as a bare $\approx_\sigma$ edge, no cell); an opaque box is the degenerate configuration ($G_{\mathrm{wire}} = 1$, not fused). Fusion is semantically vertex union — realised by $K_W$ as node-merge (below); never as a union of legs-as-wires, which erases phase and wire multiplicity and is unsound.

### Invariants

**(I1) Congruence invariant.** $\simeq$ implies leg-wise output equality:
$$c_1 \simeq c_2 \;\Longrightarrow\; \partial^+ c_1[j] \equiv \partial^+ c_2[j] \quad \forall j \le m,$$
witnessed, when $G_{\mathrm{wire}}$ reorders, by the input pairing $\textsf{leg\_perm}$ that aligned the two signatures. **[specialized: output legs are paired positionally; output-leg symmetry of fused spiders is closed by a separate cocommutative boundary check at the verdict layer, not inside (I1)]**

**(I2) Hashcons invariant.** $H$ is injective on live canonical cells; the key of a grade-1 cell is $(f, n, m,\ 2{\cdot}\operatorname{find} + \sigma$ per leg of $\partial^-$ **and** $\partial^+,\ v(c))$ — σ-aware, so $f(x)$ and $f(H \cdot x)$ never collapse. $H$ hashconses **rows**; the functional dependency $(f, \partial^-) \Rightarrow \partial^+$ is (I1)'s job, restored by `rebuild`, not `add`'s.

**(I3) Label coherence.** Every asserted relation is an edge labelled in $G \times Q_{\mathrm{uf}}$; $\operatorname{canon}$ composes labels root-ward, path compression re-bases them; hence $\approx$ is a $(G\times Q_{\mathrm{uf}})$-groupoid: $a \approx_g b \wedge b \approx_{g'} c \Rightarrow a \approx_{gg'} c$, and $a \approx_g b \Rightarrow b \approx_{g^{-1}} a$. **[specialized: asserting $a \approx_g b$ on an already-merged pair is a silent no-op — a conflicting label is not detected at union time; soundness rests on $\equiv$ demanding the identity label and on the matcher's label guards]**

**(I4) Absorption invariant.** The store is a mutual fixpoint of $K_W$ and `rebuild`: no canonizer pass and no congruence pass makes progress. The laws in $\mathfrak{S}$ supplied by $W$ hold *by construction* of this fixpoint (they are never fired as rules); the laws not supplied remain ordinary rewrite rules.

Operations may break (I1)–(I4) transiently; `rebuild` and the ladder restore them.

### Denotation

A **representation** of a $\Sigma$-diagram $d : n \to m$ in $G$ is a homomorphism $\varphi$: wires of $d$ to $\mathrm{Id}$, boxes of $d$ to live datum cells, preserving op and value, legs pairwise up to $\equiv$ and up to $G_{\mathrm{wire}}$, boundary landing in the given classes. $T(\vec a; \vec b) = \{\, d \mid \exists \varphi \text{ with boundary } (\vec a; \vec b)\,\}$. On the coarity-1 fragment this unfolds to the classical least fixed point
$$T(f(\vec a; b)) = \{ f(t_1, \dots, t_n) \mid t_i \in T(a_i) \}, \qquad T(a) = \bigcup\,\{\, T(c) \mid c \text{ live}, \ \partial^+c = [b],\ b \equiv a \,\}.$$
$T$ is closed under the structural congruence generated by $\mathfrak{S}(W)$: fused, yanked, and absorbed forms represent the same diagrams. Non-boundary wires are monogamous (one producer, one consumer) except across $W.\textsf{frobenius}$ vertices `[bonchi-i; bonchi-ii]`.

### Cell values

$v(c)$ is an interned analysis datum (e.g. a phase $\alpha \in \mathbb{Q}/2\mathbb{Z}$ on a spider $Z(n,m,\alpha)$). It is part of $\operatorname{sig}$ and of $H$'s key — distinct-value cells are distinct classes — and fusion composes it ($\alpha + \beta$), unlike a classical e-class analysis, which joins in a semilattice and never separates classes. The classical analysis is recovered as a read-only overlay; the cost quantale of extraction is likewise an overlay and **never** rides the union-find (a quantale has no inverses; $Q_{\mathrm{uf}}$ on the pointer must be a group).

---

## Algorithms

**`canon`$(a)$** — walk parent pointers to the root, composing $(\sigma, v)$ along the way; path-compress, re-basing each traversed label to the root. Returns $(r, \sigma, v)$ with $a \approx_{(\sigma,v)} r$. With trivial enrichment the label columns are constant and this reduces to plain `find` (amortised inverse-Ackermann).

**`assert_eq`$(a, b, g)$** — assert $a \approx_g b$

1. $(r_a, g_a) \leftarrow \operatorname{canon}(a)$; $(r_b, g_b) \leftarrow \operatorname{canon}(b)$
2. if $r_a = r_b$: return _(no-op; see (I3) mark)_
3. link the smaller root under the larger; store on the new edge the unique label making root-relative labels consistent: $g_{\text{edge}} = g_a^{-1}\, g\, g_b$ oriented by which root sank _(union by size)_

**`add`$(c)$** — intern a cell; returns its id

1. $c \leftarrow$ key of $c$ under (I2) (canonicalise both boundaries, σ-aware)
2. if $c \in H$: return $H(c)$
3. append a row to $S[\ell, n, m, f]$; $H[c] \leftarrow$ its id; return it

Fresh output wires, when the caller has none (a rule RHS introducing intermediates), are minted from $U.\textsf{fresh}$ **before** `add` — the tgd/existential case `[suciu; lyon-chase]`.

**`merge`$(a, b, g)$** $=$ `assert_eq`$(a, b, g)$; seed the rebuild worklist with every cell whose $\partial^-$ meets the merged class (the use-list, egg's `parents`).

**`rebuild`$()$** — restore (I1)–(I2), seminaive `[suciu]`

1. while the worklist is non-empty, per grade (low to high):
   1. bucket the drained cells by $\operatorname{sig}$ (batched $\operatorname{canon}$ per shard)
   2. for each bucket $\{c_1, c_2, \dots\}$ with $\ge 2$ live members, for each $c_i$ ($i > 1$):
      - $\textsf{leg\_perm} \leftarrow$ the input pairing $c_1 \sim c_i$ under $G_{\mathrm{wire}}(f)$
      - for $j \le m$: if $\partial^+c_1[j] \not\equiv \partial^+c_i[j]$: `merge`$(\partial^+c_1[j], \partial^+c_i[j], 1)$, recording a $\textsf{CONGRUENCE}$ edge with $\textsf{leg\_perm}$ when $h \ge 0$
      - mark $c_i$ dead (keep one live datum representative; program cells and grade $\ge 2$ cells are never killed)
   3. propagate merges up-grade through use-lists

**`canonize`$()$** — run $K_W$'s rungs in order, each in place and additively (absorbed cells stay live for congruence), iterating the whole ladder until a monotone state key (#cells, #non-root wires) stabilises. The main rung, **spider fusion** (present iff $W.\textsf{frobenius} \neq \varnothing$):

1. index live cells of the fusable ops; form connected components along internal wires ($\partial^+$ of one meeting $\partial^-$ of another, same op, $\sigma$-compatibly)
2. for each component of $\ge 2$ cells: `add` ONE fused cell — external legs as boundary, cell values composed ($\alpha + \beta$) — never unioning boundary wires
3. same-colour self-loops drop (scalar-free); a cross-colour ($\sigma$-twisted) self-loop is **kept** (it is Hopf/antipode data); a value-free $(1,1)$ fusable cell is spliced to a bare wire: `assert_eq`$(\partial^-, \partial^+, 1)$

`canonize` and `rebuild` interleave to their mutual fixpoint (a congruence merge can connect two fusable regions and vice versa); both are monotone in the state key, hence terminating.

---

## E-matching

A **pattern** is a rule LHS: grade-1 program cells over pattern-variable wires (the wires shared between the rule's two sides — the DPO interface $K$ `[bonchi-ii]`). A **match** is a binding $\mu : \text{pattern wires} \to \mathrm{Id}$ such that every pattern cell has a live datum cell with the same op, legs joined pairwise on $\operatorname{canon}$ roots, quotiented by $G_{\mathrm{wire}}$. Equivalently, relationally `[zhang-2022-relational-e-matching]`: each shard is a relation $R_{f}^{n,m} \subseteq \mathrm{Id}^{n+m} \times \mathcal{V}$ and a pattern is a conjunctive query over the $R_f$, joined on shared variables — evaluated bottom-up with backtracking, or by a worst-case-optimal join.

Three guards filter the raw homomorphisms; each reads only $E$:

1. **label soundness** — the redex's relative $\sigma$-signature between its boundary wires must equal the pattern's (a colour-blind join must not fire a cross-colour rule on a monochrome redex), and value variables must bind (an unbindable phase is a sound under-fire);
2. **convexity** — the matched redex must be a convex (path-induced) sub-diagram: contract it and test acyclicity, $O(V{+}E)$. **[shipped: a conservative per-rule gate (`core/_convex.py::needs_convex_for_rule`) runs the test for every rule at $\textsf{RED}/\textsf{OUT}$, for $\textsf{AMBER}$ rules whose LHS is not strongly connected `[bonchi-ii]`, and never at $\textsf{SAFE}$; no dimension bound makes the test unnecessary (known issue 3)]** **[specialized: the shipped redex set over-approximates by taking all cells touching the matched root classes]**
3. **variadic ops** — a fusable spider is matched at every arity through a per-port (tall) view of its shard. **[specialized]**

E-matching is NP-hard in the pattern (repeated variables), and matching modulo a Frobenius supply is sub-hypergraph isomorphism, NP-hard in general `[bonchi-ii]`.

---

## Equality saturation

A rewrite rule is $r : L \xrightarrow{\ } R$ with a shared boundary; $\operatorname{Vars}(R) \not\subseteq \operatorname{Vars}(L)$ is permitted (fresh RHS wires = existentials/tgds). A rule is itself a grade-2 cell $(\text{src} = \text{roots of } L,\ \text{tgt} = \text{roots of } R)$; a theory $T$ is a grade-3 cell whose $\partial^+$ lists its rules — the store is **homoiconic**: program, datum, and proof are one store, distinguished by grade, and a theory can be saturated as data (meta-saturation `[guiraud; coherent-tietze]`).

**`saturate`$(d, T, E, \textsf{fuel})$**

1. $G \leftarrow \varnothing$; lower $d$ (datum) and $T$ (program); $H$'s switch $\leftarrow W$
2. `canonize`$()$; `rebuild`$()$ _(a law absorbed by $K_W$ or closed by congruence alone is proved **silently**, zero firings)_
3. repeat until no merge, goal, or fuel:
   1. _(READ, on the round-start store)_ $\mathcal{M} \leftarrow \{ (r, \mu) \mid r \in T,\ \textsf{mask}(r),\ \mu \in \textsf{ematch}(G, L_r) \text{ passing the guards} \}$
   2. _(WRITE)_ for $(r, \mu) \in \mathcal{M}$:
      - instantiate $\mu(R_r)$: mint fresh wires for RHS-only intermediates, `add` its cells
      - for each boundary leg $j$: if $\partial^+\mu(L_r)[j] \not\equiv \partial^+\mu(R_r)[j]$: `merge`$(\cdot, \cdot, 1)$ — a firing asserts the **identity** relation; colour and phase live in the endpoints' canon, not on the rewrite edge — recording an $\textsf{APPLY}(r, \mu)$ edge when $h \ge 0$
   3. `canonize`$()$; `rebuild`$()$
4. return $G$

$\textsf{mask} : T \to \{0,1\}$ selects which rules fire this round; scheduling policies (backoff, learned, Foresight-style `[foresight]`) are mask reweightings, not loop control. The goal predicate makes the loop a prover: stop the moment $a \equiv b$ holds — termination on divergent (associativity/AC) theories without saturating them.

**Destructive mode** ($\mathrm{add} = \mathsf{F}$): the same READ, but each firing *replaces* — the redex cells are marked dead and the store stays monogamous, a single current term per class; the canonizers run their destructive form. This is Knuth–Bendix-style reduction `[schifferer-2026-augmenting-knuth-bendix]`; it trades P5 (order independence) for a normal form.

---

## Proof certificates

When $h \ge 0$, every merge records an edge in a **proof forest** (no path compression — the tree is the proof): $\textsf{APPLY}(a, b, g, r, \mu)$ for a firing, $\textsf{CONGRUENCE}(a, b, c_1, c_2, \textsf{leg\_perm})$ for an (I1) merge, $\textsf{DEFINITION}$ for a canonizer absorption. $\textsf{explain}(a, b)$ extracts from the forest a **certificate**: a finite DAG over the five live opcodes $\{\textsf{REFL}, \textsf{TRANS}, \textsf{APPLY}, \textsf{CONGRUENCE}, \textsf{DEFINITION}\}$, each node carrying its label $g \in G \times Q_{\mathrm{uf}}$ ($\textsf{INJECTIVE}$, $\textsf{ABSURD}$, $\textsf{CASES}$ are reserved opcodes and are rejected by `verify`).

**`verify`$(\pi, a \approx_g b)$** — store-free: fold the labels along the DAG, composing in $G \times Q_{\mathrm{uf}}$ ($\textsf{TRANS}$ composes, symmetry inverts, $\textsf{CONGRUENCE}$ recurses into its children pairing legs by the recorded $\textsf{leg\_perm}$); accept iff the folded label equals $g$ and every leaf is well-formed. **This fold is vacuous while all recorded labels are the identity** — every shipped recording site (firings, congruence, canonizer absorptions) stores $(0, 0)$, so in practice `verify` checks the chaining of endpoints and the well-formedness of leaves, not labels. A certificate re-checks with no access to the carrier that produced it `[wang-completeness]` — the same group fold as `canon`, on a different carrier. Independently, each $\textsf{CONGRUENCE}$ leaf is *re-derivable* against a store: equal op, equal value (a cocommutative witness with $v_1 \neq v_2$ is rejected), canon-equal inputs under $G_{\mathrm{wire}}$ — verification never trusts the verdict that produced the proof. $\textsf{DEFINITION}$ leaves from a canonizer are expandable into explicit sub-proofs by inverting the absorption (opaquify the structural generators, re-prove under the relevant sub-theory); non-convergence of the expansion falls back to the label fold. **[specialized: expansion completeness is a policy, not a theorem]**

Truncation: at $h = -1$ the forest is simply not allocated; parallel witnesses collapse ($\pi + \pi = \pi$) and the engine is classical eqsat. At $h \ge 0$ witnesses are kept distinct — proof-relevant congruence closure. One dial, nothing else changes `[ttt; coherent-tietze; e-hyp]`.

---

## Extraction

Given $k : \Sigma \to \mathbb{R}_{\ge 0}$, extraction is the classical Bellman fixpoint over live datum cells — $c[a] \leftarrow \min\,(k(f) + \sum_i c[\operatorname{find}(a_i)])$ over cells with an output in $a$'s class — followed by unfolding $\textsf{best}$ into a diagram: a fused vertex re-emits one generator, its legs ordered by $G_{\mathrm{wire}}$ (multiset legs re-sorted, exact legs in row order), colour read off $\sigma$, value off $v(c)$. **[specialized: the shipped unfolding is partial — the term-path extractor emits row-order legs and op-symbol boxes; uniform σ/v re-emission is the definition, not yet the code]** The round-trip law $\textsf{extract}(\textsf{lower}(d)) \cong d$ (up to $\mathfrak{S}(W)$) is the stated conformance contract of the two boundary functors. **[specialized: the shipped round-trip test is shape-level, not a full isomorphism check]**

Generalisations by re-choosing the overlay quantale: tropical $(\min, +)$ is the above; $([0,1], \times)$ under $-\log$ gives differentiable extraction `[smoothe]`; $\{0,1\}$ on **rule** cells is the READ mask (scheduling and extraction are one `value` overlay, read on different cells). DAG cost and non-local objectives are NP-hard as classically. Pointed at *proof* cells instead of datum cells, the same fixpoint extracts the minimal certificate.

---

## Properties

**P1 (Compactness).** $|T(\vec a; \vec b)|$ can be exponential in $|G|$, infinite with cycles. Absorption compounds this: one fused vertex represents every association/permutation of its fusion tree.

**P2 (Congruence closure modulo the doctrine).** A carrier satisfying (I1)–(I4) represents exactly the closure of the performed merges under congruence **and** under $\mathfrak{S}(W)$: the supplied structural laws hold by construction (silently), the rest by saturation. Setting $W = \varnothing$ recovers plain congruence closure.

**P3 (Soundness).** If $a \approx_g b$ after `saturate` then $\mathfrak{S}(W) \cup T \vdash t_1 = g \cdot t_2$ for all $t_1 \in T(a)$, $t_2 \in T(b)$ — equational logic of the doctrine, enriched: the label is part of the judgment ($g$-twisted equality). When $h \ge 0$ the certificate is the derivation, machine-checkable store-free. Topological soundness of matches rests on the convexity guard (E-matching guard 2), not on a dimension bound; the columnar reading is faithful on the dimension-wise acyclic (Steiner) tiers `[hk-book]`.

**P4 (Completeness at saturation).** If `saturate` reaches a fixpoint on a $\textsf{SAFE}/\textsf{AMBER}$ doctrine, $\equiv$ decides $\mathfrak{S}(W) \cup T \vdash t_1 = t_2$ on the represented terms — the carrier is the free model / the chase / a left Kan extension `[suciu; lyon-chase]`. At $\textsf{RED}$ (Frobenius/ZX) completeness is budget-conditional; at $\textsf{OUT}$ (braided) saturation diverges and no completeness is claimed. **[specialized: cocommutative-output closure at the verdict layer, cf. (I1)]**

**P5 (Order independence).** Additive mode only: WRITE never deletes, the match set is snapshotted per round, and the least fixpoint is order-independent `[suciu]`. Destructive mode surrenders this by design.

**P6 (Non-termination).** Saturation need not terminate (AC alone suffices). Guards: fuel; the goal predicate (a prover halts the moment the goal is congruent); weak term acyclicity of the tgd rules implies polynomially many rounds `[suciu]`. The archetypal divergence $\mathrm{id} \to \sigma;\sigma^{-1}$ is the $\textsf{OUT}$ tier.

**P7 (Deferred rebuilding).** Merges batch; congruence is restored seminaively per round through per-grade worklists and use-lists, as in egg's deferred rebuilding.

**P8 (Complexity = the doctrine ladder).** The tier is the join of the enrichment's contributions, never a doctrine name:

| tier | doctrines | equality decided by | hardness |
| --- | --- | --- | --- |
| $\textsf{SAFE}$ | cartesian, markov, monoidal | congruence closure / exchange | PTIME |
| $\textsf{AMBER}$ | symmetric, compact, pivotal, traced | convex DPOI match | PTIME (left-connected); NP-hard general |
| $\textsf{RED}$ | Frobenius, ZX (drop monogamy) | sub-hypergraph iso + phase | NP-hard match `[bonchi-ii]` |
| $\textsf{OUT}$ | braided, ribbon ($\sigma^2 \neq 1$) | 3-d isotopy | unknot-hard; diverges `[delpeuch-vicary]` |

Termination of saturation is R.E.-complete in general `[suciu]`.

**P9 (Degeneration).** With $E$ trivial ($G = Q_{\mathrm{uf}} = 1$, $h = -1$, $\mathrm{add} = \mathsf{T}$, $W \supseteq \textsf{cartesian comonoid}$) every construct above collapses to the classical definition: $\approx_1$ is $\equiv$, $\operatorname{sig}$ is $(f, \operatorname{find}(\vec a))$, `canon` is `find`, the label columns are constant and the folds are identities — the carrier reduces to the classical e-graph, and classical eqsat is the coarity-1 point of this definition.

**P10 (Truncation).** $h$ is propositional truncation of the witness type: $h = -1$ forgets how (classical eqsat), $h \ge 0$ keeps the witness cell (proof-producing rewriting); the two engines are one calculus at two truncation levels `[ttt; coherent-tietze]`.

**P11 (Homoiconicity).** Rules are grade-2 cells, theories grade-3 cells, proofs forest edges over the same ids: one store is program, datum, and proof; `apply` is homoiconic-in, homoiconic-out, and a theory is itself saturable data.

**P12 (One object).** Wire ≡ spider = UF vertex: boxes, spiders, and wires are one enriched object configured by $E$ — colour on $\sigma$, phase on $v$, leg-order by $G_{\mathrm{wire}}$, mergeability from $W$ — with no hardcoded case; the columnar row and the fused node-merge are storage realisations of the vertex and its union, interchangeable without effect on P2–P4.

---

## References

Keys resolve in `SEMANTICS.md` §16; short forms: `[hk-book]` Hadzihasanovic, *Combinatorics of higher-categorical diagrams* (2024) · `[zucker]` Zucker, *E-graphs modulo theories via bottom-up e-matching* (2025) · `[zucker-2026-lifting-egraphs]` Zucker (EGRAPHS 2026) · `[suciu]` Suciu–Wang–Zhang, *Semantic foundations of equality saturation* (ICDT 2025) · `[lyon-chase]` Lyon–Ostropolski-Nalewaja (KR 2023) · `[bonchi-i; bonchi-ii]` Bonchi et al., *String diagram rewrite theory I–II* (2022) · `[delpeuch-vicary]` Delpeuch–Vicary (2021) · `[zhang-2022-relational-e-matching]` Zhang et al. (POPL 2022) · `[e-hyp]` Tiurin et al. (2024) · `[ttt]` Chu–North, *Twisted type theory* (2026) · `[coherent-tietze]` Mimram–Oleon (FSCD 2025) · `[guiraud]` Guiraud et al., *Polygraphs* (2023) · `[wang-completeness]` Wang (2025) · `[fong-spivak]` Fong–Spivak, *Supplying bells and whistles* (2019) · `[schifferer-2026-augmenting-knuth-bendix]` Schifferer et al. (EGRAPHS 2026) · `[foresight]` Van der Cruysse et al. (2026) · `[smoothe]` (ASPLOS 2025) · `[selinger]` Selinger (2011).
