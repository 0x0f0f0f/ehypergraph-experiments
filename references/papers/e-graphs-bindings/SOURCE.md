# Source provenance

- **arXiv ID:** 2505.00807 (version v1)
- **Title:** E-Graphs With Bindings
- **Authors:** Aleksei Tiurin, Dan R. Ghica, Nick Hu
- **Published:** 2025-05-01
- **Fetched:** 2026-05-23
- **Format obtained:** HTML (ar5iv) — **`paper.html` is truncated**
- **Equation fidelity:** partial — MathML `alttext` in the surviving HTML fragment is exact for covered equations; **most of the paper body is missing** (LaTeXML fatal error).

## Format cascade outcome

1. **`paper.html`** (present) — from `https://ar5iv.labs.arxiv.org/html/2505.00807`. Ends with: *"Conversion to HTML had a Fatal error and exited abruptly. This document may be truncated or damaged."* Covers abstract, introduction (§I-A–I-C), Fig. 1 (λ-term string diagram), Fig. 2 (e-graph example) only.
2. **`https://arxiv.org/html/2505.00807`** — not re-tested; assume same or worse for this ID.
3. **LaTeX source** — recommended for full reading: `curl -L -sS -o source.tar.gz "https://arxiv.org/e-print/2505.00807"`

## Related / overlapping sources

- **arXiv admin note:** substantial text overlap with **2406.15882** (`e-hypergraphs/` — monoidal e-graphs without binding). This paper extends that line to **closed SMC / CCC** and **bindings**.
- Prior binding string-diagram work cited in intro: Ghica et al. on λ-calculus string diagrams.

## Files

| File | Role |
|------|------|
| `paper.html` | Primary local content (**incomplete**) |
| `metadata.atom` | arXiv API metadata |
| `arxiv-id.txt` | Bare ID for re-fetching |
| `SOURCE.md` | This provenance record |
| `NOTES.md` | Structured summary (intro + related-paper synthesis; flag gaps) |

## Re-fetch commands

```bash
curl -sS "http://export.arxiv.org/api/query?id_list=2505.00807" -o metadata.atom
curl -L -sS -o source.tar.gz "https://arxiv.org/e-print/2505.00807"
curl -L -sS -o paper.pdf "https://arxiv.org/pdf/2505.00807v1"
```

## Fidelity warning for `NOTES.md`

Technical details beyond §I of the paper were **not** verified from a complete local copy. Treat `NOTES.md` method sections on hierarchical hypergraphs, CCC semantics, and soundness/completeness theorems as **pointers** until the LaTeX is read. Cross-check against `e-hypergraphs/NOTES.md` for the shared monoidal e-graph infrastructure.

## Upgrade note (2026-05-29)

`alphaxiv.md` added — alphaXiv full text now present as the primary readable layer alongside `paper.html`.
