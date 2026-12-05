---
type: paper
key: gale-2024-disconnection-rules-chemistry
title: "Disconnection Rules are Complete for Chemical Reactions"
authors: [Gale, Lobski, Zanasi]
year: 2024
venue: ""
arxiv: "2410.01421"
url: "https://arxiv.org/abs/2410.01421"
slug: disconnection-rules-chemistry
summary: >
  Formal reactions on labelled molecular graphs and four primitive retrosynthetic
  disconnection rules form dagger categories; a functor from disconnections to
  reactions is faithful and full up to isomorphism — every reaction decomposes
  essentially uniquely into disconnections.
consult_for: >
  Retrosynthesis as rewrite theory, DPO reactions on labelled graphs, syntax-vs-semantics
  functor (disconnection terms → reactions), and chemistry as a non-SMC doctrine pilot.
---

# Disconnection Rules are Complete for Chemical Reactions

**Cite as:** Gale, Lobski & Zanasi (2024), *Disconnection Rules are Complete for Chemical Reactions* · **arXiv:** [2410.01421](https://arxiv.org/abs/2410.01421) · **Source:** see `SOURCE.md`

## TL;DR

Chemistry uses two graph-based views: **reactions** (forward rearrangements preserving matter/charge) and **disconnection rules** (backward bond-breaking for retrosynthesis). The paper puts both in dagger categories and proves a functor from disconnections to reactions is **sound** (functorial), **complete** (faithful: equal reactions ⟺ equal disconnection terms modulo equations), and **universal** (full up to iso: every reaction factors as disconnections + graph isomorphism). So disconnection rules are a complete syntactic basis for storing and decomposing reactions.

## When to consult this paper

- Building a **retrosynthesis** or reaction-decomposition tool on top of the e-hyp engine.
- Needing a worked example of **syntax (terms + equations) ↔ semantics (category of morphisms)** where completeness is proved via **normal forms**, not e-graph saturation alone.
- Connecting **DPO graph rewriting** (reactions) to a **small primitive rule set** (four disconnections + rename/touch).
- Prior work by Lobski & Zanasi on retrosynthesis categories (`approach-ictac`, cited as [9]) — this paper is the completeness theorem.

## Key contributions

- **Chemical graphs** — symmetric labelled graphs $(V,\tau,m)$ with valence, charge, $\alpha$-electron vertices, ionic/covalent bonds; **synthons** = graphs with nonempty $\alpha(A)$.
- **Category $\React$** — morphisms are tuples $(U_A,U_B,b,i)$: partial bijections on chemical vertices + isomorphism on the unchanged remainder, preserving net charge and edge labels on the interface.
- **Four disconnection rules** — partial endofunctions $E^{<0}$, $E^{\geq 0}$, $I$, $C$ (electron detachment ×2, ionic break, covalent break); finer than textbook retrosynthesis (electron moves split out).
- **Disconnection category $\Disc$** — terms: $\id$, $S^u$ (touch), $R^{u\mapsto v}$ (rename), $d/\bar d$ (dis/connection), composition; quotiented by ~30 equations (Figure disc-axioms in `src/tex/disconnection-rules.tex`).
- **Functor $R:\Disc\to\React$** — maps each primitive to a reaction on vertex sets; **Theorem (completeness):** $\mathtt t\equiv\mathtt s \Leftrightarrow R(\mathtt t)=R(\mathtt s)$.
- **Universality algorithm** — explicit product formula decomposing any reaction into disconnections (Theorem universality in `src/tex/disc-to-react.tex`).
- **Normal form (ICER)** — $I;C;E^{<0};E^{\geq0};\bar E^{\geq0};\bar E^{<0};\bar C;\bar I;R;S$ + renaming form; backbone of completeness proof.

## Method

### Chemical graph (Definition 2 in paper)

Chemically labelled graph $(V,\tau,m)$ with $V\subseteq\VS$, $\tau:V\to\Atset\times\Z$, $m:V\times V\to\Lab=\{0,1,2,3,4,\ib\}$.

Chemical graph adds valence law:

```
|τ^crg(v)| + Σ_u cov(m(u,v)) = v(τ^At(v))
```

plus $\alpha$-vertex and ionic-bond side conditions.

### Reaction morphism (Definition 4)

$(U_A,U_B,b,i): A\to B$ where $\Net{U_A}=\Net{U_B}$, $b:\Chem{U_A}\to\Chem{U_B}$ label-preserving bijection, $i$ isomorphism on complements, and incident edges match across the interface.

Composition is **not** plain partial-bijection composition — it uses the isomorphism $i$ on unchanged parts. $\React$ is a **dagger category** ($\overline r$ reverses the tuple).

**DPO link:** every reaction is a double-pushout diagram on chemical graphs (`rewriting-life21`).

### Four disconnection rules (Definition 5)

Partial functions on chemical graphs; schematically:

| Rule | Chemistry | Effect |
|------|-----------|--------|
| $E^u_{ab}$ | Electron detachment (neg. charge) | Adds $\alpha$ vertices, raises charge |
| $E^{uv}$ | Electron detachment (non-neg.) | Detaches $\alpha$-neighbor |
| $I^{uv}$ | Ionic bond break | Removes $\ib$ edge |
| $C^{uv}_{ab}$ | Covalent bond break | Decrements bond order, adds two $\alpha$ |

Each has an inverse **connection** $\bar d$.

### Functor $R$ (Section 4)

```
R(E^{uv})     = ({u,v}, {u,v})
R(C^{uv}_{ab}) = ({u,v}, {u,v,a,b})
R(E^u_{ab})   = ({u}, {u,a,b})
R(I^{uv})     = ({u,v}, {u,v})
R(S^u)        = ({u}, {u})
R(R^{u↦v})    = ({u}, {v})
R(t;s)        = R(t); R(s)   // React composition
```

**Completeness** uses: (1) every term ≡ normal form, (2) $R(\mathtt t)=R(\mathtt s)$ ⇒ $\mathtt t\sim\mathtt s$ (syntactic equivalence on normal forms), (3) $\sim$ ⇒ $\equiv$.

**Universality** constructs $\mathtt t$ by disconnecting all bonds in $U_A$ then connecting bonds in $U_B$ (ordered $I;C;E^{<0};E^{\geq0};\bar E^{\geq0};\bar E^{<0};\bar C;\bar I;R;S$).

### Example (benzyl benzoate)

Reaction normal form after decomposition:

```
C^{zu}_{ab}; C^{vw}_{cd}; \bar C^{wz}_{da}; \bar C^{uv}_{bc}; S^r
```

## Results

Purely theoretical — no benchmarks. Main theorems: dagger functor $R$; completeness (faithfulness); universality (full up to iso). Normal-form existence and NF-equivalence lemmas are the algorithmic content.

## Assumptions & limitations

- **Formal reactions only** — preserves matter/charge combinatorially; **not** chemically feasible reactions (no kinetics, stereochemistry, aromaticity constraints beyond valence).
- **Finer than textbook retrosynthesis** — electron detachment is explicit; textbook rules are coarser quotients.
- **Sequential category** — parallel/multi-molecule reactions deferred (conclusion asks for monoidal terms).
- **Vertex names are syntactic** — completeness is up to rename/touch equations; semantics quotients names via $R$.
- **No implementation** — universality gives a decomposition algorithm on paper, not code.

## Open questions / things to verify

- **DPO ↔ $\React$:** make the cited double-pushout representation explicit in a prototype (pushout in adhesive category of chemical graphs).
- **Monoidal extension:** tensor of molecules / parallel steps — needed for real retrosynthesis trees.
- **Relation to Lobski–Zanasi ICTAC [9]:** earlier category of retrosynthesis; this paper adds completeness.
- **Connection to Bonchi DPOI / Tiurin e-hypergraphs:** reactions are merging DPO; disconnection rules are **local partial functions** — closer to **directed** rewriting (alifib) than symmetric EqSat.
- **Empirical:** run universality decomposition on a reaction database (e.g. USPTO) and compare normal forms.

## References to follow up

- Lobski & Zanasi — retrosynthesis category (`approach-ictac`, prior [9])
- Gale, Lobski & Zanasi — `rewriting-life21` (DPO for chemical graphs)
- Wilson & Zanasi — data-parallel string diagrams [wilson-2023-data-parallel-string-diagrams] (chemical reaction modelling in bib)
- Bonchi string-diagram rewrite theory — DPOI on hypergraphs
- Selinger — dagger compact closed / graphical languages

## File map

- `alphaxiv.md` — readable full text
- `paper.html` — exact equations (MathML alttext)
- `src/main.tex` — root; `src/tex/{reactions,disconnection-rules,disc-to-react}.tex` — core definitions
- `src/figures/` — TikZ molecular diagrams
- `SOURCE.md` — provenance
- `arxiv-id.txt` — for re-fetching
