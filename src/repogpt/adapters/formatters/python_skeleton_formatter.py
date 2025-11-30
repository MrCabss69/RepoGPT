from __future__ import annotations

from repogpt.models import CodeNode, FormatterProtocol, NodeType


class PythonSkeletonFormatter(FormatterProtocol):
    """Formats a CodeNode tree as a Python skeleton (signatures + docstrings)."""

    def format(self, root: CodeNode) -> str:
        lines: list[str] = []
        self._visit(root, lines, indent=0)
        return "\n".join(lines)

    def _visit(self, node: CodeNode, lines: list[str], indent: int) -> None:
        prefix = "    " * indent
        
        if node.type == NodeType.MODULE:
            # Module level: just visit children
            # Maybe add docstring if it exists (CodeNode doesn't capture module docstring
            # explicitly in py_parser yet?
            # Actually py_parser root node doesn't capture docstring, it's in the body.
            # But let's assume if we had it.
            pass

        elif node.type == NodeType.CLASS:
            sig = node.signature or f"class {node.name}:"
            lines.append(f"{prefix}{sig}:")
            if node.docstring:
                lines.append(f'{prefix}    """{node.docstring}"""')
            
            # If no children, add pass
            if not node.children:
                lines.append(f"{prefix}    pass")
            
        elif node.type == NodeType.FUNCTION:
            sig = node.signature or f"def {node.name}(...)"
            lines.append(f"{prefix}{sig}:")
            if node.docstring:
                lines.append(f'{prefix}    """{node.docstring}"""')
            lines.append(f"{prefix}    ...")  # Ellipsis for body
            
            # Functions usually don't have children in our parser unless nested functions/classes
            # If they do, we can visit them.
            
        elif node.type == NodeType.IMPORT:
            # Reconstruct import?
            # We stored dependencies=[{'name': '...', 'type': 'external'}]
            # We don't have the exact import string in CodeNode.
            # We can skip imports for skeleton or try to reconstruct.
            # For now, let's skip imports to keep it clean, or just list them as comments.
            pass

        # Recurse
        # For classes, we indent children.
        # For modules, we don't indent.
        # For functions, we indent if we visit children (nested).
        
        next_indent = indent
        if node.type in (NodeType.CLASS, NodeType.FUNCTION):
            next_indent += 1
        
        for child in node.children:
            self._visit(child, lines, next_indent)
            
        # Add a blank line after top-level definitions for readability
        if indent == 0 and node.type != NodeType.MODULE:
            lines.append("")
