from __future__ import annotations

from repogpt.models import CodeNode


class SkeletonProcessor:
    """Removes body content from CodeNodes, keeping only signatures and docstrings."""

    def __call__(self, root: CodeNode) -> CodeNode:
        self._process_node(root)
        return root

    def _process_node(self, node: CodeNode) -> None:
        # The SkeletonProcessor is intended to prepare the tree for a "Skeleton View".
        # However, CodeNode doesn't hold the body text, only the range.
        # To generate a valid Python skeleton (signatures + docstrings), we need signatures.
        # Currently, py_parser.py captures name, type, docstring, but not full signatures.
        #
        # Future work:
        # 1. Update py_parser.py to capture signatures.
        # 2. Use a Formatter (e.g. PythonSkeletonFormatter) to generate the skeleton code.
        pass

    def process(self, root: CodeNode) -> CodeNode:
        return self(root)
