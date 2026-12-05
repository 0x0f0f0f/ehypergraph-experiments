# Source provenance

- **arXiv ID:** 2305.01041v1
- **Title:** Data-Parallel Algorithms for String Diagrams
- **Authors:** Paul Wilson, Fabio Zanasi (2023)
- **Fetched:** 2026-05-24
- **Readable layer:** alphaXiv full text (`alphaxiv.md`, 9612 lines) — **upgraded 2026-05-29**
- **Exact-math layer:** LaTeX e-print (`src/`, 26 .tex + 334 .tikz files) — **added 2026-05-29**
- **Diagram layer:** TikZ source in `src/figures/` (334 .tikz files)
- **Equation fidelity:** exact (`.tex` source in `src/`) — no HTML rendering available (arXiv stub)
- **Prior state:** PDF-only (`paper.pdf` + lossy `paper.txt`); those files remain but superseded by alphaxiv.md + src.

## Files

| File | Role |
|------|------|
| `alphaxiv.md` | Readable full text (alphaXiv, 9612 lines) — primary readable layer |
| `src/` | LaTeX e-print: `main.tex` (entry), 26 .tex + 334 .tikz figures |
| `paper.pdf` | Original PDF (kept for figure layout verification) |
| `paper.txt` | Lossy PDF text extraction (superseded) |
| `metadata.atom` | arXiv API metadata |
| `arxiv-id.txt` | Bare ID for re-fetching |
| `SOURCE.md` | This provenance record |
| `NOTES.md` | Structured summary (read first) |

## Re-fetch commands

```bash
curl -fsSL "http://export.arxiv.org/api/query?id_list=2305.01041" -o metadata.atom
curl -fsSL "https://arxiv.org/pdf/2305.01041.pdf" -o paper.pdf
```

## Implementation link

Reference implementation: [yarrow.id](https://yarrow.id) → overlay `references/repos/yarrow-diagrams.md` (clone fetched by `scripts/fetch_references.py`; package `yarrow-diagrams` on PyPI).
