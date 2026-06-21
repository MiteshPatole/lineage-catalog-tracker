"""Searchable metadata catalog — a lightweight stand-in for Collibra/DataHub.

Loads a JSON catalog of tables/columns with ownership and classification
metadata, and supports keyword search across table names, column names,
and descriptions. Cross-references against the lineage graph so a search
hit also shows where the data flows.
"""
import json
from pathlib import Path

from build_graph import LineageGraph
from parse_lineage import parse_sql_directory


def load_catalog(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def search(catalog: dict, keyword: str) -> list[dict]:
    keyword = keyword.lower()
    hits = []

    for table_name, meta in catalog.items():
        table_hit = keyword in table_name.lower() or keyword in meta["description"].lower()
        matching_columns = [
            col for col, desc in meta["columns"].items()
            if keyword in col.lower() or keyword in desc.lower()
        ]

        if table_hit or matching_columns:
            hits.append({
                "table": table_name,
                "owner": meta["owner"],
                "classification": meta["classification"],
                "matching_columns": matching_columns,
            })

    return hits


def main():
    base_dir = Path(__file__).resolve().parent.parent
    catalog = load_catalog(base_dir / "data" / "catalog_seed.json")
    edges = parse_sql_directory(base_dir / "data" / "sample_sql")
    graph = LineageGraph(edges)

    query = "customer"
    print(f"Search results for {query!r}:\n")
    for hit in search(catalog, query):
        print(f"- {hit['table']} (owner: {hit['owner']}, classification: {hit['classification']})")
        if hit["matching_columns"]:
            print(f"    matching columns: {', '.join(hit['matching_columns'])}")
        downstream = sorted(graph.trace_downstream(hit["table"]))
        if downstream:
            print(f"    feeds into: {', '.join(downstream)}")
        print()

    pii_tables = [t for t, m in catalog.items() if m["classification"] == "PII"]
    print(f"PII-classified tables ({len(pii_tables)}): {', '.join(pii_tables)}")


if __name__ == "__main__":
    main()
