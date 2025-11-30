"""Ports: firmas ajustadas pero conceptualmente iguales."""

from __future__ import annotations

from pathlib import Path
from typing import Protocol

from repogpt.models import AnalysisConf, CollectionResult, PipelineResult, RuntimeConf


class CollectorPort(Protocol):
    def collect(self, conf: AnalysisConf) -> CollectionResult:  # noqa: D401
        ...


class PipelinePort(Protocol):
    def process(self, file: Path, conf: AnalysisConf) -> PipelineResult:  # noqa: D401
        ...


class PublisherPort(Protocol):
    def publish(
        self, results: list[PipelineResult], analysis_conf: AnalysisConf, runtime_conf: RuntimeConf
    ) -> None:  # noqa: D401
        ...
