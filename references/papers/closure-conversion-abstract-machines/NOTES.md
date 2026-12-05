# Closure Conversion, Flat Environments, and the Complexity of Abstract Machines

**arXiv:** 2507.15843 · **Authors:** Accattoli, Belo Lourenço, Ghica, Guerrieri, Sacerdoti Coen (2025) · **Source:** see SOURCE.md

## TL;DR

Studies closure conversion as a program transformation from the λ-calculus to a target with flat (non-shared) closures, decomposed into two phases (wrapping → name elimination) and three calculi (λ_sou → λ_int → λ_tar), each with its own Tupled Abstract Machine (TAM). Main results: a new proof of correctness for closure conversion via abstract machine bisimulation (avoiding logical relations), a new kind of machine environment ("stackable"), and a complexity invariance theorem showing the machines before/after conversion have the same asymptotic time cost.

## When to consult this paper

- When designing compilation pipeline stages for the λ-calculus (the DGoIM and hypernet work share this context)
- When reasoning about cost models and environment representations for abstract machines
- When implementing closure conversion on top of a string-diagram / hypernet IR
- For the precise λ_sou → λ_int → λ_tar transformation as a reference pipeline

## Key contributions

- **New correctness proof** for closure conversion: machine-based bisimulation avoiding logical relations; works where η-equivalence may not hold
- **Stackable environments** (Int TAM): a new environment discipline with pros of both global and local environments, with none of their cons; enabled by the wrapping invariant
- **Complexity invariance:** despite changes in term size and dynamic costs, asymptotic time complexity is preserved across the three machines

## Method

### The three calculi and machines (Fig 1)

```
λ_sou  →[wrapping]→  λ_int  →[name elimination]→  λ_tar
Source TAM             Int TAM                       Target TAM
```

**λ_sou** is Plotkin's call-by-value λ-calculus + tuples (needed for closure construction). Source TAM uses flat local environments + m-closures.

**Wrapping** (λ_sou → λ_int): replaces each abstraction `λx̃.t` with an abstract closure:
```
λx̃.t  ↦  J λỹ.λx̃.t | ỹ K
```
where `ỹ` are the free variables of `λx̃.t` and `ỹ` is their tuple (the initial bag).

The wrapping invariant ensures: every m-closure in λ_int always contains a closed function paired with a flat bag. This enables stackable environments in Int TAM: the current environment can be put on hold (pushed to stack) when entering a closed function, re-activated on return.

**Name elimination** (λ_int → λ_tar): turns named variables into de Bruijn-like indices into the tuple. Target TAM environments become mere tuples of values (no variable → value mapping needed).

### Complexity results

Four insights:
1. Tuples raise the overhead of Source TAM (tuple construction cost in m-closures)
2. Wrapping reduces lookup cost in Int TAM (no chain traversal)
3. Name elimination eliminates m-closures entirely in Target TAM
4. Net result: asymptotically equal complexity across all three machines

### Correctness proof technique

Avoids logical relations (used in most prior work). Instead, uses an abstract machine bisimulation: the CC transformation commutes with reductions up to a simulation, inspired by correctness proofs for abstract machines. Works even when η-equivalence fails (important for languages with effects or value restrictions).

## Results

- Correctness of flat closure conversion: if λ_sou term normalises to v, then its converted version normalises to a convertible value (and vice versa)
- Stackable environments are sound + complete for Int TAM
- Time complexity: O(|t₀| · β-steps²) for all three machines (same asymptotic class)

## Assumptions & limitations

- Only flat (non-shared) bags; shared/linked environments are future work
- Untyped setting throughout
- Does not model hoisting of closed functions to global scope (an "easy" omission)
- η-equivalence not assumed — a deliberate choice for generality

## Open questions / things to verify

- Can wrapping + name elimination be expressed as DPO rewrite rules on hypernets (the IR of `[ghica-2023-string-diagrams-lambda-calculi]`)?
- Does the stackable environment structure map to the foliation / hierarchical structure of hypernets?

## References to follow up

- Accattoli et al. (2014, 2017), distilling abstract machines + efficiency taxonomy — background the complexity section relies on
- Bowman & Ahmed (2011), prior correctness proof via η-equivalence
- `[muroya-ghica-2019-dynamic-goi-machine-full]` — same Ghica group, abstract machine perspective
- `[ghica-2023-string-diagrams-lambda-calculi]` — closure conversion as string-diagram rewriting

## File map

- `alphaxiv.md` — readable full text
- `paper.html` — arXiv native HTML (1008 MathML elements, exact equations)
- `src/main.tex` — entry point (278 lines), `\input`s ~30 section files
- `src/01-Introduction.tex` through `src/16-Conclusions.tex` — section sources
- `src/machine_TAM.tex`, `src/machine_Lifted_TAM.tex` — machine definitions
- `SOURCE.md` — provenance
- `arxiv-id.txt` — for re-fetching
