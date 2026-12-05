# Source provenance

- **arXiv ID:** 2404.07273 (v2, 30 Oct 2024; first version 12 Apr 2024), math.CT
- **Fetched:** 2026-06-06 (from `https://arxiv.org/src/2404.07273`)
- **Readable layer:** alphaXiv full text (`alphaxiv.md`, ~38k lines — this is a ~600-page book)
- **Exact-math + diagram layer:** LaTeX e-print (`src/` — 16 content `.tex` chapters + 54 TikZ diagram files
  under `src/img/`; entry point `src/main.tex`). Equations and diagrams are **exact** (copy from `.tex`).
- **Equation fidelity:** exact (from `src/*.tex`).
- **Metadata:** title/author/date from the book front matter; agrees with the arXiv Atom record (`metadata.atom`).
- **Files:**
  - `alphaxiv.md` — readable full text (NOTES.md base)
  - `src/` — LaTeX source: `order.tex, ogposets.tex, molecules.tex, layerings.tex, omegacats.tex, maps.tex,
    constructions.tex, acyclic.tex, special.tex, geometric.tex, steiner.tex` (the 11 chapters) + `img/*.tex`
    (rewalt-generated TikZ). Entry: `main.tex`.
  - `arxiv-id.txt` — for re-fetching
- **Caveat:** a 600-page reference book. NOTES.md summarizes only the parts relevant to the e-hyp engine
  (the "Relevance" assessment); it is not a chapter-by-chapter abstract.
