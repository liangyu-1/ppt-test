from __future__ import annotations

from collections import Counter

from .schema import CorpusTemplateAnalysis, PresentationSummary


def build_corpus_analysis(presentations: list[PresentationSummary]) -> CorpusTemplateAnalysis:
    page_type_counter = Counter()
    keyword_counter = Counter()
    section_title_counter = Counter()
    total_slides = 0

    for presentation in presentations:
        page_type_counter.update(presentation.page_type_sequence)
        keyword_counter.update(presentation.topic_keywords)
        total_slides += presentation.total_slides
        for slide in presentation.slides:
            if slide.title:
                section_title_counter.update([slide.title])

    overview = {
        "presentation_count": len(presentations),
        "total_slides": total_slides,
        "avg_slides_per_presentation": round(total_slides / len(presentations), 2) if presentations else 0,
        "page_type_distribution": dict(page_type_counter.most_common()),
        "high_frequency_keywords": [word for word, _ in keyword_counter.most_common(12)],
        "common_slide_titles": [title for title, _ in section_title_counter.most_common(10)],
    }
    return CorpusTemplateAnalysis(corpus_overview=overview, presentations=presentations)

