from __future__ import annotations

from repogpt.models import CodeNode, FormatterProtocol, NodeType


class ToonFormatter(FormatterProtocol):
    """Formats a CodeNode tree as TOON (Skeleton Syntax) - Optimized for LLMs."""

    def format(self, root: CodeNode) -> str:
        lines: list[str] = []
        # Module header
        path_str = root.path or "unknown"
        lines.append(f"# MODULE: {path_str}")

        if root.children:
            self._visit_children(root.children, lines, indent=0)

        return "\n".join(lines)

    def _visit_children(self, children: list[CodeNode], lines: list[str], indent: int) -> None:
        for child in children:
            self._visit_node(child, lines, indent)

    def _visit_node(self, node: CodeNode, lines: list[str], indent: int) -> None:
        prefix = "    " * indent

        # Construct the line content
        content = ""

        if node.type == NodeType.IMPORT:
            # Imports usually have signature now
            if node.signature:
                content = node.signature
            else:
                # Fallback if no signature
                content = f"# Import: {node.name}"

        elif node.type in (NodeType.CLASS, NodeType.FUNCTION):
            if node.signature:
                content = f"{node.signature}:"
            else:
                content = f"# {node.type}: {node.name}"

        elif node.type == NodeType.HEADING:
            # Markdown heading
            content = f"# {node.name}"

        elif node.type == NodeType.CODE_BLOCK:
            # Markdown code block
            content = f"# CodeBlock ({node.name})"

        else:
            # Fallback
            content = f"# {node.type}: {node.name}"

        # Add line number comment
        if node.start_line:
            content = f"{content} # L{node.start_line}"

        lines.append(f"{prefix}{content}")

        # Add docstring summary if present
        if node.docstring:
            summary = node.docstring.strip().split("\n")[0].strip()
            if summary:
                # Use triple quotes for robustness, or just comment?
                # User example: """Initialize the Markdown parser."""
                lines.append(f'{prefix}    """{summary}"""')

        # Recurse
        if node.children:
            self._visit_children(node.children, lines, indent + 1)
