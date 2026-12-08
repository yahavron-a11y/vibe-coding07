# Graph Report - l07  (2026-12-08)

## Corpus Check
- Corpus is ~49,414 words - fits in a single context window. You may not need a graph.

## Summary
- 136 nodes · 268 edges · 11 communities (9 shown, 2 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 10 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- Nobel Dataset Builder Script
- RAG, GraphRAG & Remote Agents
- Countries Dataset Builder Script
- Countries Workbook Schema & Sources
- Nobel Workbook Schema & Categories
- European Nobel Country Distribution
- International Peace Prize Laureates
- Asian Countries
- North American Countries
- Oceania & Australia
- South America & Brazil

## God Nodes (most connected - your core abstractions)
1. `ByCountry Sheet (nobel.xlsx)` - 22 edges
2. `Info Sheet (countries.xlsx)` - 15 edges
3. `parse_laureates_and_categories()` - 10 edges
4. `main()` - 9 edges
5. `ByCategory Sheet (nobel.xlsx)` - 9 edges
6. `Stateless International Organization Peace Laureates` - 9 edges
7. `clean_text()` - 8 edges
8. `parse_population()` - 8 edges
9. `parse_area()` - 8 edges
10. `parse_info()` - 8 edges

## Surprising Connections (you probably didn't know these)
- `Sources Sheet (nobel.xlsx)` --semantically_similar_to--> `Sources Sheet (countries.xlsx)`  [INFERRED] [semantically similar]
  graphify-out/converted/nobel_622da880.md → graphify-out/converted/countries_22812207.md
- `Nobel Laureates Dataset (nobel.xlsx)` --conceptually_related_to--> `Countries Dataset (countries.xlsx)`  [INFERRED]
  graphify-out/converted/nobel_622da880.md → graphify-out/converted/countries_22812207.md
- `ByCountry Sheet (nobel.xlsx)` --shares_data_with--> `Population Sheet (countries.xlsx)`  [INFERRED]
  graphify-out/converted/nobel_622da880.md → graphify-out/converted/countries_22812207.md
- `ByCountry Sheet (nobel.xlsx)` --shares_data_with--> `Area Sheet (countries.xlsx)`  [INFERRED]
  graphify-out/converted/nobel_622da880.md → graphify-out/converted/countries_22812207.md
- `ByCountry Sheet (nobel.xlsx)` --shares_data_with--> `Info Sheet (countries.xlsx)`  [INFERRED]
  graphify-out/converted/nobel_622da880.md → graphify-out/converted/countries_22812207.md

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Vector RAG Context-Augmentation Pipeline** — l07_rag_kg_remote_slides_l07_rag_kg_remote_slides_context_window, l07_rag_kg_remote_slides_l07_rag_kg_remote_slides_tokenization_embeddings, l07_rag_kg_remote_slides_l07_rag_kg_remote_slides_rag [EXTRACTED 1.00]
- **Two-Dataset Graphify Build and Token Break-Even Benchmark** — l07_rag_kg_remote_slides_l07_rag_kg_remote_slides_countries_xlsx, l07_rag_kg_remote_slides_l07_rag_kg_remote_slides_nobel_xlsx, l07_rag_kg_remote_slides_l07_rag_kg_remote_slides_knowledge_graph, l07_rag_kg_remote_slides_l07_rag_kg_remote_slides_graphrag, l07_rag_kg_remote_slides_l07_rag_kg_remote_slides_graphify, l07_rag_kg_remote_slides_l07_rag_kg_remote_slides_token_economics_breakeven, l07_rag_kg_remote_slides_l07_rag_kg_remote_slides_measurement_protocol [EXTRACTED 1.00]
- **Remote-Controlled Federated Multi-Agent Architecture** — l07_rag_kg_remote_slides_l07_rag_kg_remote_slides_llm_vs_harness, l07_rag_kg_remote_slides_l07_rag_kg_remote_slides_cloud_relay, l07_rag_kg_remote_slides_l07_rag_kg_remote_slides_remote_control, l07_rag_kg_remote_slides_l07_rag_kg_remote_slides_peer_communication, l07_rag_kg_remote_slides_l07_rag_kg_remote_slides_peer_trust_boundary, l07_rag_kg_remote_slides_l07_rag_kg_remote_slides_coordinator_pattern [EXTRACTED 1.00]
- **Countries Multi-Sheet Country-Keyed Dataset** — graphify_out_converted_countries_22812207_sheet_population, graphify_out_converted_countries_22812207_sheet_area, graphify_out_converted_countries_22812207_sheet_info, graphify_out_converted_countries_22812207_sheet_sources, graphify_out_converted_countries_22812207_country_entity_key [EXTRACTED 1.00]
- **Six Nobel Prize Categories** — graphify_out_converted_nobel_622da880_category_physics, graphify_out_converted_nobel_622da880_category_chemistry, graphify_out_converted_nobel_622da880_category_physiology_or_medicine, graphify_out_converted_nobel_622da880_category_literature, graphify_out_converted_nobel_622da880_category_peace, graphify_out_converted_nobel_622da880_category_economic_sciences [EXTRACTED 1.00]
- **Cross-Dataset Country and Nobel Join Architecture** — graphify_out_converted_countries_22812207_sheet_population, graphify_out_converted_countries_22812207_sheet_area, graphify_out_converted_countries_22812207_sheet_info, graphify_out_converted_nobel_622da880_sheet_bycountry, graphify_out_converted_nobel_622da880_sheet_laureates [INFERRED 0.95]

## Communities (11 total, 2 thin omitted)

### Community 0 - "Nobel Dataset Builder Script"
Cohesion: 0.16
Nodes (15): canonical_country(), clean_text(), fetch_html(), load_info_countries(), main(), match_laureate_country(), name_tokens(), norm_category() (+7 more)

### Community 1 - "RAG, GraphRAG & Remote Agents"
Cohesion: 0.11
Nodes (24): Claude Code and Antigravity (agy) CLI Agents, One-Shot Subprocess Fallback (claude -p), Cloud Relay (Outbound-Only Architecture), Context Window (The Desk Metaphor), Coordinator Pattern (Federated Two-Graph Multi-Agent Workflow), countries.xlsx (Wikipedia Countries Dataset in kg-a), graphify (Knowledge Graph Skill and CLI), GraphRAG (Anchor-and-Walk Budgeted Retrieval) (+16 more)

### Community 2 - "Countries Dataset Builder Script"
Cohesion: 0.17
Nodes (9): canonical_country(), clean_text(), fetch_html(), main(), parse_area(), parse_continents(), parse_info(), parse_population() (+1 more)

### Community 3 - "Countries Workbook Schema & Sources"
Cohesion: 0.22
Nodes (15): Country Land Area Metric (km2), Africa, Antarctica, Countries Dataset (countries.xlsx), Country Identifier Dimension, National Capitals Classification, Country Population Metric, Area Sheet (countries.xlsx) (+7 more)

### Community 4 - "Nobel Workbook Schema & Categories"
Cohesion: 0.23
Nodes (12): Nobel Prize in Chemistry (202), Nobel Memorial Prize in Economic Sciences (101), Nobel Prize in Literature (123), Nobel Prize in Physics (231), Nobel Prize in Physiology or Medicine (235), Nobel Laureate Record (Name, Year, Category, Country), Nobel Laureates Dataset (nobel.xlsx), ByCategory Sheet (nobel.xlsx) (+4 more)

### Community 5 - "European Nobel Country Distribution"
Cohesion: 0.33
Nodes (10): Europe, Austria, France, Germany, Russia, Sweden, Switzerland, United Kingdom (+2 more)

### Community 6 - "International Peace Prize Laureates"
Cohesion: 0.39
Nodes (9): Nobel Peace Prize (144), Stateless International Organization Peace Laureates, European Union (2012 Peace), Grameen Bank (2006 Peace), International Atomic Energy Agency (2005 Peace), International Campaign to Abolish Nuclear Weapons (2017 Peace), Intergovernmental Panel on Climate Change (2007 Peace), United Nations (2001 Peace) (+1 more)

### Community 7 - "Asian Countries"
Cohesion: 0.50
Nodes (4): Asia, China, India, Japan

### Community 8 - "North American Countries"
Cohesion: 0.67
Nodes (3): North America, Canada, United States

## Knowledge Gaps
- **19 isolated node(s):** `Inline Slide Navigation Engine and Three.js 3D Vector Visualizer`, `External 3D Animation: relay-animation.html`, `External 3D Animation: peer-vs-remote-animation.html`, `Liu et al. (2023) — Lost in the Middle`, `Lewis et al. (2020) — Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks` (+14 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 30 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **2 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `ByCountry Sheet (nobel.xlsx)` connect `European Nobel Country Distribution` to `Countries Workbook Schema & Sources`, `Nobel Workbook Schema & Categories`, `Asian Countries`, `North American Countries`, `Oceania & Australia`, `South America & Brazil`?**
  _High betweenness centrality (0.083) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `ByCountry Sheet (nobel.xlsx)` (e.g. with `Country Identifier Dimension` and `Area Sheet (countries.xlsx)`) actually correct?**
  _`ByCountry Sheet (nobel.xlsx)` has 4 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Inline Slide Navigation Engine and Three.js 3D Vector Visualizer`, `External 3D Animation: relay-animation.html`, `External 3D Animation: peer-vs-remote-animation.html` to the rest of the system?**
  _19 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `RAG, GraphRAG & Remote Agents` be split into smaller, more focused modules?**
  _Cohesion score 0.1111111111111111 - nodes in this community are weakly interconnected._
- **Why does `Info Sheet (countries.xlsx)` connect `Countries Workbook Schema & Sources` to `European Nobel Country Distribution`, `Asian Countries`, `North American Countries`, `Oceania & Australia`, `South America & Brazil`?**
  _High betweenness centrality (0.047) - this node is a cross-community bridge._
- **Why does `ByCategory Sheet (nobel.xlsx)` connect `Nobel Workbook Schema & Categories` to `International Peace Prize Laureates`?**
  _High betweenness centrality (0.034) - this node is a cross-community bridge._