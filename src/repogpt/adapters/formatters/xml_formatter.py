from __future__ import annotations

from pathlib import Path
from xml.sax.saxutils import escape

from repogpt.models import CodeNode, FormatterProtocol


class XMLFormatter(FormatterProtocol):
    """Formats a CodeNode tree as XML."""

    def __init__(self, mode: str = "map") -> None:
        """
        Initialize XMLFormatter.

        Args:
            mode: "map" for repository map (metadata only), "source" for full source code.
        """
        self.mode = mode

    def format(self, root: CodeNode) -> str:
        # Root is the file module
        path = root.path or "unknown"
        
        # Calculate size/loc if available
        # Calculate size/loc if available
        # size = root.metrics.get("lines_of_code", 0)  # This is LOC, not bytes.
        # file_info might be needed for bytes size, but CodeNode doesn't have it directly
        # in root.metrics usually?
        # Actually py_parser puts blank_lines and lines_of_code in metrics.
        # PipelineResult has file_info with size (bytes).
        # But Formatter only sees CodeNode.
        # We'll use what we have.
        
        attrs = f'path="{path}" language="{root.language}"'
        
        if self.mode == "source":
            # Read file content
            try:
                content = Path(path).read_text(encoding="utf-8", errors="replace")
                # Wrap in CDATA
                return f"<{root.type} {attrs}>\n<![CDATA[\n{content}\n]]>\n</{root.type}>"
            except Exception as e:
                return f"<{root.type} {attrs} error=\"{escape(str(e))}\" />"
        
        else: # map mode
            # Recursive XML tree
            lines = []
            lines.append(f"<{root.type} {attrs}>")
            self._visit_children(root, lines, indent=1)
            lines.append(f"</{root.type}>")
            return "\n".join(lines)

    def _visit_children(self, node: CodeNode, lines: list[str], indent: int) -> None:
        prefix = "    " * indent
        for child in node.children:
            # Attributes
            name_attr = f' name="{escape(child.name)}"' if child.name else ""
            sig_attr = f' signature="{escape(child.signature)}"' if child.signature else ""
            line_attr = f' line="{child.start_line}"' if child.start_line else ""
            
            # Self-closing if no children
            if not child.children:
                lines.append(f"{prefix}<{child.type}{name_attr}{sig_attr}{line_attr} />")
            else:
                lines.append(f"{prefix}<{child.type}{name_attr}{sig_attr}{line_attr}>")
                self._visit_children(child, lines, indent + 1)
                lines.append(f"{prefix}</{child.type}>")
