"""Parse INSERT INTO ... SELECT ... FROM/JOIN SQL scripts into lineage edges.

This is a deliberately lightweight, regex-based parser — production lineage
tools (e.g. sqllineage, Collibra's lineage harvester) use a full SQL AST.
Here we cover the common ETL pattern (single INSERT INTO target, one or more
FROM/JOIN sources) which is enough to demonstrate the lineage-graph concept
end-to-end without a heavy SQL-parsing dependency.
"""
import re
from pathlib import Path
from dataclasses import dataclass

INSERT_RE = re.compile(r"INSERT\s+INTO\s+([\w.]+)", re.IGNORECASE)
FROM_JOIN_RE = re.compile(r"\b(?:FROM|JOIN)\s+([\w.]+)", re.IGNORECASE)


@dataclass(frozen=True)
class LineageEdge:
    source_table: str
    target_table: str
    source_file: str


def strip_comments(sql: str) -> str:
    return re.sub(r"--.*", "", sql)


def split_statements(sql: str) -> list[str]:
    return [s.strip() for s in sql.split(";") if s.strip()]


def parse_statement(statement: str, source_file: str) -> list[LineageEdge]:
    clean = strip_comments(statement)
    target_match = INSERT_RE.search(clean)
    if not target_match:
        return []

    target_table = target_match.group(1).lower()
    sources = {m.group(1).lower() for m in FROM_JOIN_RE.finditer(clean)}
    sources.discard(target_table)

    return [LineageEdge(src, target_table, source_file) for src in sorted(sources)]


def parse_sql_directory(directory: Path) -> list[LineageEdge]:
    edges = []
    for sql_file in sorted(directory.glob("*.sql")):
        text = sql_file.read_text(encoding="utf-8")
        for statement in split_statements(text):
            edges.extend(parse_statement(statement, sql_file.name))
    return edges


def main():
    base_dir = Path(__file__).resolve().parent.parent
    sql_dir = base_dir / "data" / "sample_sql"

    edges = parse_sql_directory(sql_dir)
    for edge in edges:
        print(f"{edge.source_table:30s} -> {edge.target_table:30s}  ({edge.source_file})")

    print(f"\nParsed {len(edges)} lineage edges from {sql_dir}")


if __name__ == "__main__":
    main()
