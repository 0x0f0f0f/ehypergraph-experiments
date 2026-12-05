# Source provenance

- **arXiv ID:** 2503.13678 (v2 as of 2026-05-28)
- **Fetched:** 2026-05-28
- **Readable layer:** alphaXiv full text (`alphaxiv.md`)
- **Exact-math layer:** arXiv HTML (`paper.html`) + LaTeX e-print (`src/finalArxiv.tex`)
- **Diagram layer:** TikZ source in `src/` (extensive `tikzit.sty`-based diagrams for e-graphs, DPO cubes, equivalence classes)
- **Equation fidelity:** exact — all key definitions copied verbatim from `src/finalArxiv.tex`
- **Files:**
  - `alphaxiv.md` — readable full text (NOTES.md base)
  - `paper.html` — **ar5iv HTML (577 math tags, upgraded 2026-05-29)**; original arXiv HTML was a 10 KB stub ("No HTML for 2503.13678") — replaced with ar5iv which renders correctly
  - `src/` — LaTeX source; entry point `finalArxiv.tex` (2995 lines); TikZ defs in `hypergraph.tikzdefs`, `hypergraph.tikzstyles`, `tikzit.sty`
  - `metadata.atom` — arXiv API metadata
  - `arxiv-id.txt` — for re-fetching

**Note on HTML layer:** The arXiv HTML rendering of this paper is very sparse (10 KB, little MathML). Use `src/finalArxiv.tex` as the primary math and diagram authority.
