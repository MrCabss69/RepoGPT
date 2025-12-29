from __future__ import annotations

from repogpt.models import CodeNode, FormatterProtocol, NodeType


class TreeFormatter(FormatterProtocol):
    """Formats a CodeNode tree as an ASCII tree."""

    def format(self, root: CodeNode) -> str:
        lines: list[str] = []
        # Root is usually the file
        lines.append(f"{root.path} ({root.metrics.get('lines_of_code', '?')} loc)")
        self._visit(root, lines, prefix="")
        return "\n".join(lines)

    def _visit(self, node: CodeNode, lines: list[str], prefix: str) -> None:
        # Filter children to show? Maybe we show everything.
        children = node.children
        count = len(children)

        for i, child in enumerate(children):
            is_last = i == count - 1
            connector = "└── " if is_last else "├── "

            # Info string
            name = child.name or ""
            info = f"{child.type}: {name}" if name else f"{child.type}"
            if child.type == NodeType.FUNCTION:
                # Maybe show args?
                pass

            lines.append(f"{prefix}{connector}{info}")

            new_prefix = prefix + ("    " if is_last else "│   ")
            self._visit(child, lines, new_prefix)
