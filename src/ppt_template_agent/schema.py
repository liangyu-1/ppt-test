from __future__ import annotations

from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Any


@dataclass(slots=True)
class LayoutSignals:
    has_title: bool
    text_block_count: int
    image_count: int
    table_count: int
    chart_count: int
    other_shape_count: int


@dataclass(slots=True)
class SlideSummary:
    slide_number: int
    title: str
    text_blocks: list[str]
    notes: str
    page_type: str
    layout: LayoutSignals


@dataclass(slots=True)
class PresentationSummary:
    file_name: str
    file_path: str
    total_slides: int
    topic_keywords: list[str]
    page_type_sequence: list[str]
    slides: list[SlideSummary] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    @classmethod
    def from_path(cls, path: Path, slides: list[SlideSummary], warnings: list[str] | None = None) -> "PresentationSummary":
        keywords = _derive_keywords(slides)
        return cls(
            file_name=path.name,
            file_path=str(path.resolve()),
            total_slides=len(slides),
            topic_keywords=keywords,
            page_type_sequence=[slide.page_type for slide in slides],
            slides=slides,
            warnings=warnings or [],
        )

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(slots=True)
class CorpusTemplateAnalysis:
    corpus_overview: dict[str, Any]
    presentations: list[PresentationSummary]

    def to_prompt_payload(self) -> dict[str, Any]:
        return {
            "corpus_overview": self.corpus_overview,
            "presentations": [presentation.to_dict() for presentation in self.presentations],
        }


@dataclass(slots=True)
class LLMAnalysisResult:
    report_markdown: str
    template_markdown: str
    warnings: list[str] = field(default_factory=list)


def _derive_keywords(slides: list[SlideSummary]) -> list[str]:
    frequencies: dict[str, int] = {}
    for slide in slides:
        candidates = [slide.title, *slide.text_blocks[:2]]
        for candidate in candidates:
            for token in _tokenize(candidate):
                frequencies[token] = frequencies.get(token, 0) + 1
    ranked = sorted(frequencies.items(), key=lambda item: (-item[1], item[0]))
    return [word for word, _ in ranked[:8]]


def _tokenize(text: str) -> list[str]:
    compact = "".join(ch if ch.isalnum() else " " for ch in text)
    return [part for part in compact.split() if len(part) >= 2]

