from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

from pypdf import PdfReader, PdfWriter


class PageSelectionError(ValueError):
    """Raised when the user enters an invalid page selection string."""


@dataclass(frozen=True)
class PdfSelection:
    path: Path
    pages: str = ""


def get_pdf_page_count(path: Path) -> int:
    reader = PdfReader(str(path))
    return len(reader.pages)


def parse_page_selection(selection_text: str, total_pages: int) -> list[int]:
    if total_pages <= 0:
        raise PageSelectionError("PDF 没有可用页面。")

    cleaned = selection_text.replace(" ", "")
    if not cleaned:
        return list(range(total_pages))

    selected_pages: list[int] = []
    seen_pages: set[int] = set()

    for part in cleaned.split(","):
        if not part:
            raise PageSelectionError("页码格式不正确。")

        if "-" in part:
            bounds = part.split("-")
            if len(bounds) != 2 or not bounds[0] or not bounds[1]:
                raise PageSelectionError("页码格式不正确。")

            start = _parse_positive_page_number(bounds[0])
            end = _parse_positive_page_number(bounds[1])
            if start > end:
                raise PageSelectionError("页码范围格式不正确。")

            for page in range(start, end + 1):
                _append_page(page, total_pages, selected_pages, seen_pages)
            continue

        page = _parse_positive_page_number(part)
        _append_page(page, total_pages, selected_pages, seen_pages)

    return selected_pages


def merge_pdf_files(selections: Iterable[dict[str, object] | PdfSelection], output_path: Path) -> None:
    writer = PdfWriter()

    normalized = [_normalize_selection(item) for item in selections]
    if not normalized:
        raise ValueError("至少需要一个 PDF 文件。")

    for selection in normalized:
        reader = PdfReader(str(selection.path))
        page_indices = parse_page_selection(selection.pages, len(reader.pages))
        for page_index in page_indices:
            writer.add_page(reader.pages[page_index])

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("wb") as file_obj:
        writer.write(file_obj)


def _normalize_selection(item: dict[str, object] | PdfSelection) -> PdfSelection:
    if isinstance(item, PdfSelection):
        return item

    if "path" not in item:
        raise ValueError("缺少 PDF 文件路径。")

    raw_path = item["path"]
    raw_pages = item.get("pages", "")

    return PdfSelection(path=Path(raw_path), pages=str(raw_pages or ""))


def _parse_positive_page_number(text: str) -> int:
    if not text.isdigit():
        raise PageSelectionError("页码格式不正确。")

    page = int(text)
    if page <= 0:
        raise PageSelectionError("页码必须从 1 开始。")
    return page


def _append_page(page_number: int, total_pages: int, selected_pages: list[int], seen_pages: set[int]) -> None:
    if page_number > total_pages:
        raise PageSelectionError(f"页码超出范围，当前 PDF 只有 {total_pages} 页。")

    page_index = page_number - 1
    if page_index in seen_pages:
        raise PageSelectionError("页码存在重复。")

    seen_pages.add(page_index)
    selected_pages.append(page_index)
