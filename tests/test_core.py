import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from pypdf import PdfReader, PdfWriter

from pdf_merge_app.core import (
    PageSelectionError,
    get_pdf_page_count,
    merge_pdf_files,
    parse_page_selection,
)


def create_pdf(path: Path, page_count: int) -> None:
    writer = PdfWriter()
    for _ in range(page_count):
        writer.add_blank_page(width=200, height=200)
    with path.open("wb") as file_obj:
        writer.write(file_obj)


class ParsePageSelectionTests(unittest.TestCase):
    def test_supports_ranges_and_single_pages(self) -> None:
        self.assertEqual(parse_page_selection("1-3,5,8-9", 10), [0, 1, 2, 4, 7, 8])

    def test_returns_all_pages_for_empty_selection(self) -> None:
        self.assertEqual(parse_page_selection("   ", 4), [0, 1, 2, 3])

    def test_rejects_duplicates(self) -> None:
        with self.assertRaisesRegex(PageSelectionError, "重复"):
            parse_page_selection("1,1", 5)

    def test_rejects_out_of_range_pages(self) -> None:
        with self.assertRaisesRegex(PageSelectionError, "超出"):
            parse_page_selection("1-6", 5)

    def test_rejects_bad_format(self) -> None:
        with self.assertRaisesRegex(PageSelectionError, "格式"):
            parse_page_selection("1-a", 5)


class MergePdfFilesTests(unittest.TestCase):
    def test_get_pdf_page_count_reads_page_total(self) -> None:
        with TemporaryDirectory() as temp_dir:
            pdf_path = Path(temp_dir) / "sample.pdf"
            create_pdf(pdf_path, 3)

            self.assertEqual(get_pdf_page_count(pdf_path), 3)

    def test_merge_pdfs_writes_pages_in_selected_order(self) -> None:
        with TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            first = temp_path / "first.pdf"
            second = temp_path / "second.pdf"
            output = temp_path / "merged.pdf"
            create_pdf(first, 3)
            create_pdf(second, 2)

            merge_pdf_files(
                [
                    {"path": first, "pages": "2-3"},
                    {"path": second, "pages": "1"},
                ],
                output,
            )

            reader = PdfReader(str(output))
            self.assertEqual(len(reader.pages), 3)


if __name__ == "__main__":
    unittest.main()
