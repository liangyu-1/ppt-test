from pathlib import Path
import unittest

from ppt_template_agent.aggregator import build_corpus_analysis
from ppt_template_agent.schema import LayoutSignals, PresentationSummary, SlideSummary


def _make_slide(slide_number: int, title: str, page_type: str) -> SlideSummary:
    return SlideSummary(
        slide_number=slide_number,
        title=title,
        text_blocks=[title, "示例内容"],
        notes="",
        page_type=page_type,
        layout=LayoutSignals(
            has_title=True,
            text_block_count=2,
            image_count=0,
            table_count=0,
            chart_count=0,
            other_shape_count=0,
        ),
    )


class AggregatorTest(unittest.TestCase):
    def test_build_corpus_analysis_aggregates_counts(self) -> None:
        presentations = [
            PresentationSummary.from_path(
                path=Path("a.pptx"),
                slides=[_make_slide(1, "封面", "封面页"), _make_slide(2, "市场分析", "正文说明页")],
            ),
            PresentationSummary.from_path(
                path=Path("b.pptx"),
                slides=[_make_slide(1, "封面", "封面页"), _make_slide(2, "总结", "总结页")],
            ),
        ]

        analysis = build_corpus_analysis(presentations)

        self.assertEqual(analysis.corpus_overview["presentation_count"], 2)
        self.assertEqual(analysis.corpus_overview["total_slides"], 4)
        self.assertEqual(analysis.corpus_overview["page_type_distribution"]["封面页"], 2)
        self.assertIn("封面", analysis.corpus_overview["common_slide_titles"])


if __name__ == "__main__":
    unittest.main()
