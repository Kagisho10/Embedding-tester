from dataclasses import dataclass
from pathlib import Path

import fitz
import pandas as pd
from openpyxl import load_workbook
from docx import Document as DocxDocument

from src.ocr import format_ocr_text, image_from_bytes, is_ocr_available, ocr_image


SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".xlsx"}
_warned_about_missing_ocr = False


@dataclass
class DocumentSection:
    """A readable piece of text extracted from a source file."""

    source: str
    location: str
    text: str


def warn_missing_ocr_once() -> None:
    """Explain missing OCR once, without spamming for every image."""
    global _warned_about_missing_ocr

    if not _warned_about_missing_ocr:
        print(
            "OCR note: images were detected, but EasyOCR is not installed. "
            "Run: python -m pip install easyocr"
        )
        _warned_about_missing_ocr = True


def ocr_image_bytes(
    image_bytes: bytes,
    source: Path,
    location: str,
) -> DocumentSection | None:
    """OCR one embedded image and return a document section when text is found."""
    if not is_ocr_available():
        warn_missing_ocr_once()
        return None

    try:
        text = ocr_image(image_from_bytes(image_bytes))
    except Exception as error:
        print(f"Could not OCR image in {source.name} at {location}: {error}")
        return None

    if not text:
        return None

    return DocumentSection(
        source=str(source),
        location=location,
        text=format_ocr_text(text),
    )


def read_pdf(path: Path) -> list[DocumentSection]:
    """Extract text from PDF pages and OCR images/scanned pages when possible."""
    sections: list[DocumentSection] = []

    with fitz.open(path) as pdf:
        for page_number, page in enumerate(pdf, start=1):
            text = page.get_text("text").strip()
            if text:
                sections.append(
                    DocumentSection(
                        source=str(path),
                        location=f"page {page_number}",
                        text=text,
                    )
                )

            if not text and is_ocr_available():
                pixmap = page.get_pixmap(matrix=fitz.Matrix(2, 2), alpha=False)
                image = image_from_bytes(pixmap.tobytes("png"))
                ocr_text = ocr_image(image)
                if ocr_text:
                    sections.append(
                        DocumentSection(
                            source=str(path),
                            location=f"page {page_number} OCR",
                            text=format_ocr_text(ocr_text),
                        )
                    )
            elif not text:
                warn_missing_ocr_once()

            for image_index, image_info in enumerate(page.get_images(full=True), start=1):
                xref = image_info[0]
                image_bytes = pdf.extract_image(xref).get("image", b"")
                section = ocr_image_bytes(
                    image_bytes=image_bytes,
                    source=path,
                    location=f"page {page_number}, image {image_index} OCR",
                )
                if section:
                    sections.append(section)

    return sections


def read_docx(path: Path) -> list[DocumentSection]:
    """Extract text from Word paragraphs, tables, and embedded images."""
    doc = DocxDocument(path)
    sections: list[DocumentSection] = []

    paragraph_text = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
    if paragraph_text:
        sections.append(
            DocumentSection(
                source=str(path),
                location="paragraphs",
                text="\n".join(paragraph_text),
            )
        )

    for table_index, table in enumerate(doc.tables, start=1):
        rows = []
        for row in table.rows:
            cells = [cell.text.strip().replace("\n", " ") for cell in row.cells]
            if any(cells):
                rows.append(" | ".join(cells))

        if rows:
            sections.append(
                DocumentSection(
                    source=str(path),
                    location=f"table {table_index}",
                    text="\n".join(rows),
                )
            )

    image_index = 0
    for part in doc.part.related_parts.values():
        if not part.content_type.startswith("image/"):
            continue

        image_index += 1
        section = ocr_image_bytes(
            image_bytes=part.blob,
            source=path,
            location=f"image {image_index} OCR",
        )
        if section:
            sections.append(section)

    return sections


def read_xlsx(path: Path) -> list[DocumentSection]:
    """Convert each Excel sheet row into readable text and OCR sheet images."""
    sections: list[DocumentSection] = []
    sheets = pd.read_excel(path, sheet_name=None, engine="openpyxl")

    for sheet_name, dataframe in sheets.items():
        dataframe = dataframe.dropna(how="all")
        if dataframe.empty:
            continue

        rows = []
        for row_number, row in dataframe.iterrows():
            parts = []
            for column_name, value in row.items():
                if pd.notna(value):
                    parts.append(f"{column_name}: {value}")

            if parts:
                excel_row_number = row_number + 2
                rows.append(f"Row {excel_row_number}: " + "; ".join(parts))

        if rows:
            sections.append(
                DocumentSection(
                    source=str(path),
                    location=f"sheet '{sheet_name}'",
                    text="\n".join(rows),
                )
            )

    workbook = load_workbook(path)
    for sheet_name in workbook.sheetnames:
        sheet = workbook[sheet_name]
        for image_index, image in enumerate(getattr(sheet, "_images", []), start=1):
            try:
                image_bytes = image._data()
            except Exception as error:
                print(f"Could not read image in {path.name}, sheet {sheet_name}: {error}")
                continue

            section = ocr_image_bytes(
                image_bytes=image_bytes,
                source=path,
                location=f"sheet '{sheet_name}', image {image_index} OCR",
            )
            if section:
                sections.append(section)

    return sections


def read_document(path: Path) -> list[DocumentSection]:
    """Read one supported document and raise a clear error otherwise."""
    extension = path.suffix.lower()

    if extension == ".pdf":
        return read_pdf(path)
    if extension == ".docx":
        return read_docx(path)
    if extension == ".xlsx":
        return read_xlsx(path)

    raise ValueError(
        f"Unsupported file type: {path.name}. "
        f"Supported types are: {', '.join(sorted(SUPPORTED_EXTENSIONS))}"
    )


def load_documents_from_folder(folder: Path) -> list[DocumentSection]:
    """Load all supported documents from a folder."""
    sections: list[DocumentSection] = []

    for path in sorted(folder.iterdir()):
        if not path.is_file():
            continue
        if path.name.startswith("."):
            continue
        if path.name.startswith("~$"):
            continue
        if path.suffix.lower() not in SUPPORTED_EXTENSIONS:
            print(f"Skipping unsupported file: {path.name}")
            continue

        try:
            sections.extend(read_document(path))
        except Exception as error:
            print(f"Could not read {path.name}: {error}")

    return sections
