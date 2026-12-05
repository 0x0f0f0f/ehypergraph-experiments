---
type: repo
key: chyp
name: chyp
title: "Chyp: an interactive theorem prover for string diagrams"
authors: [Kissinger]
repo_url: "https://github.com/akissinger/chyp"
license: Apache-2.0
fetch: "python3 scripts/fetch_references.py --repos --only chyp"
entry_points: ["chyp/matcher.py", "chyp/rewrite.py", "chyp/graph.py", "examples/"]
summary: >
  Interactive theorem prover for symmetric monoidal categories: string diagrams as
  hypergraphs, rewriting by convex double-pushout (DPOI) matching, as in Bonchi et al.
  String Diagram Rewrite Theory II.
consult_for: >
  Convex match checks, hypergraph rewriting, and the `.chyp` presentations that several
  doctrines in ehyp/theories/ mirror.
---

# Chyp (upstream reference)

**Upstream:** https://github.com/akissinger/chyp · **License:** Apache-2.0 ·
**Theory:** `[bonchi-2022-string-diagrams-ii]`. Fetch a local clone with `python3 scripts/fetch_references.py --repos --only chyp` (into `references/repos/chyp/`, gitignored; pinned in `references/repos.toml`).

## When to consult

- **Convexity.** `chyp/matcher.py` checks that a match of a rule's left-hand side is a
  *convex* sub-hypergraph before rewriting — the condition our per-rule gate
  `ehyp/core/_convex.py::needs_convex_for_rule` approximates conservatively.
- **Doctrine presentations.** `examples/*.chyp` (`frobenius`, `hopf`, `interacting_s_hopf`,
  `ssfa`, `smc`, …) are the source of several generator/axiom sets in `ehyp/theories/`
  (`hopf.py`, `interacting_s_hopf.py`, `ssfa.py` cite them).
- **Proof states.** `chyp/proofstate.py`, `chyp/tactic/` — step-by-step rewriting proofs.

## Entry points

| Path | Use |
|------|-----|
| `chyp/graph.py` | hypergraph data structure (vertices, edges, boundary) |
| `chyp/matcher.py` | DPOI matching, convexity check |
| `chyp/rewrite.py` | applying a rule at a match |
| `chyp/parser.py`, `chyp/term.py` | the `.chyp` surface language |
| `examples/` | theory files (Frobenius, Hopf, interacting Hopf, SSFA, …) |
