# Source provenance

- **Journal:** Logical Methods in Computer Science, Vol. 22, Issue 1, 2026, pp. 2:1–2:45
- **DOI:** 10.46298/LMCS-22(1:2)2026
- **Title:** Rewriting Modulo Traced Comonoid Structure
- **Authors:** Dan R. Ghica, George Kaye
- **Prior version:** FSCD 2023 [GK23] (extended narrative + full proofs in journal version)
- **arXiv:** none — use journal PDF
- **Fetched:** 2026-05-23
- **Format obtained:** PDF-extracted text — `paper.txt` (layout-preserving text extraction)
- **Equation fidelity:** **lossy** — string-diagram figures, trace loops, and comonoid forks are **absent or ASCII-art garbled** in `paper.txt`. Theorem/definition **numbers and statements** are readable; verify diagrams against `paper.pdf`.

## Files

| File | Role |
|------|------|
| `paper.pdf` | Primary source (Figures 9–13, cospan examples) |
| `paper.txt` | Searchable text (lossy extraction) |
| `source-url.txt` | `https://lmcs.episciences.org/17228/pdf` |
| `SOURCE.md` | This provenance record |
| `NOTES.md` | Structured summary (read first) |

## Re-fetch commands

```bash
curl -L -sS -o paper.pdf "https://lmcs.episciences.org/17228/pdf"
# then extract paper.txt from paper.pdf with a layout-preserving PDF-to-text tool
```

## Series context (Bonchi–Ghica hypergraph rewrite line)

| Setting | Hypergraph class | Pushout complements |
|---------|------------------|---------------------|
| Frobenius (Part I) | discrete-interface cospans | all valid |
| SMC (Part II) | monogamous acyclic (MAC) | unique boundary complement |
| **Traced (this paper, §3)** | **partial monogamous (PMC)** | **some traced boundary complements** |
| **Traced + comonoid (§4–5)** | **partial left-monogamous (PLMC)** | **traced left-boundary complements** |

Builds on [BGK+ 22a/b/c] hypergraph framework; complements `e-graphs-bindings/` (CCC + hierarchical hypergraphs) on the **trace/copy** axis rather than **binder** axis.
