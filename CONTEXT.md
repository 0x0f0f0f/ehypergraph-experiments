# CONTEXT — domain vocabulary for the human-read seams

The architecture constitution is `ARCHITECTURE.md`; the algebra/algorithm spec is
`docs/SEMANTICS.md`. This file names the **public objects a human reads and holds** — the
representable seams — so architecture discussions use one vocabulary.

## Proof
`ehyp.core.proof.Proof` — the first-class, representable proof that `lhs ≡ rhs`. One object
owns the whole proof surface (`verify`, `steps`, `table`, `replay`, `draw`, `descend`).
Three layers, following the reference consensus (egglog `Proof`; Zakhour/Salvaneschi *Proof
Primitives*):

- **proposition** — the endpoints `lhs`/`rhs` (e-class wires; the source diagrams when built from a
  user-facing `prove`).
- **justification** — `certificate`, the `explain` `ProofTree` (the `ProofOp` DAG). Categorically a
  **path/pasting of (n+1)-cells** between the two n-dimensional diagrams (Hadzihasanovic–Kessler: a
  rewrite is an (n+1)-cell), with `congr`/`cases` nesting one dimension up — a genuinely
  2-dimensional metalanguage object.
- **representation** — `draw()` (a single discopy equation with the rule name on each arrow),
  `_repr_markdown_`/`__str__` (the labelled reduction chain), and the mimebundle hook.

Two **views** of the one proof: `.certificate` (the `explain` LCA tree — *why* L≡R) and
`.replay()`/`.steps` (the forward destructive chain — *how* L reduces to R). `.draw()` uses the
replay view. `.draw`/`.replay`/mimebundle are a **late-bound plug** (`set_render_backend`, installed
by `functors`) so `core` never imports `functors` — the same idiom as `matcher_cache`.

The `(σ, v)` group-enrichment labels a proof edge carries for Axis-1 (group/label) soundness are
**present**: `verify_proof` folds them via `G`/`Q_uf`. For the current rule set every proof-relevant
merge asserts the **identity** relation `(0,0)`, since no rule proves a σ-twisted equality between two
existing terms, so the fold is currently vacuous (`docs/SEMANTICS.md`, known issue 6); a non-identity
relation would be carried on the edge and re-checked by the silent-hole gate. The general non-abelian
carrier (`ValuedUF`) exists but is not yet wired into a doctrine.

## render backend
`ehyp.functors.proof_render` — the only place the proof surface crosses numpy/discopy. Folds a
proof's replay chain into one discopy `Drawing`, adding each intermediate diagram with its rule name
as the inter-diagram symbol (per-arrow labels, unlike discopy `Equation`'s single symbol).

## DoctrineNotebook
`tests._notebook.DoctrineNotebook` — the presenter that owns a doctrine notebook's cell **bodies**
(intro/draw/theorem/result) so each `@app.cell` is a one-liner. marimo keeps the decorators at module
top level; the doctrine notebooks in `tests/theories/` share these bodies instead of repeating them. Its
`result()` renders the representative theorem's `Proof` as step-by-step formulae.

## Enrichment.name / doctrine
The doctrine a human selects is an `Enrichment` (`FROBENIUS`, `ZX`, …). `Enrichment.name` surfaces the
preset name (h-normalised, so proofs-on/off keeps it), so callers need not derive the doctrine from
module strings. `Carrier`, `CarrierStats` and `Enrichment` have readable reprs.
