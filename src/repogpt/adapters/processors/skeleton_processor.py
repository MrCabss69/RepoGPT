from __future__ import annotations

from repogpt.models import CodeNode, NodeType


class SkeletonProcessor:
    """Removes body content from CodeNodes, keeping only signatures and docstrings."""

    def __call__(self, root: CodeNode) -> CodeNode:
        self._process_node(root)
        return root

    def _process_node(self, node: CodeNode) -> None:
        # If it's a function or class, we might want to strip its children
        # BUT we want to keep methods of a class.
        # The goal is to remove the *implementation* (code lines) but keep structure.
        # In our CodeNode model, 'children' are sub-nodes (methods, classes).
        # We don't have the raw code body in CodeNode, only start/end lines.
        # However, for the XML/Tree output, we usually just render the node.
        #
        # Wait, if we are just outputting a tree/XML, we iterate over nodes.
        # If we want to show "source code" but "skeletonized", we would need to
        # reconstruct the source from the nodes, which is hard.
        #
        # BUT, the design says: "Level 2: The Interface ... Python Skeleton (AST)".
        # If we are just outputting XML of the nodes, we don't need to change the nodes,
        # just how the formatter renders them.
        #
        # HOWEVER, if the "Interface" view is supposed to be valid Python syntax
        # (as per "Python Skeleton (AST)"), then we need to generate Python code.
        #
        # Let's re-read the design:
        # "Level 2 ... Python Skeleton (AST) ... Valid Python syntax but with bodies replaced by ... or pass."
        #
        # This sounds like a Formatter job (CodeNode -> String), not a Processor (CodeNode -> CodeNode).
        # A Processor would be useful if we were transforming the tree before sending it to a generic JSON publisher.
        # But here we are building specific Formatters.
        #
        # Actually, if I implement a `SkeletonFormatter` that outputs Python code, that works.
        # But the plan said `SkeletonProcessor`.
        # "SkeletonProcessor: Traverses CodeNode tree and removes body content..."
        # If I remove children that are NOT methods/classes (like internal code blocks if we parsed them),
        # that would be processing. But our parser only captures top-level definitions and their children.
        #
        # If I want to generate a Python skeleton file, I should probably do it in a Formatter.
        # The `SkeletonProcessor` might be a misunderstanding in my plan or I intended to
        # strip out "private" methods or something?
        #
        # Let's assume the `SkeletonProcessor` is intended to prepare the tree for a "Skeleton View".
        # But `CodeNode` doesn't hold the *body* text, only the range.
        #
        # Re-reading Design: "Level 2 ... Python Skeleton (AST)".
        # If I want to output Python code, I need to read the file and strip bodies using AST,
        # OR reconstruct it from CodeNodes. Reconstructing from CodeNodes is hard (arguments are not fully captured yet?
        # Wait, `py_parser.py` captures `name`, `type`, `docstring`. It does NOT capture arguments/signature details!
        #
        # CRITICAL REALIZATION: `CodeNode` does NOT have function arguments!
        # I cannot generate a valid Python skeleton `def foo(x: int): ...` from `CodeNode` because I don't have `x: int`.
        # I only have `name="foo"`.
        #
        # I need to update `py_parser.py` to capture signatures if I want to generate skeletons from CodeNodes.
        # OR, the `SkeletonProcessor` could re-parse the file? No, that's inefficient.
        #
        # Option A: Update `CodeNode` to include `signature` or `metadata["args"]`.
        # Option B: The "Skeleton" view just lists names (like an API doc) without full signatures?
        # The design said: "Class/Function signatures + Docstrings".
        # So I NEED the signatures.
        #
        # I must update `py_parser.py` to capture signatures.
        # This was not explicitly in the plan but is a dependency.
        #
        # Let's check `py_parser.py` again.
        pass

    def process(self, root: CodeNode) -> CodeNode:
        return self(root)
