# Source provenance

- **arXiv ID:** 2305.18945v3 (version 3, Dec 2024)
- **Fetched:** 2026-05-31
- **Readable layer:** alphaXiv full text (`alphaxiv.md`) — 229KB, complete
- **Exact-math layer:** LaTeX e-print (`src/main.tex`) — ar5iv conversion had a fatal error; LaTeX source is the math authority
- **Diagram layer:** TikZ source in `src/` via `\tikzfig{}` macro + `src/pics/` PDF/SVG exports; `src/hypergraph.tikzdefs` defines node styles
- **Equation fidelity:** exact (LaTeX `.tex` source)
- **Files:**
  - `alphaxiv.md` — readable full text (NOTES.md base)
  - `src/main.tex` — LaTeX source (3315 lines), entry point; uses `\tikzfig` from tikzit for all hypergraph diagrams
  - `src/hypergraph.tikzdefs` / `src/hypergraph.tikzstyles` — TikZ node/style definitions
  - `src/pics/` — pre-rendered PDF/SVG exports of all string diagram figures
  - `src/main.bbl` — bibliography
  - `metadata.atom` — arXiv API metadata
  - `arxiv-id.txt` — for re-fetching
