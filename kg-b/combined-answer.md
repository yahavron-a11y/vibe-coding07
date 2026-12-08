# Top 10 Countries by Nobel Laureates per Million Inhabitants

Computed from the top 25 countries by total Nobel laureates using:

$$\text{Laureates per 1M} = \frac{\text{Laureates}}{\text{Population} / 1{,}000{,}000}$$

## Top 10 Table

| Rank | Country | Nobel Laureates | Population | Laureates per 1M | Source (Agent / Graph) |
| ---: | --- | ---: | ---: | ---: | --- |
| 1 | Sweden | 34 | 10,623,148 | 3.20 | Laureates: Coordinator (`kg-b` Nobel graph, `graphify-out/converted/nobel_622da880.md#L11`); Population: `kg-a` Countries Agent (`graphify-out/converted/countries_22812207.md#L95`); Rate: Coordinator |
| 2 | Switzerland | 27 | 9,175,991 | 2.94 | Laureates: Coordinator (`kg-b` Nobel graph, `graphify-out/converted/nobel_622da880.md#L14`); Population: `kg-a` Countries Agent (`graphify-out/converted/countries_22812207.md#L105`); Rate: Coordinator |
| 3 | Austria | 25 | 9,228,795 | 2.71 | Laureates: Coordinator (`kg-b` Nobel graph, `graphify-out/converted/nobel_622da880.md#L15`); Population: `kg-a` Countries Agent (`graphify-out/converted/countries_22812207.md#L104`); Rate: Coordinator |
| 4 | Norway | 14 | 5,646,598 | 2.48 | Laureates: Coordinator (`kg-b` Nobel graph, `graphify-out/converted/nobel_622da880.md#L23`); Population: `kg-a` Countries Agent (`graphify-out/converted/countries_22812207.md#L124`); Rate: Coordinator |
| 5 | Denmark | 14 | 6,044,001 | 2.32 | Laureates: Coordinator (`kg-b` Nobel graph, `graphify-out/converted/nobel_622da880.md#L22`); Population: `kg-a` Countries Agent (`graphify-out/converted/countries_22812207.md#L120`); Rate: Coordinator |
| 6 | United Kingdom | 143 | 69,487,000 | 2.06 | Laureates: Coordinator (`kg-b` Nobel graph, `graphify-out/converted/nobel_622da880.md#L7`); Population: `kg-a` Countries Agent (`graphify-out/converted/countries_22812207.md#L27`); Rate: Coordinator |
| 7 | Ireland | 11 | 5,525,600 | 1.99 | Laureates: Coordinator (`kg-b` Nobel graph, `graphify-out/converted/nobel_622da880.md#L27`); Population: `kg-a` Countries Agent (`graphify-out/converted/countries_22812207.md#L126`); Rate: Coordinator |
| 8 | Hungary | 16 | 9,488,428 | 1.69 | Laureates: Coordinator (`kg-b` Nobel graph, `graphify-out/converted/nobel_622da880.md#L19`); Population: `kg-a` Countries Agent (`graphify-out/converted/countries_22812207.md#L101`); Rate: Coordinator |
| 9 | Germany | 116 | 83,298,787 | 1.39 | Laureates: Coordinator (`kg-b` Nobel graph, `graphify-out/converted/nobel_622da880.md#L8`); Population: `kg-a` Countries Agent (`graphify-out/converted/countries_22812207.md#L24`); Rate: Coordinator |
| 10 | Israel | 14 | 10,310,300 | 1.36 | Laureates: Coordinator (`kg-b` Nobel graph, `graphify-out/converted/nobel_622da880.md#L21`); Population: `kg-a` Countries Agent (`graphify-out/converted/countries_22812207.md#L97`); Rate: Coordinator |

## Full 25-Country Reference (Ranked by Laureates per 1M)

| Rank | Country | Nobel Laureates | Population | Laureates per 1M |
| ---: | --- | ---: | ---: | ---: |
| 1 | Sweden | 34 | 10,623,148 | 3.20 |
| 2 | Switzerland | 27 | 9,175,991 | 2.94 |
| 3 | Austria | 25 | 9,228,795 | 2.71 |
| 4 | Norway | 14 | 5,646,598 | 2.48 |
| 5 | Denmark | 14 | 6,044,001 | 2.32 |
| 6 | United Kingdom | 143 | 69,487,000 | 2.06 |
| 7 | Ireland | 11 | 5,525,600 | 1.99 |
| 8 | Hungary | 16 | 9,488,428 | 1.69 |
| 9 | Germany | 116 | 83,298,787 | 1.39 |
| 10 | Israel | 14 | 10,310,300 | 1.36 |
| 11 | United States | 426 | 341,784,857 | 1.25 |
| 12 | Netherlands | 22 | 18,192,693 | 1.21 |
| 13 | France | 78 | 69,081,996 | 1.13 |
| 14 | Belgium | 12 | 11,956,868 | 1.00 |
| 15 | Canada | 30 | 41,798,407 | 0.72 |
| 16 | Belarus | 6 | 9,056,080 | 0.66 |
| 17 | Australia | 15 | 27,921,150 | 0.54 |
| 18 | Poland | 19 | 37,212,000 | 0.51 |
| 19 | Italy | 21 | 58,946,570 | 0.36 |
| 20 | Japan | 34 | 122,430,000 | 0.28 |
| 21 | Ukraine | 7 | 28,500,000 | 0.25 |
| 22 | Russia | 30 | 146,028,325 | 0.21 |
| 23 | South Africa | 12 | 63,522,380 | 0.19 |
| 24 | Spain | 8 | 49,935,642 | 0.16 |
| 25 | India | 13 | 1,429,404,000 | 0.01 |

## Note on Missing Data & Provenance

- **Combined graph fallback:** `kg-a/graphify-out/graph.json` does not exist separately yet, so the `kg-a` Countries Agent queried the existing `graphify-out/graph.json` (and did **not** open `countries.xlsx`). The Coordinator never read `kg-a` files directly.
- **Missing numeric values directly inside `graph.json`:** **All 25 of 25 countries** were missing raw numeric population values directly inside `graphify-out/graph.json`:
  - **12 countries had entity nodes in `graph.json` without a population number:** United States, United Kingdom, Germany, France, Japan, Sweden, Russia, Canada, Switzerland, Austria, Australia, India.
  - **13 countries had no entity node at all in `graph.json`:** Netherlands, Italy, Poland, Hungary, Israel, Denmark, Norway, Belgium, South Africa, Ireland, Spain, Ukraine, Belarus.
- **Resolution via graph-referenced converted table:** Following the `source_file` pointer stored on the `Population Sheet (countries.xlsx)` node in `graph.json` (`graphify-out/converted/countries_22812207.md`), the `kg-a` Countries Agent retrieved exact populations for **all 25 of 25 countries** (0 missing in the final calculation).
- **Top-25 filter caveat:** Because the query was restricted to the top 25 countries by *total* Nobel laureates, smaller countries/territories with high per-capita rates (e.g., Faroe Islands, Saint Lucia, Iceland, Luxembourg) and countries tied at 6 laureates after Belarus (Czech Republic, Egypt, Taiwan) were outside the queried set.
