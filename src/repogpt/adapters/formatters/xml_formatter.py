from __future__ import annotations

from pathlib import Path
from xml.sax.saxutils import escape

from repogpt.models import CodeNode, FormatterProtocol


class XMLFormatter(FormatterProtocol):
    """Formats a CodeNode tree as XML."""

    def __init__(self, mode: str = "map", base_path: Path | None = None) -> None:
        """
        Initialize XMLFormatter.

        Args:
            mode: "map" for repository map (metadata only), "source" for full source code.
            base_path: Optional base path to make paths relative to.
        """
        self.mode = mode
        self.base_path = base_path

    def format(self, root: CodeNode) -> str:
        # Root is the file module
        path_str = root.path or "unknown"

        # Make path relative if base_path is set
        if self.base_path and path_str != "unknown":
            try:
                # Try to make it relative
                path_str = str(Path(path_str).relative_to(self.base_path))
            except ValueError:
                # Keep absolute if not relative to base
                pass

        attrs = f'path="{path_str}" language="{root.language}"'

        if self.mode == "source":
            # Read file content (using original absolute path)
            try:
                content = Path(root.path or "").read_text(encoding="utf-8", errors="replace")
                # Wrap in CDATA
                return f"<{root.type} {attrs}>\n<![CDATA[\n{content}\n]]>\n</{root.type}>"
            except Exception as e:
                return f'<{root.type} {attrs} error="{escape(str(e))}" />'

        else:  # map mode
            # Recursive XML tree
            lines = []
            lines.append(f"<{root.type} {attrs}>")
            self._visit_children(root, lines, indent=1)
            lines.append(f"</{root.type}>")
            return "\n".join(lines)

    def _visit_children(self, node: CodeNode, lines: list[str], indent: int) -> None:
        prefix = "    " * indent
        import_buffer: list[CodeNode] = []

        def flush_imports() -> None:
            if not import_buffer:
                return

            # Group imports
            names = [child.name for child in import_buffer if child.name]
            # Use the line number of the first import
            start_line = import_buffer[0].start_line

            # Create a single <Imports ... /> node
            # We join names with ", "
            joined_names = ", ".join(names)
            lines.append(f'{prefix}<Imports names="{escape(joined_names)}" line="{start_line}" />')
            import_buffer.clear()

        for child in node.children:
            if child.type == "Import":
                import_buffer.append(child)
                continue

            # Non-import node: flush buffer first
            flush_imports()

            # Attributes
            # Name is redundant if signature is present
            name_attr = ""
            if child.name:
                if not child.signature:
                    name_attr = f' name="{escape(child.name)}"'

            sig_attr = f' signature="{escape(child.signature)}"' if child.signature else ""
            line_attr = f' line="{child.start_line}"' if child.start_line else ""

            # Summary from docstring (first line)
            summary_attr = ""
            if child.docstring:
                first_line = child.docstring.strip().split("\n")[0].strip()
                if first_line:
                    summary_attr = f' summary="{escape(first_line)}"'

            # Self-closing if no children
            if not child.children:
                lines.append(
                    f"{prefix}<{child.type}{name_attr}{sig_attr}{line_attr}{summary_attr} />"
                )
            else:
                lines.append(
                    f"{prefix}<{child.type}{name_attr}{sig_attr}{line_attr}{summary_attr}>"
                )
                self._visit_children(child, lines, indent + 1)
                lines.append(f"{prefix}</{child.type}>")

        # Flush any remaining imports at the end
        flush_imports()
