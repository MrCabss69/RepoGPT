from __future__ import annotations

import json

from repogpt.adapters.formatters.graph_formatter import GraphFormatter
from repogpt.models import CodeNode, NodeType


def make_import_node(path: str, dep_names: list[str]) -> CodeNode:
    return CodeNode(
        id="import-1",
        type=NodeType.IMPORT,
        name=", ".join(dep_names),
        path=path,
        parent_id="root-1",
        start_line=1,
        end_line=1,
        dependencies=[{"name": name, "type": "external"} for name in dep_names],
        language="python",
    )


def test_graph_formatter_emits_edges_for_imports() -> None:
    path = "src/repogpt/example.py"
    root = CodeNode(
        id="root-1",
        type=NodeType.MODULE,
        name="example",
        language="python",
        path=path,
        start_line=1,
        end_line=10,
    )
    root.children.append(make_import_node(path, ["repogpt.utils", "requests"]))

    formatter = GraphFormatter()
    output = formatter.format(root)

    lines = [line for line in output.split("\n") if line.strip()]
    assert len(lines) == 2

    edges = [json.loads(line) for line in lines]
    assert {e["import"] for e in edges} == {"repogpt.utils", "requests"}

    # Heurística: imports al paquete raíz del propio repo se marcan como internos
    by_name = {e["import"]: e for e in edges}
    assert by_name["repogpt.utils"]["dep_type"] == "internal"
    assert by_name["requests"]["dep_type"] == "external"


def test_graph_formatter_handles_no_imports() -> None:
    root = CodeNode(
        id="root-2",
        type=NodeType.MODULE,
        name="empty",
        language="python",
        path="src/repogpt/empty.py",
        start_line=1,
        end_line=1,
    )

    formatter = GraphFormatter()
    output = formatter.format(root)

    assert output == ""
