---
type: paper
key: zeilberger-2015-linear-lambda-trivalent-maps
title: "Linear lambda terms as invariants of rooted trivalent maps"
authors: [Zeilberger]
year: 2015
venue: "J. Functional Programming 26 (2016), e21"
arxiv: "1512.06751"
doi: "10.1017/S095679681600023X"
url: "https://arxiv.org/abs/1512.06751"
slug: linear-lambda-trivalent-maps
summary: >
  A conceptual account of the size-preserving bijection (Bodini–Gardy–Jacquot)
  between α-equivalence classes of closed linear λ-terms and rooted trivalent
  maps on oriented surfaces, generalised to terms-with-free-variables ↔
  maps-with-boundary. Linear λ-terms are read as string diagrams for
  endomorphisms of a reflexive object in an smc (bi)category; the forgetful
  map (erase @/λ labels + wire orientations) sends a term to a map, and a
  Tutte-style root-deletion recurrence inverts it, making the term a complete
  topological invariant of its map. Indecomposable terms ↔ bridgeless maps;
  Klein-four typing reformulates the Four Color Theorem.
consult_for: >
  The canonical "linear λ-terms ARE string diagrams" dictionary: @/λ as the two
  generators of a reflexive object, η/β as the two oriented rewrite rules, and
  proof-net correctness criteria as the reason not every diagram is a term —
  i.e. the coarity-1 λ-fragment and its doctrine, with a combinatorial-map
  carrier and a worked SMC-bicategory soundness/completeness statement.
---

# Linear lambda terms as invariants of rooted trivalent maps

**Cite as:** Zeilberger (2015/2016), *Linear lambda terms as invariants of rooted trivalent maps* · **arXiv:** [1512.06751](https://arxiv.org/abs/1512.06751) · **doi:** 10.1017/S095679681600023X (JFP "Theoretical Pearls") · **Source:** see `SOURCE.md`

## TL;DR

There is a size-preserving bijection between α-equivalence classes of **closed linear λ-terms** and isomorphism classes of **rooted trivalent maps** on compact oriented surfaces (Bodini–Gardy–Jacquot). Zeilberger gives a conceptual proof: draw a linear λ-term as a **string diagram** (a notation for an endomorphism of a *reflexive object* in a symmetric-monoidal-closed bicategory), then the "easy" direction is a **forgetful functor** — erase the @/λ distinction and the wire orientations — landing on a rooted trivalent map. The "hard" direction inverts it by a **Tutte-style root-deletion recurrence**, reconstructing the term, so a linear λ-term is a *complete topological invariant* of its map. Two payoffs: indecomposable terms (no closed proper subterm) ↔ **bridgeless** maps, and a Klein-four-group typing discipline reformulates the **Four Color Theorem** as "every planar indecomposable linear λ-term has a proper 3-typing".

## When to consult this paper

Concrete situations in *this* project:

- **The coarity-1 fragment as a doctrine.** `ARCHITECTURE.md` states "terms = the coarity-1 fragment of the one carrier." This paper is the clean statement of what the *linear* coarity-1 fragment looks like as a string-diagram theory: **two generators** `@ : U → U⊗U*` and `λ : U⊗U* → U`, **two rewrite 2-cells** η and β, and the smc-closed structure that makes them a reflexive object. If we ever stand up a `theories/linear_lambda.py`, this is the spec for its generators + rules.
- **Why not every diagram is a term.** "Not every physical combination of @-nodes and λ-nodes represents a linear λ-term" — the proof-net **correctness-criterion** phenomenon. Directly relevant to any matcher/extractor that must reject ill-formed coarity-1 diagrams: the legal diagrams are exactly the 1-cells `U^⊗k → U` realisable in the *non-compact-closed* presheaf bicategory `K_Λ` (Claim 4.3).
- **A homoiconic carrier for terms = a permutation pair.** A rooted trivalent map is a transitive `T = ⟨v,e | v³=e²=1⟩`-set with one v-fixed root and k e-fixed boundary darts (Defn 5.1). That is an *int64-SoA-friendly* encoding of a linear λ-term: two permutations `v,e` on a dart set `M`. Worth remembering when thinking about compact carriers for the λ-fragment.
- **Soundness/completeness template.** Claims 4.2/4.3 are a worked "interpret syntax as 1-cells, respect α/β/η" statement — the shape of a per-doctrine `assert_sound` argument.

## Key contributions

1. **Generalised bijection.** Closed linear λ-terms ↔ classical rooted trivalent maps becomes: **linear λ-terms with k free variables ↔ rooted trivalent maps with a boundary of k free edges** (Thm 6.1, Cor 6.2). Both families share the generating function of eqn (2).
2. **String-diagram reconstruction.** Linear λ-terms are endomorphisms of a reflexive object in an smc *bicategory* (Defn 4.1); the folklore "syntactic tree / proof-net" diagrams are the compact-closed string-diagram notation for these 1-cells (§4).
3. **Forgetful map + Tutte inverse.** Term → map is "erase @/λ + orientations" (Prop 5.3); map → term is root-deletion recurrence (Thm 6.1) — the term is a *complete invariant*.
4. **Indecomposable ↔ bridgeless** (Prop 7.3) and the resulting enumeration (Prop 7.5, OEIS A062980 / A000309).
5. **4CT reformulation** via Klein-four typing (Thm 7.7).

## Method

### Maps as permutation pairs

A combinatorial map is a pair of permutations `v, e` on a dart set `M`: `e` a fixed-point-free involution (gluing darts into edges), `v` the counter-clockwise cyclic order of darts around each vertex; face permutation `f = (ev)^{-1} = v^{-1}e`. Genus from Euler–Poincaré: `c(v) − c(e) + c(f) = 2 − 2g`.

**Trivalent map** (Defn 2.3): a transitive `T`-set with `v,e` fixed-point-free, where

```
T  ≝  ⟨ v, e | v³ = e² = 1 ⟩          (≅ PSL(2,ℤ), the modular group)
```

**Rooted trivalent map with boundary** (Defn 5.1) — the generalised notion that makes the bijection clean:

> For a `T`-set `M`, `fix_g(M) ≝ { x ∈ M | g*x = x }`. A rooted trivalent map with boundary is a transitive `T`-set `M` with a distinguished `r ∈ M` and a list of distinct `x₁,…,x_k ∈ M` such that `fix_v(M) = {r}` and `fix_e(M) = {x₁,…,x_k}`. The v-fixed point `r` is the **root**, the ordered e-fixed points are the **boundary** `Γ(M)`, and `k` is the **degree** of the boundary. Degree 0 = **closed**.

The trivial map (singleton `M={x}`, `r=Γ=x`) is the unit `•`.

### Linear λ-terms

Contexts are *ordered* lists of distinct variables; the type-free judgment `Γ ⊢ t` (eqn (1)) has the var/app/abs rules plus an **exchange** rule on the right. The two-variable EGF `L(z,x) = Σ t_{n,k} xᵏ zⁿ / k!` (with `t_{n,k}` = # α-classes of size n with k free vars) satisfies the **functional-differential equation**

```
L(z,x) = x + z·L(z,x)² + z·(∂/∂x) L(z,x)        (2)
```

The three summands are var / app / abs; the ∂/∂x term reflects the exchange rule (EGF in x). `L(z,0) = z + 5z³ + 60z⁵ + 1105z⁷ + … ` (OEIS **A062980**) counts closed linear λ-terms = rooted trivalent maps.

### Reflexive object → string diagrams (§4)

A **reflexive object** in an smc bicategory `K` (Defn 4.1) is an object `U` with an adjunction to its internal endomorphism object `V = U ⊸ U`: a pair of 1-cells

```
U  --@-->  V        (@ : U → V,  V = U ⊸ U)
U  <--λ--  V        (λ : V → U)
```

with `K(X⊗U, U) ≅ K(X, V)` natural in X, plus 2-cells `η : 1_U ⇒ λ@` and `β : @λ ⇒ 1_V` satisfying the **zig-zag identities** `(λβ)∘(ηλ) = 1_λ` and `(β@)∘(@η) = 1_@`. (These two 2-cells are drawn in the source as `xy` pasting diagrams, not TikZ.)

**Soundness (Claim 4.2):** any linear λ-term `(Γ,t)` with `Γ = x₁,…,x_k` is a 1-cell `⟦t⟧ : U^⊗k → U`, and the interpretation respects α-equivalence, β-reduction, η-expansion.

In a **compact closed** bicategory `U ⊸ U ≅ U ⊗ U*`, so `@ : U → U⊗U*` and `λ : U⊗U* → U` are drawn (reading down the page) as the two trivalent nodes, with oriented wires distinguishing `U` from its dual `U*` (§4; TikZ in `src/trivalinlam-jfp-final.tex`, with a local `->-` midpoint-arrow style).

The **2-cells become oriented rewrite rules**, which is the picture for treating the λ-fragment as a rewrite theory (§4):

- **η** rewrites a bare `U` wire into `@` stacked over `λ`, with the two side wires bent back into a loop (identity on `U` expands to `λ@`).
- **β** rewrites `λ` stacked over `@` into two straight, oppositely oriented wires.

Wire names (Mairson): clockwise around `@` = **function** (in, top), **argument** (in), **continuation** (out); counter-clockwise around `λ` = **root** (out, bottom), **parameter** (out), **body** (in).

**Completeness (Claim 4.3):** there is an smc bicategory `K_Λ` with reflexive object `U` s.t. every 1-cell `U^⊗k → U` is `⟦t⟧` for a unique-up-to-α linear λ-term, and a 2-cell `⟦t₁⟧ ⇒ ⟦t₂⟧` iff `t₁` rewrites to `t₂` by βη. The construction is a presheaf bicategory `[Cᵒᵖ, Cat]` (0-cells = contexts, 1-cells = term tuples, 2-cells = rewrites) with smc structure by **Day convolution**; `U` = representable at the singleton context. **`K_Λ` is *not* compact closed** — which is exactly why not every @/λ combination is a legal term (proof-net correctness criteria).

### Term → map (forgetful, §5)

Take the string diagram (k incoming wires, 1 outgoing), turn each `@`/`λ` into a trivalent vertex **keeping the cyclic order of wires**, attach a univalent vertex to the outgoing root wire, forget orientations. Result: a rooted trivalent map with boundary of degree k and `p+q` vertices (Prop 5.3). (`I = λx[x]` maps to the trivial map, handled by the boundary generalisation.)

### Map → term (Tutte recurrence, §6)

Decide each vertex's label by **root incidence**: look at the trivalent vertex incident to the root — **if deleting it disconnects the graph it is an `@`**, otherwise a `λ`. Re-root the resulting submap(s) (an `@` splits into `M₁ + M₂`; a `λ` peels one boundary edge off `M₁`) and recurse to the trivial map. The decomposition trace reconstructs the **unique** linear λ-term whose underlying map is `M` (Thm 6.1). Examples: `B = λx[λy[λz[x(yz)]]]` and `C = λx[λy[λz[(xz)y]]]` are the **planar** and **toric** rooted embeddings of `K₄`; a Petersen-graph embedding gives `λa[λb[λc[λd[λe[a(λf[c(e(b(d(f))))])]]]]]`.

### Indecomposable terms and 4CT (§7)

A term is **decomposable** if it has a closed proper subterm, else **indecomposable** (Defn 7.2). **Prop 7.3:** a closed rooted trivalent map is bridgeless iff its term is indecomposable. Enumeration (Prop 7.5):

```
L_ind(z,x) = x + z·(L_ind(z,x) − L_ind(z,0))² + z·(∂/∂x) L_ind(z,x)     (6)
L_ind(z,0) = z + 2z³ + 20z⁵ + 352z⁷ + 8624z⁹ + 266784z¹¹ + …          (bridgeless, any genus)
```

Planar analogues (7),(8) give `P_ind(z,0) = z + z³ + 4z⁵ + 24z⁷ + … ` = bridgeless **planar** trivalent maps (Tutte 1962, OEIS **A000309**).

**4CT reformulation.** By Tait, 4-colouring faces of a bridgeless planar map ⟺ proper **3-edge-colouring** with colours `{R,G,B}` s.t. every vertex sees all three. Type linear λ-calculus with implication rules (eqn (9)); restrict types to the **Klein Four Group** `𝕍 = {1,R,G,B}` (every element self-inverse, abelian) interpreting `X ⊸ Y = Y·X⁻¹ = XY`. A **3-typing** is a derivation `⊢_𝕍 t : Y`; it is **proper** if no proper subterm gets type `1`.

> **Theorem 7.7 (Reformulation of 4CT).** Every planar indecomposable linear λ-term has a proper 3-typing.

The wire-type diagram conditions are: around `@`, function `X⊸Y` / continuation `Y` / argument `X`; around `λ`, root `X⊸Y` / parameter `X` / body `Y` (ll. 1582–1605). Worked: `B : (β⊸γ)⊸((α⊸β)⊸(α⊸γ))`, instantiate `α=R, β=B, γ=G` for a proper 3-typing.

## Assumptions & limitations

- **Linear only.** Every variable occurs exactly once (BCI); this is what makes each `λ` bind exactly one occurrence and the diagrams trivalent. Nothing here covers `!`/duplication.
- **α-equivalence, not βη, for the bijection.** The bijection (§§5–6) is at the level of α-classes; β/η are present as the 2-cells but are "lurking in the background" for the map correspondence.
- **Ordered boundary.** Uniqueness in Thm 6.1 *depends* on a fixed ordering of dangling edges (= ordered context). Drop the order and you only get maps up to boundary permutation.
- **Compact-closed vs not.** Diagrams are *drawn* with compact-closed conventions, but the completeness model `K_Λ` is deliberately **not** compact closed — the gap is the correctness criterion.
- **4CT side is genuine.** Thm 7.7 is equivalent to the Four Color Theorem; the paper reformulates, it does not reprove.

## Open questions / things to verify

- The explicit inductive formulas for the permutations `v,e` of a term's underlying map are asserted ("a bit of bookkeeping", §5) but not written out — derive them before trusting a permutation-pair carrier for the λ-fragment.
- Whether the root-deletion recurrence (Thm 6.1) is the right shape for our extractor on the coarity-1 fragment, or whether convex-matching machinery subsumes it.

## References to follow up

- Bodini, Gardy, Jacquot (2013), *Asymptotics and random sampling for BCI and BCK lambda terms*, TCS 502 — the original bijection.
- Zeilberger & Giorgetti (2015), *A correspondence between rooted planar maps and normal planar lambda terms*, LMCS 11(3:22) — the planar companion; §3.1 is the RL/LR wire-convention source.
- Zeilberger (2015), *Counting isomorphism classes of β-normal linear lambda terms*, [arXiv:1509.07596](https://arxiv.org/abs/1509.07596).
- Stay (2013), *Compact closed bicategories*, [arXiv:1301.1053](https://arxiv.org/abs/1301.1053) — the bicategorical setting for the @/λ adjunction.
- Selinger (2011), *A survey of graphical languages for monoidal categories* — already in this library as `selinger-2011-string-diagrams-survey`; the compact-closed drawing conventions.
- Mairson (2002), *From Hilbert Spaces to Dilbert Spaces* — the proof-net / wire-naming source.
- Hyland (2013), *Classical lambda calculus in modern dress* — the reflexive-object representation theorem the completeness proof follows.

## File map

- `alphaxiv.md` — readable full text (NOTES.md base)
- `paper.html` — ar5iv HTML, exact equations via MathML `alttext`
- `src/trivalinlam-jfp-final.tex` — TikZ diagram code (all string diagrams + map pictures) + math backstop; `src/jfp1-tweaked.cls` is the JFP class
- `SOURCE.md` — provenance
- `arxiv-id.txt` — for re-fetching
