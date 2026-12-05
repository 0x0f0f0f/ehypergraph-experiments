# Source provenance

- **arXiv ID:** 2012.01847v2
- **Title:** String Diagram Rewrite Theory I: Rewriting with Frobenius Structure
- **Authors:** Filippo Bonchi, Fabio Gadducci, Aleks Kissinger, Pawel Sobocinski, Fabio Zanasi
- **Published:** 2020-12-03 (journal version: *Mathematical Structures in Computer Science*, 2022)
- **Fetched:** 2026-05-23
- **Readable layer:** alphaXiv full text (`alphaxiv.md`, 6062 lines) + ar5iv HTML (`paper.html`)
- **Exact-math layer:** ar5iv HTML (MathML alttext) + LaTeX e-print (`src/`, 11 .tex + 286 .tikz files)
- **Diagram layer:** TikZ source in `src/figures/` (286 .tikz files — string diagram figures)
- **Equation fidelity:** exact (MathML alttext in `paper.html` / `.tex` source in `src/`)
- **Upgraded:** 2026-05-29 — added `alphaxiv.md` (readable layer) and `src/` (LaTeX e-print, was noted as consulted but not unpacked)

## Files

| File | Role |
|------|------|
| `alphaxiv.md` | Readable full text (alphaXiv, 6062 lines) |
| `paper.html` | ar5iv HTML with MathML (exact equations) |
| `src/` | LaTeX e-print: 11 .tex files + 286 .tikz figures |
| `metadata.atom` | arXiv API metadata (title, authors, abstract) |
| `arxiv-id.txt` | Bare ID for re-fetching |
| `SOURCE.md` | This provenance record |
| `NOTES.md` | Structured summary (read first) |

## Re-fetch commands

```bash
# HTML (try official first, then ar5iv)
curl -L -sS -o paper.html "https://arxiv.org/html/2012.01847"
# or
curl -L -sS -o paper.html "https://ar5iv.labs.arxiv.org/html/2012.01847"

# Metadata
curl -sS "http://export.arxiv.org/api/query?id_list=2012.01847" -o metadata.atom

# LaTeX source (best for theorem numbers / full equation text)
curl -L -sS -o source.tar.gz "https://arxiv.org/e-print/2012.01847v2"
```

## Series context

- **Part I (this paper):** Frobenius / hypergraph-category case — full DPOI correspondence.
- **Part II:** `../bonchi-string-diagrams-ii/` — SMC without assuming Frobenius; introduces **convex DPOI**.
- **Part III:** `../string-diagram-rewrite-iii/` (arXiv 2109.06049) — confluence / critical pairs for convex rewriting.

## Fidelity notes

- ar5iv HTML embeds many diagrams as inline TikZ/SVG; theorem **statements** are readable, but figure-heavy sections lose layout in plain-text extraction.
- Some `\ref` / `\cite` labels render as `LABEL:...` or missing citations in ar5iv — use LaTeX source for precise cross-references.
- Key theorems verified against LaTeX files: `part1-equivalence-revised.tex` (Thm. characterisation, Thm. Frobenius rewriting), `part1-combint-revised.tex` (DPOI definition), `part1-syntax-revised.tex` (SMT/PROP/FROP definitions).
