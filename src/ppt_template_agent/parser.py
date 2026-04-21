from __future__ import annotations

from pathlib import Path

from .schema import LayoutSignals, PresentationSummary, SlideSummary


SUPPORTED_EXTENSIONS = {".pptx"}


class PPTParseError(RuntimeError):
    pass


def parse_ppt_directory(input_dir: str) -> list[PresentationSummary]:
    directory = Path(input_dir)
    if not directory.exists():
        raise FileNotFoundError(f"Input directory not found: {directory}")
    if not directory.is_dir():
        raise NotADirectoryError(f"Input path is not a directory: {directory}")

    paths = sorted(path for path in directory.iterdir() if path.is_file())
    supported_paths = [path for path in paths if path.suffix.lower() in SUPPORTED_EXTENSIONS]
    if not supported_paths:
        raise FileNotFoundError(f"No supported PPTX files found in: {directory}")

    return [parse_presentation(path) for path in supported_paths]


def parse_presentation(path: Path) -> PresentationSummary:
    if path.suffix.lower() not in SUPPORTED_EXTENSIONS:
        raise PPTParseError(f"Unsupported file type: {path.name}. Only .pptx is supported in v1.")

    try:
        from pptx import Presentation
        from pptx.enum.shapes import MSO_SHAPE_TYPE
    except ImportError as exc:
        raise PPTParseError("python-pptx is required to parse PPTX files.") from exc

    try:
        presentation = Presentation(str(path))
    except Exception as exc:
        raise PPTParseError(f"Failed to open PPTX file: {path.name}") from exc

    slide_summaries: list[SlideSummary] = []
    warnings: list[str] = []

    for index, slide in enumerate(presentation.slides, start=1):
        text_blocks = _extract_text_blocks(slide)
        title = (slide.shapes.title.text.strip() if slide.shapes.title and slide.shapes.title.text else "").strip()
        notes = _extract_notes(slide)
        layout = _extract_layout(slide, MSO_SHAPE_TYPE)
        page_type = _classify_slide(index, len(presentation.slides), title, text_blocks, layout)
        if not title and text_blocks:
            title = text_blocks[0][:80]
            warnings.append(f"{path.name}: slide {index} missing explicit title; inferred from first text block.")
        slide_summaries.append(
            SlideSummary(
                slide_number=index,
                title=title,
                text_blocks=text_blocks,
                notes=notes,
                page_type=page_type,
                layout=layout,
            )
        )

    return PresentationSummary.from_path(path, slide_summaries, warnings)


def _extract_text_blocks(slide) -> list[str]:
    blocks: list[str] = []
    for shape in slide.shapes:
        if not getattr(shape, "has_text_frame", False):
            continue
        text = "\n".join(paragraph.text.strip() for paragraph in shape.text_frame.paragraphs if paragraph.text.strip()).strip()
        if text:
            blocks.append(text)
    return blocks


def _extract_notes(slide) -> str:
    try:
        notes_frame = slide.notes_slide.notes_text_frame
    except Exception:
        return ""
    if notes_frame is None:
        return ""
    return "\n".join(paragraph.text.strip() for paragraph in notes_frame.paragraphs if paragraph.text.strip()).strip()


def _extract_layout(slide, shape_type_enum) -> LayoutSignals:
    text_block_count = 0
    image_count = 0
    table_count = 0
    chart_count = 0
    other_shape_count = 0
    has_title = bool(slide.shapes.title and slide.shapes.title.text and slide.shapes.title.text.strip())

    for shape in slide.shapes:
        if getattr(shape, "has_text_frame", False):
            text = "".join(paragraph.text.strip() for paragraph in shape.text_frame.paragraphs)
            if text:
                text_block_count += 1
        if getattr(shape, "has_table", False):
            table_count += 1
        if getattr(shape, "has_chart", False):
            chart_count += 1

        shape_type = getattr(shape, "shape_type", None)
        if shape_type == shape_type_enum.PICTURE:
            image_count += 1
        elif shape_type not in (shape_type_enum.TEXT_BOX, shape_type_enum.PLACEHOLDER, shape_type_enum.PICTURE):
            other_shape_count += 1

    return LayoutSignals(
        has_title=has_title,
        text_block_count=text_block_count,
        image_count=image_count,
        table_count=table_count,
        chart_count=chart_count,
        other_shape_count=other_shape_count,
    )


def _classify_slide(
    slide_number: int,
    total_slides: int,
    title: str,
    text_blocks: list[str],
    layout: LayoutSignals,
) -> str:
    normalized_title = title.lower()
    combined_text = "\n".join(text_blocks).lower()

    if slide_number == 1:
        return "封面页"
    if "目录" in title or "contents" in normalized_title or "agenda" in normalized_title:
        return "目录页"
    if any(keyword in title for keyword in ("总结", "结论", "thanks", "q&a", "致谢")) or slide_number == total_slides:
        return "总结页"
    if any(keyword in title for keyword in ("附录", "appendix")):
        return "附录页"
    if any(keyword in title for keyword in ("案例", "case")):
        return "案例页"
    if layout.table_count or layout.chart_count or any(keyword in combined_text for keyword in ("同比", "环比", "数据", "指标")):
        return "数据/表格页"
    if layout.image_count and layout.text_block_count >= 2:
        return "图文页"
    if title and len(text_blocks) <= 1 and layout.text_block_count <= 2:
        return "章节过渡页"
    return "正文说明页"

