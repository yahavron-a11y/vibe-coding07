# Token Comparison & Break-Even Analysis

> **Note on source files:** `kg-a\graphify-out\cost.json` and `kg-b\graphify-out\cost.json` do not exist in this workspace; instead, a single combined graph was built in `graphify-out/`. Its `graphify-out\cost.json` records `0` input / `0` output tokens (unpopulated placeholder counts), so an estimated build cost is also shown based on `graphify-out\GRAPH_REPORT.md` (~49,414 words across 5 files ≈ ~66,000 input tokens + ~4,000 output tokens ≈ **~70,000 tokens**).

| method | cost per question | answer (full / partial) |
| --- | ---: | --- |
| Direct reads of both Excel files (`9 · קריאה ישירה`) | 12,146 tokens | full |
| Query via knowledge graph (`10 · דרך הגרף`) | 43,553 tokens | partial (graph JSON only; full only after reading converted tables) |
| Build knowledge graph (one-time, `graphify-out\cost.json`) | 0 recorded (~70,000 estimated from `GRAPH_REPORT.md`) | — |

## Break-Even Analysis

$$\text{Savings per question} = 12,146 - 43,553 = -31,407\text{ tokens}$$

**Break-even: Never (no break-even point).** Because each graph-based query cost **more** than reading both Excel files directly via Python (43,553 vs. 12,146 tokens — and even after subtracting the ~20,000-token one-time `graphify/SKILL.md` load, ~23,500 tokens is still nearly double the direct read), the graph approach never pays back its build cost (whether 0 recorded or ~70,000 estimated) for full-table numerical aggregation queries. In addition, `graph.json` alone omitted the raw per-country numbers and smaller countries (Faroe Islands, Saint Lucia, Iceland, Luxembourg), forcing fallback reads of the converted markdown tables to get a full answer.

## When Would You Build a Graph?

I would build a knowledge graph for a large, multi-document or multi-module corpus that does not fit in a single context window and will be queried repeatedly across many sessions. It is most valuable for structural, conceptual, and cross-file relationship questions—such as tracing dependencies, discovering communities, or bridging docs and code—rather than exact numerical aggregations over every row of a spreadsheet. When the data is small, structured, and tabular like two Excel workbooks, running a direct script over the raw files is both cheaper and guaranteed to return a complete, exact answer.
