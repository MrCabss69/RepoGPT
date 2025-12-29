from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from repogpt.models import CodeNode, FormatterProtocol, NodeType


class GraphFormatter(FormatterProtocol):
    """Formats a CodeNode tree as a simple import graph in NDJSON.

    Each line represents one edge of the form:
        {"from": "path/to/file.py", "import": "module", "dep_type": "internal|external"}
    """

    def format(self, root: CodeNode) -> str:
        edges: list[dict[str, Any]] = []

        from_path = root.path or "unknown"
        root_pkg = self._infer_root_package(from_path)

        def classify_target(name: str) -> str:
            module_name = name.split(".")[0]
            if root_pkg and module_name == root_pkg:
                return "internal"
            return "external"

        def walk(node: CodeNode) -> None:
            if node.type == NodeType.IMPORT:
                for dep in node.dependencies:
                    target = dep.get("name")
                    if not target:
                        continue
                    edges.append(
                        {
                            "from": from_path,
                            "import": target,
                            "dep_type": classify_target(target),
                        }
                    )
            for child in node.children:
                walk(child)

        walk(root)

        return "\n".join(json.dumps(e, ensure_ascii=False) for e in edges)

    def _infer_root_package(self, path_str: str) -> str | None:
        """Best-effort inference of the root package name from a file path.

        Assumes layouts like `src/<package>/...` but degrades gracefully.
        """

        try:
            p = Path(path_str)
        except Exception:
            return None

        parts = p.parts
        if "src" in parts:
            idx = parts.index("src")
            if idx + 1 < len(parts):
                return parts[idx + 1]
        return None
