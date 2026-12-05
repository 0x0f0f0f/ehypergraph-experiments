---
type: paper
key: huang-2026-relagent
title: "RelAgent: LLM Agents as Data Scientists for Relational Learning"
authors: [Huang, Tichelman, Kim, Olejniczak, Ceylan]
year: 2026
venue: "arXiv preprint"
arxiv: "2605.07840"
url: "https://arxiv.org/abs/2605.07840"
slug: relAgent-llm-relational-learning
summary: >
  An LLM-based autonomous data scientist for relational (multi-table) learning:
  a search phase where an LLM agent writes SQL feature programs using
  database/validation/evaluation tools, then a no-LLM inference phase that runs
  the resulting SQL plus a classical model. Outperforms deep feature synthesis
  and GNN baselines on entity classification/regression.
consult_for: >
  When considering LLM agents for rule/pattern synthesis over the relational
  e-matching core (SQL feature programs as an analogy for rule LHS patterns);
  tangentially related, same group as 2605.22257.
---
# RelAgent: LLM Agents as Data Scientists for Relational Learning

**Cite as:** Huang et al. (2026), *RelAgent* · **arXiv:** [2605.07840](https://arxiv.org/abs/2605.07840) · **Source:** see `SOURCE.md`

## TL;DR

Proposes RelAgent, an LLM-based autonomous data scientist for relational (multi-table) learning. In a **search phase**, an LLM agent writes SQL feature programs using database/validation/evaluation workspace tools. In an **inference phase**, the resulting SQL + classical model runs without further LLM calls, producing fast, deterministic, interpretable predictions. Outperforms deep feature synthesis and GNN baselines on entity classification/regression.

## When to consult this paper

- If considering LLM agents to automate rule discovery or pattern synthesis in the relational e-matching core (analogy: SQL feature programs ↔ rule LHS patterns)
- If evaluating agentic workflows over a relational/datalog front-end (conjunctive-LHS rules)
- Note: this paper is tangentially related; it is from the same Oxford/AITHYRA group as 2605.22257 and shares co-authors

## Key contributions

1. **Two-phase architecture**: LLM-heavy search (once) + lightweight SQL inference (repeated at deploy time)
2. **Workspace tools**: database tool (SQL), validation tool (hold-out score), evaluation tool (test estimate) — composable tool use over relational DB
3. **Anti-leakage constraint**: SQL features may only join along foreign-key paths up to the prediction timestamp (point-in-time correctness)
4. **Interpretability**: features are SQL queries — human-readable, auditable, deployable in any database system
5. **Relational invariance**: the agent must discover features that are invariant to surface-level relational structure

## Method

```
Search phase (LLM + tools):
  1. Agent receives schema + task description
  2. Proposes SQL feature queries (via LLM)
  3. Evaluates on validation set (via validation tool)
  4. Iterates until budget exhausted
  5. Selects best SQL program + classical model (XGBoost etc.)

Inference phase (no LLM):
  execute SQL program → feature matrix → classical model → prediction
```

The SQL program is a fixed artifact after search; inference is a pure database query.

## Results

- Entity classification and regression benchmarks (RelBench-style)
- Outperforms deep feature synthesis (DFS) and GNN-based baselines
- Convergence: agent search stabilizes within budget; marginal gains flatten

## Assumptions & limitations

- Requires a relational database with foreign-key schema
- Search phase is expensive (many LLM calls, tool round-trips)
- SQL expressivity limits: features are aggregations along FK paths, not arbitrary graph traversals
- No proof of optimality — best-effort search

## Relevance to e-hyp engine (tangential)

Indirect connection: RelAgent operates on relational tables using conjunctive SQL queries, which is structurally similar to relational e-matching (the e-hyp engine's interpreted matcher `_ematch.py` evaluates conjunctive queries as joins over the store's shards). The agent's SQL feature discovery is an analogy to rule synthesis in a datalog front-end. However, the paper is about predictive modeling over databases, not about equality saturation or proof systems. The main value here is awareness of the sibling paper (2605.22257) from the same group.

## References to follow up

- 2605.22257 — "What are the Right Symmetries for Formal Theorem Proving?" (same group, more relevant to e-hyp engine)

## File map

- `paper.html` — primary content (HTML, arxiv.org/html)
- `SOURCE.md` — provenance
- `arxiv-id.txt` — for re-fetching
