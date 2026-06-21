"""Build a queryable lineage graph from parsed edges, and export to DOT/Graphviz.

Supports the two questions every data governance / lineage tool needs to
answer: "what feeds this table?" (upstream) and "what depends on this
table?" (downstream) — the same trace used for impact analysis before a
schema change, or for GDPR Art. 30 data-flow documentation.
"""
from collections import defaultdict
from pathlib import Path

from parse_lineage import LineageEdge, parse_sql_directory


class LineageGraph:
    def __init__(self, edges: list[LineageEdge]):
        self.edges = edges
        self.downstream: dict[str, set[str]] = defaultdict(set)
        self.upstream: dict[str, set[str]] = defaultdict(set)

        for edge in edges:
            self.downstream[edge.source_table].add(edge.target_table)
            self.upstream[edge.target_table].add(edge.source_table)

    def trace_upstream(self, table: str, _seen: set[str] | None = None) -> set[str]:
        """All tables that transitively feed into `table`."""
        seen = _seen if _seen is not None else set()
        for parent in self.upstream.get(table, ()):
            if parent not in seen:
                seen.add(parent)
                self.trace_upstream(parent, seen)
        return seen

    def trace_downstream(self, table: str, _seen: set[str] | None = None) -> set[str]:
        """All tables transitively affected if `table` changes."""
        seen = _seen if _seen is not None else set()
        for child in self.downstream.get(table, ()):
            if child not in seen:
                seen.add(child)
                self.trace_downstream(child, seen)
        return seen

    def to_dot(self) -> str:
        lines = ["digraph lineage {", "  rankdir=LR;", "  node [shape=box];"]
        for edge in self.edges:
            lines.append(f'  "{edge.source_table}" -> "{edge.target_table}";')
        lines.append("}")
        return "\n".join(lines)


def main():
    base_dir = Path(__file__).resolve().parent.parent
    edges = parse_sql_directory(base_dir / "data" / "sample_sql")
    graph = LineageGraph(edges)

    output_dir = base_dir / "output"
    output_dir.mkdir(exist_ok=True)

    dot_path = output_dir / "lineage.dot"
    dot_path.write_text(graph.to_dot(), encoding="utf-8")
    print(f"Wrote {dot_path} (render with: dot -Tpng lineage.dot -o lineage.png)")

    target = "governance.customer_ltv_masked"
    print(f"\nImpact analysis for {target!r}:")
    print(f"  Upstream (feeds into it):   {sorted(graph.trace_upstream(target))}")
    print(f"  Downstream (depends on it): {sorted(graph.trace_downstream(target)) or 'none'}")


if __name__ == "__main__":
    main()
