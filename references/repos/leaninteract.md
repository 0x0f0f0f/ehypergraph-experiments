---
type: repo
key: leaninteract
name: leaninteract
title: "LeanInteract: a Python interface for Lean 4"
authors: [Poiroux, Kuncak, Bosselut]
year: 2025
repo_url: "https://github.com/augustepoiroux/LeanInteract"
license: MIT
fetch: "python3 scripts/fetch_references.py --repos --only leaninteract"
entry_points: ["src/lean_interact/server.py", "src/lean_interact/config.py", "src/lean_interact/interface.py"]
summary: >
  Python package (`lean-interact`) that drives the Lean 4 REPL: project and toolchain
  setup, command/file/tactic requests, session caching and server pools.
consult_for: >
  The optional `lean` extra of this project and the optional live check of the
  experimental Lean export (ehyp/functors/carrier_as_proof_lean/).
---

# LeanInteract (upstream reference)

**Upstream:** https://github.com/augustepoiroux/LeanInteract · **License:** MIT ·
**PyPI:** `lean-interact` (the `lean` extra in `pyproject.toml`). Fetch a local clone with `python3 scripts/fetch_references.py --repos --only leaninteract` (into `references/repos/leaninteract/`, gitignored; pinned in `references/repos.toml`).

## When to consult

- **Live Lean check.** `ehyp/functors/carrier_as_proof_lean/` sends generated Lean to a REPL via
  `lean-interact`; the live test (`tests/functors/carrier_as_proof_lean.py`) runs only when
  `EHYP_LEAN_LIVE=1` and a toolchain is installed (`scripts/setup_lean.sh`). It currently checks
  a placeholder theorem only.
- **Configuration.** `LeanREPLConfig` / project setup in `src/lean_interact/config.py` and
  `project.py`; request/response types in `interface.py`; the REPL process in `server.py`.
