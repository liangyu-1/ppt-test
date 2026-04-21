from __future__ import annotations

from pathlib import Path

from .schema import LLMAnalysisResult


def write_outputs(output_dir: str, result: LLMAnalysisResult) -> list[Path]:
    directory = Path(output_dir)
    directory.mkdir(parents=True, exist_ok=True)

    report_path = directory / "分析报告.md"
    template_path = directory / "模板草案.md"

    report_path.write_text(result.report_markdown.strip() + "\n", encoding="utf-8")
    template_path.write_text(result.template_markdown.strip() + "\n", encoding="utf-8")
    return [report_path, template_path]

