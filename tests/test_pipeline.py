from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from ppt_template_agent.config import AppConfig, AnalysisConfig, OllamaConfig
from ppt_template_agent.pipeline import run_analysis
from ppt_template_agent.schema import LLMAnalysisResult


class FakeClient:
    def analyze(self, corpus, language: str) -> LLMAnalysisResult:
        assert corpus.corpus_overview["presentation_count"] == 1
        assert language == "zh-CN"
        return LLMAnalysisResult(
            report_markdown="# 分析报告\n\n内容",
            template_markdown="# 模板草案\n\n内容",
            warnings=[],
        )


class PipelineTest(unittest.TestCase):
    def test_run_analysis_writes_outputs(self) -> None:
        from ppt_template_agent.schema import LayoutSignals, PresentationSummary, SlideSummary

        with TemporaryDirectory() as tmp_dir:
            tmp_path = Path(tmp_dir)
            slide = SlideSummary(
                slide_number=1,
                title="封面",
                text_blocks=["封面"],
                notes="",
                page_type="封面页",
                layout=LayoutSignals(True, 1, 0, 0, 0, 0),
            )
            summary = PresentationSummary.from_path(tmp_path / "sample.pptx", [slide])

            config = AppConfig(ollama=OllamaConfig(), analysis=AnalysisConfig(language="zh-CN"))
            output_dir = tmp_path / "out"

            with patch("ppt_template_agent.pipeline.parse_ppt_directory", return_value=[summary]):
                outputs = run_analysis(str(tmp_path), str(output_dir), config, client=FakeClient())

            self.assertEqual(len(outputs), 2)
            self.assertTrue((output_dir / "分析报告.md").exists())
            self.assertTrue((output_dir / "模板草案.md").exists())


if __name__ == "__main__":
    unittest.main()
