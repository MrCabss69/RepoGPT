from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

import structlog

from repogpt.adapters.collector.simple_collector import SimpleCollector
from repogpt.adapters.parser import parsers
from repogpt.adapters.pipeline.simple_pipeline import SimplePipeline
from repogpt.adapters.publisher.simple_publisher import SimplePublisher
from repogpt.core.service import CodeRepoAnalysisService
from repogpt.models import AnalysisConf, RuntimeConf
from repogpt.adapters.formatters.python_skeleton_formatter import PythonSkeletonFormatter
from repogpt.adapters.formatters.tree_formatter import TreeFormatter
from repogpt.adapters.formatters.xml_formatter import XMLFormatter
from repogpt.adapters.formatters.toon_formatter import ToonFormatter
from repogpt.adapters.formatters.graph_formatter import GraphFormatter

LEVELS: dict[str, int] = {"DEBUG": logging.DEBUG, "INFO": logging.INFO}


def _configure_logging(level: str) -> None:
    logging.basicConfig(level=LEVELS[level], format="%(message)s", stream=sys.stderr)
    structlog.configure(
        wrapper_class=structlog.make_filtering_bound_logger(LEVELS[level]),
        logger_factory=structlog.PrintLoggerFactory(file=sys.stderr),
    )


def main() -> int:  # noqa: D401
    parser = argparse.ArgumentParser(
        description="Analyze a code repository and output structured summaries.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument(
        "repo_path",
        help="Path to the repository to analyze.",
    )
    parser.add_argument(
        "--include-tests",
        action="store_true",
        help="Include tests/ and test_*.py files in the analysis.",
    )
    parser.add_argument(
        "--flatten",
        choices=["node", "file"],
        default="node",
        help=("'node' emits every CodeNode; 'file' emits only the root node per file."),
    )
    parser.add_argument(
        "--format",
        choices=["json", "ndjson"],
        default="json",
        help=("Output container: 'json' is a single JSON list, 'ndjson' is one object per line."),
    )
    parser.add_argument(
        "--view",
        choices=[
            "human:map",
            "human:api",
            "human:code",
            "llm:map",
            "llm:interface",
            "llm:source",
            "llm:toon",
            "llm:graph",
        ],
        help=("Preset view mode for Human or LLM consumption. Overrides --format and --flatten."),
    )
    parser.add_argument(
        "--stdout",
        action="store_true",
        help="Write analysis to stdout instead of a file.",
    )
    parser.add_argument(
        "-o",
        "--output",
        help="Output file path. Ignored when --stdout is set.",
    )
    parser.add_argument(
        "--languages",
        help=("Comma-separated list of file extensions to include, for example 'py,md'."),
    )
    # phase‑3 flags
    parser.add_argument(
        "--log-level",
        choices=["INFO", "DEBUG"],
        default="INFO",
        help="Logging verbosity for structlog (INFO or DEBUG).",
    )
    parser.add_argument(
        "--fail-fast",
        action="store_true",
        help="Abort on first parser error and exit with status 1.",
    )

    args = parser.parse_args()

    _configure_logging(args.log_level)
    log = structlog.get_logger()

    langs = [s.strip().lower() for s in args.languages.split(",")] if args.languages else None
    to_stdout = args.stdout or (args.output and Path(args.output).as_posix() == "/dev/stdout")

    # View preset logic
    output_format = args.format
    if args.view:
        if args.view == "human:map":
            output_format = "tree"
        elif args.view == "llm:map":
            output_format = "xml_map"
        elif args.view == "llm:interface":
            output_format = "skeleton"
        elif args.view == "llm:source":
            output_format = "xml_source"
        elif args.view == "llm:toon":
            output_format = "toon"
        elif args.view == "llm:graph":
            output_format = "graph"
        # For unimplemented views, fallback or error?
        # human:api -> skeleton (readable enough for now)
        elif args.view == "human:api":
            output_format = "skeleton"
        # human:code -> not implemented yet, fallback to json?
        # Let's just warn or use tree for now.
        elif args.view == "human:code":
            log.warning("human:code view not fully implemented, using tree")
            output_format = "tree"

    analysis_conf = AnalysisConf(
        repo_path=Path(args.repo_path).resolve(),
        include_tests=args.include_tests,
        languages=langs,
    )

    runtime_conf = RuntimeConf(
        output=None if to_stdout else Path(args.output) if args.output else None,
        flatten_kind=args.flatten,
        output_format=output_format,
        to_stdout=to_stdout,
        log_level=args.log_level,
        fail_fast=args.fail_fast,
    )

    log.info(
        "starting run",
        repo=str(analysis_conf.repo_path),
        format=runtime_conf.output_format,
    )

    # Register formatters
    formatters = {
        "tree": TreeFormatter(),
        "xml_map": XMLFormatter(mode="map", base_path=Path.cwd()),
        "xml_source": XMLFormatter(mode="source", base_path=Path.cwd()),
        "skeleton": PythonSkeletonFormatter(),
        "toon": ToonFormatter(),
        "graph": GraphFormatter(),
    }

    CodeRepoAnalysisService(
        collector=SimpleCollector(),
        pipeline=SimplePipeline(parsers=parsers, processors={}),
        publisher=SimplePublisher(formatters=formatters),
    ).run(analysis_conf=analysis_conf, runtime_conf=runtime_conf)

    return 0


if __name__ == "__main__":
    sys.exit(main())
