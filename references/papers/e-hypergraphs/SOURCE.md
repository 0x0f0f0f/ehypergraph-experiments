# Source provenance

- **arXiv ID:** 2406.15882 (latest version as of 2026-05-23)
- **Title:** Equivalence Hypergraphs: DPO Rewriting for Monoidal E-Graphs
- **Authors:** Aleksei Tiurin, Chris Barrett, Dan R. Ghica, Nick Hu
- **Published:** 2024-06-22
- **Fetched:** 2026-05-23
- **Readable layer:** alphaXiv full text (`alphaxiv.md`, 11766 lines) — **added 2026-05-29**
- **Exact-math layer:** LaTeX e-print (`src/`, 10 .tex + 55 .tikz files) — **added 2026-05-29**
- **Diagram layer:** TikZ source in `src/figures/` (55 .tikz files)
- **Equation fidelity:** exact (`.tex` source in `src/`; `paper.html` is truncated — see below)
- **Prior state:** HTML-only (ar5iv), but the HTML had a LaTeXML fatal error and was truncated (~592 lines, no section headings). NOTES.md content was originally taken from the LaTeX tarball. Now both alphaxiv.md and src/ are present.

## Format cascade outcome

1. **`paper.html`** (already present) — ar5iv HTML from `https://ar5iv.labs.arxiv.org/html/2406.15882`. Contains MathML but **conversion failed**: title is "Untitled Document", body ends with *"Conversion to HTML had a Fatal error and exited abruptly. This document may be truncated or damaged."*
2. **`https://arxiv.org/html/2406.15882`** — returns a small (~11 KB) page without usable full content for this paper.
3. **LaTeX source** — `https://arxiv.org/e-print/2406.15882` succeeds. Entry point: `Monoidal_EGraphs.tex`. Key includes: `introduction.tex`, `combinatorial_semantics.tex`, `e-hypergraphs.tex`, `soundness_and_completeness.tex`, `conclusion.tex`, `appendix.tex`.

## Files

- `alphaxiv.md` — readable full text (alphaXiv, 11766 lines) — **primary readable layer**
- `src/` — LaTeX e-print: `Monoidal_EGraphs.tex` (entry), 10 .tex + 55 .tikz figures
- `paper.html` — ar5iv HTML (truncated; LaTeXML fatal error — use alphaxiv.md instead)
- `arxiv-id.txt` — bare ID for re-fetching
- `metadata.atom` — arXiv API metadata
- `SOURCE.md` — this file
- `NOTES.md` — primary artifact (read first)

## Re-fetch commands

```bash
# Metadata
curl -sS "http://export.arxiv.org/api/query?id_list=2406.15882" -o metadata.atom

# LaTeX source (recommended for this paper)
curl -L -sS -o source.tar.gz "https://arxiv.org/e-print/2406.15882"
tar -xzf source.tar.gz

# HTML (known broken for this ID as of 2024-07-05 ar5iv build)
curl -L -sS -o paper.html "https://ar5iv.labs.arxiv.org/html/2406.15882"
```
