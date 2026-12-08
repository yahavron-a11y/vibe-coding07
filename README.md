# vibe-coding07

Lesson 07 — Knowledge Graphs (Graphify), Multi-Agent Coordination (`kg-a` / `kg-b`), Token Cost Analysis, and Safety Reflection.

## Contents

- `kg-a/` — Wikipedia countries dataset (`countries.xlsx`, `build_countries.py`)
- `kg-b/` — Wikipedia Nobel laureates dataset (`nobel.xlsx`, `build_nobel.py`) and federated coordinator result (`combined-answer.md`)
- `graphify-out/` — Generated knowledge graph (`graph.json`, `graph.html`, `GRAPH_REPORT.md`, converted sheets)
- `measure.md` — Direct read vs. graph query token measurements
- `tokens.md` — Token comparison and break-even analysis
- `reflection.md` — Final reflection and safety answers
- `screenshots/` — Visual documentation of the knowledge graph, CLI workflow, and folder structure

---

## Screenshots

### 1. Knowledge Graph (`graph.html`)

**Full graph overview (136 nodes, 268 edges, 11 communities):**

![Knowledge Graph Overview](screenshots/01-graph-overview.jpg)

**Zoomed view on `ByCountry Sheet (nobel.xlsx)` (22 neighbors bridging Nobel and Countries sheets):**

![Knowledge Graph ByCountry Zoom](screenshots/02-graph-bycountry-zoom.png)

### 2. Direct Read vs. Graph Query & Token Break-Even

**Direct Excel read query (top 5 countries/territories per million inhabitants):**

![Direct Read Query](screenshots/03-direct-read-query.png)

**Creating `measure.md` (12,146 vs. 43,553 tokens) and `tokens.md` break-even analysis:**

![Measure and Tokens Analysis](screenshots/04-measure-and-tokens.png)

### 3. Multi-Agent Coordination (`kg-a` & `kg-b`) and Reflection

**Antigravity CLI session setup:**

![Session Setup](screenshots/05-coordinator-session-setup.png)

**Coordinator enforcing domain isolation (refusing to read `kg-a` files directly):**

![Coordinator Isolation](screenshots/06-kg-a-coordination-prompt.png)

**Querying the separate `kg-a Countries Agent` subagent and writing `kg-b/combined-answer.md`:**

![Subagent Query and Combined Answer](screenshots/07-subagent-query-and-combined-answer.png)

**Generating `reflection.md` with analysis and safety answers:**

![Reflection Generation](screenshots/08-reflection-generation.png)

### 4. Workspace & `graphify-out` Folder Structure

**Project root (`l07`):**

![L07 Folder Structure](screenshots/09-folder-structure-l07.png)

**Knowledge graph artifacts (`graphify-out`):**

![graphify-out Folder Structure](screenshots/10-folder-structure-graphify-out.png)
