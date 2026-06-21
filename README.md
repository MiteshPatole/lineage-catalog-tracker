# Data Lineage & Catalog Tracker

A lightweight, from-scratch implementation of the two core capabilities
behind enterprise data governance tools (Collibra, DataHub, Atlan):
**column/table-level lineage tracing** and a **searchable metadata
catalog** with ownership and classification tags.

## Why this project

Two questions every data governance program has to answer:

1. **Where did this data come from, and what does it feed?** — needed for
   impact analysis before a schema change, and for GDPR Art. 30 data-flow
   documentation.
2. **What data do we have, who owns it, and how sensitive is it?** — the
   job of a metadata catalog.

This project implements both end-to-end on a small synthetic ETL pipeline
(raw exports → staging → marts → a governance-facing masked view).

## How it works

- **`src/parse_lineage.py`** — regex-based parser over `INSERT INTO ...
  SELECT ... FROM/JOIN ...` SQL scripts (see `data/sample_sql/`), extracting
  source → target table edges. Intentionally lightweight rather than a full
  SQL AST parser, to keep the lineage-graph logic the focus.
- **`src/build_graph.py`** — builds a directed graph from those edges and
  supports `trace_upstream(table)` / `trace_downstream(table)` for impact
  analysis. Exports a Graphviz `.dot` file for visualization.
- **`src/catalog.py`** — loads `data/catalog_seed.json` (table/column
  descriptions, owners, PII/Internal classification) and supports keyword
  search across table names, column names, and descriptions, cross-
  referenced against the lineage graph.

## Usage

```bash
cd src
python parse_lineage.py   # print parsed lineage edges
python build_graph.py     # write output/lineage.dot, run a sample impact trace
python catalog.py          # run a sample catalog search
```

To visualize the lineage graph (requires Graphviz installed):

```bash
dot -Tpng output/lineage.dot -o output/lineage.png
```

## Example pipeline modeled

```
raw.crm_customers_export  ─┐
                            ├─> staging.customers ─┐
raw.erp_orders_export ─────┘                       ├─> marts.customer_orders ─> marts.customer_ltv ─> governance.customer_ltv_masked
                  staging.orders ───────────────────┘
```

## Status

Verified working end-to-end: `parse_lineage.py` correctly extracts all 6
edges across the 3 sample SQL files; `build_graph.py`'s upstream trace for
`governance.customer_ltv_masked` correctly returns all 6 ancestor tables;
`catalog.py`'s search for "customer" correctly surfaces all 7 tables with
their PII classification and downstream lineage.
