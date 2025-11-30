"""Publisher que soporta JSON, NDJSON y STDOUT."""

from __future__ import annotations

import dataclasses
import json
import os
import sys
from collections.abc import Generator
from typing import Any

import structlog

from repogpt.core.ports import PublisherPort
from repogpt.models import AnalysisConf, FormatterProtocol, PipelineResult, RuntimeConf
from repogpt.utils.tree_utils import flatten_tree

logger = structlog.get_logger(__name__)


class SimplePublisher(PublisherPort):
    def __init__(self, formatters: dict[str, FormatterProtocol] | None = None) -> None:
        self.formatters = formatters or {}

    def _yield_serialized_nodes(
        self, r: PipelineResult, runtime_conf: RuntimeConf
    ) -> Generator[dict[str, Any], None, None]:
        """Genera los objetos listos para json.dumps según flatten_kind."""
        if r.root is None:
            return  # fail handled elsewhere

        root = r.root
        if runtime_conf.flatten_kind == "node":
            nodes = flatten_tree(root)
        else:  # file
            nodes = [dataclasses.asdict(root)]

        for node in nodes:
            node.update(
                {
                    "path": str(r.path),
                    "lang": r.language,
                    **r.file_info,
                }
            )
            yield node

    def publish(
        self,
        results: list[PipelineResult],
        analysis_conf: AnalysisConf,
        runtime_conf: RuntimeConf,
    ) -> None:  # noqa: D401
        failures = [r for r in results if r.root is None]
        successes = [r for r in results if r.root is not None]

        # Check if we have a custom formatter for this output_format
        formatter = self.formatters.get(runtime_conf.output_format)

        if formatter:
            # Custom format (Tree, XML, Skeleton)
            # Usually these formats output to STDOUT or a single file, but per-file?
            # If we are outputting a "Map", we want one big tree.
            # If we are outputting "Source", we might want concatenated.
            # The FormatterProtocol takes a root node and returns a string.
            # We need to aggregate these strings.
            
            output_content = []
            for res in successes:
                if res.root:
                    output_content.append(formatter.format(res.root))
            
            final_output = "\n".join(output_content)
            
            sink_stdout = (
                runtime_conf.to_stdout
                or runtime_conf.output is None
            )
            
            if sink_stdout:
                sys.stdout.write(final_output + "\n")
            else:
                output_path = runtime_conf.output or os.path.join(os.getcwd(), "analysis.txt")
                with open(output_path, "w", encoding="utf-8") as fh:
                    fh.write(final_output + "\n")
                logger.info(
                    "analysis saved",
                    path=output_path,
                    ok=len(successes),
                    fails=len(failures),
                )

        else:
            # Default JSON/NDJSON logic
            data_iterables: list[Generator[dict[str, Any], None, None]] = []
            for res in results:
                if res.root is None:
                    continue
                data_iterables.append(self._yield_serialized_nodes(res, runtime_conf))

            def line_iter() -> Generator[dict[str, Any], None, None]:
                for it in data_iterables:
                    yield from it

            sink_stdout = (
                runtime_conf.to_stdout
                or (
                    runtime_conf.output is None
                    and runtime_conf.output_format == "ndjson"
                )
            )
            if sink_stdout:
                self._write_stream(line_iter(), runtime_conf)
            else:
                output_path = runtime_conf.output or os.path.join(
                    os.getcwd(), "analysis.json"
                )
                with open(output_path, "w", encoding="utf-8") as fh:
                    if runtime_conf.output_format == "json":
                        json.dump(list(line_iter()), fh, ensure_ascii=False, indent=2)
                    else:  # ndjson
                        for obj in line_iter():
                            fh.write(json.dumps(obj, ensure_ascii=False) + "\n")
                logger.info(
                    "analysis saved",
                    path=output_path,
                    ok=len(successes),
                    fails=len(failures),
                )

        if failures:
            print("Failed files:", file=sys.stderr)
            for f in failures:
                logger.error("parse error", path=str(f.path), error=f.error)

    @staticmethod
    def _write_stream(
        objs: Generator[dict[str, Any], None, None], runtime_conf: RuntimeConf
    ) -> None:
        """Escribe a stdout según formato."""
        stream = sys.stdout
        if runtime_conf.output_format == "json":
            json.dump(list(objs), stream, ensure_ascii=False, indent=2)
            stream.write("\n")
        else:  # ndjson
            for obj in objs:
                stream.write(json.dumps(obj, ensure_ascii=False) + "\n")
