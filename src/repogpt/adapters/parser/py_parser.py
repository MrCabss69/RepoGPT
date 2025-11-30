# repogpt/adapters/parser/py_parser.py

import ast
from typing import Any
from uuid import uuid4

from repogpt.models import CodeNode, NodeType, ParserInput, ParserInterface
from repogpt.utils.text_processing import (
    count_blank_lines,
    extract_comments,
)


class PythonParser(ParserInterface):
    def __init__(self) -> None:
        pass

    def parse(self, input: ParserInput) -> CodeNode:
        path = input.file_path
        content = path.read_text(encoding="utf-8", errors="replace")
        tree = ast.parse(content, filename=str(path))

        # --- Root node (Module) ---
        root = CodeNode(
            id=str(uuid4()),
            type=NodeType.MODULE,
            name=path.stem,
            language="python",
            path=str(path),
            start_line=1,
            end_line=content.count("\n") + 1,
            metrics={
                "blank_lines": count_blank_lines(content),
                "lines_of_code": len(
                    [line for line in content.splitlines() if line.strip()]
                ),
            },
        )

        # --- Extract comments (flat, will associate later)
        comments = extract_comments(content, language="python")

        # --- Build CodeNode tree ---
        self._visit(tree, parent_node=root)

        # --- Associate comments ---
        self._associate_comments(root, comments)

        return root

    def _visit(self, node: ast.AST, parent_node: CodeNode) -> None:
        """Recursively visit AST nodes and build CodeNode instances."""
        for child in ast.iter_child_nodes(node):
            cn = None
            if isinstance(
                child, ast.Import | ast.ImportFrom
            ):  # <-- nuevo (Python 3.10+)
                cn = self._make_import_node(child, parent_node)
            elif isinstance(child, ast.ClassDef):
                cn = self._make_class_node(child, parent_node)
            elif isinstance(child, ast.FunctionDef | ast.AsyncFunctionDef):
                cn = self._make_function_node(child, parent_node)

            if cn:
                parent_node.children.append(cn)
                self._visit(child, parent_node=cn)
            else:
                # Sigue recorriendo (por si hay anidados, ej: funciones en funciones)
                self._visit(child, parent_node=parent_node)

    def _make_import_node(
        self, node: ast.Import | ast.ImportFrom, parent: CodeNode
    ) -> CodeNode:
        imports = [{"name": a.name, "type": "external"} for a in node.names]
        return CodeNode(
            id=str(uuid4()),
            type=NodeType.IMPORT,
            name=None,
            path=parent.path,
            parent_id=parent.id,
            start_line=node.lineno,
            end_line=getattr(node, "end_lineno", node.lineno),
            dependencies=imports,
            language=parent.language,
        )

    def _make_class_node(self, node: ast.ClassDef, parent: CodeNode) -> CodeNode:
        # Reconstruct class signature: class Name(Bases):
        bases = [ast.unparse(b) for b in node.bases]
        kw = [f"{k.arg}={ast.unparse(k.value)}" for k in node.keywords if k.arg]
        all_bases = bases + kw
        bases_str = f"({', '.join(all_bases)})" if all_bases else ""
        signature = f"class {node.name}{bases_str}"

        return CodeNode(
            id=str(uuid4()),
            type=NodeType.CLASS,
            name=node.name,
            path=parent.path,
            parent_id=parent.id,
            start_line=node.lineno,
            end_line=getattr(node, "end_lineno", node.lineno),
            docstring=ast.get_docstring(node),
            signature=signature,
            language=parent.language,
        )

    def _make_function_node(
        self, node: ast.FunctionDef | ast.AsyncFunctionDef, parent: CodeNode
    ) -> CodeNode:
        # Reconstruct function signature
        args_str = ast.unparse(node.args)
        returns = f" -> {ast.unparse(node.returns)}" if node.returns else ""
        prefix = "async " if isinstance(node, ast.AsyncFunctionDef) else ""
        signature = f"{prefix}def {node.name}({args_str}){returns}"

        return CodeNode(
            id=str(uuid4()),
            type=NodeType.FUNCTION,
            name=node.name,
            path=parent.path,
            parent_id=parent.id,
            start_line=node.lineno,
            end_line=getattr(node, "end_lineno", node.lineno),
            docstring=ast.get_docstring(node),
            signature=signature,
            language=parent.language,
        )

    def _associate_comments(
        self, root: CodeNode, comments: list[dict[str, Any]]
    ) -> None:
        """Attach comments to the smallest containing CodeNode by line range."""

        def walk(node: CodeNode, comment: dict[str, Any]) -> CodeNode | None:
            if (
                node.start_line
                and node.end_line
                and node.start_line <= comment["line"] <= node.end_line
            ):
                for child in node.children:
                    found = walk(child, comment)
                    if found:
                        return found
                return node
            return None

        for comment in comments:
            owner = walk(root, comment) or root
            owner.comments.append(comment)


