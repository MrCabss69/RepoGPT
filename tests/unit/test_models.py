"""Tests for AnalysisConf and RuntimeConf dataclasses."""

from pathlib import Path

from repogpt.models import AnalysisConf, RuntimeConf


def test_analysis_conf_default_values() -> None:
    """Test AnalysisConf has correct defaults (domain concerns)."""
    conf = AnalysisConf(repo_path=Path("/tmp/test"))

    assert conf.repo_path == Path("/tmp/test")
    assert conf.include_tests is False
    assert conf.max_file_size == 2_000_000
    assert conf.languages is None


def test_analysis_conf_with_custom_values() -> None:
    """Test AnalysisConf accepts custom values."""
    conf = AnalysisConf(
        repo_path=Path("/tmp/test"),
        include_tests=True,
        max_file_size=5_000_000,
        languages=["py", "md"],
    )

    assert conf.include_tests is True
    assert conf.max_file_size == 5_000_000
    assert conf.languages == ["py", "md"]


def test_runtime_conf_default_values() -> None:
    """Test RuntimeConf has correct defaults (execution concerns)."""
    conf = RuntimeConf()

    assert conf.output is None
    assert conf.flatten_kind == "node"
    assert conf.output_format == "json"
    assert conf.to_stdout is False
    assert conf.log_level == "INFO"
    assert conf.fail_fast is False


def test_runtime_conf_with_custom_values() -> None:
    """Test RuntimeConf accepts custom values."""
    conf = RuntimeConf(
        output=Path("/tmp/output.json"),
        flatten_kind="file",
        output_format="ndjson",
        to_stdout=True,
        log_level="DEBUG",
        fail_fast=True,
    )

    assert conf.output == Path("/tmp/output.json")
    assert conf.flatten_kind == "file"
    assert conf.output_format == "ndjson"
    assert conf.to_stdout is True
    assert conf.log_level == "DEBUG"
    assert conf.fail_fast is True


def test_configs_are_independent() -> None:
    """Test that AnalysisConf and RuntimeConf are truly separate."""
    analysis = AnalysisConf(repo_path=Path("/tmp/test"))
    runtime = RuntimeConf()

    # AnalysisConf should not have runtime fields
    assert not hasattr(analysis, "output")
    assert not hasattr(analysis, "flatten_kind")
    assert not hasattr(analysis, "output_format")
    assert not hasattr(analysis, "to_stdout")
    assert not hasattr(analysis, "log_level")
    assert not hasattr(analysis, "fail_fast")

    # RuntimeConf should not have analysis fields
    assert not hasattr(runtime, "repo_path")
    assert not hasattr(runtime, "include_tests")
    assert not hasattr(runtime, "max_file_size")
    assert not hasattr(runtime, "languages")
