# Source provenance

- **arXiv ID:** 1906.01519v2
- **Fetched:** 2026-05-27
- **Readable layer:** alphaXiv full text (`alphaxiv.md`) — 82 KB, complete paper text
- **Exact-math layer:** LaTeX e-print (`src/main.tex`) — arXiv HTML not available for this paper; equations copied verbatim from `.tex` source
- **Diagram layer:** TikZ source in `tikz/` (102 `.tikz` files) — full diagram code available
- **Equation fidelity:** exact (LaTeX `.tex` source)
- **Files:**
  - `alphaxiv.md` — readable full text (NOTES.md base)
  - `src/main.tex` — LaTeX source root (1444 lines), entry point; equations and proof rules verbatim
  - `src/macro.tex` — macro definitions (all `\newcommand` expansions)
  - `tikz/` — 102 TikZ diagram files (string diagram figures; Frobenius axioms, generators, process calculus encodings, Hopf law, etc.)
  - `metadata.atom` — arXiv API Atom metadata
  - `arxiv-id.txt` — for re-fetching

## Notes on arXiv HTML
`https://arxiv.org/html/1906.01519` returned "No HTML for this paper" — the 2019 source predates arXiv's LaTeXML pipeline. ar5iv also failed. All equations are therefore sourced from `src/main.tex` directly (exact fidelity).
