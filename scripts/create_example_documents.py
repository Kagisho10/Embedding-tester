from pathlib import Path

import fitz
import pandas as pd
from openpyxl import load_workbook
from openpyxl.drawing.image import Image as ExcelImage
from PIL import Image, ImageDraw
from docx import Document


DOCUMENTS_FOLDER = Path("documents")
ASSETS_FOLDER = DOCUMENTS_FOLDER / "_assets"


def create_ocr_sample_image(path: Path) -> None:
    image = Image.new("RGB", (760, 220), "white")
    draw = ImageDraw.Draw(image)
    draw.text((30, 40), "OCR IMAGE NOTE", fill="black")
    draw.text((30, 90), "Students must submit proof of income by 30 June.", fill="black")
    draw.text((30, 140), "This sentence is inside a picture.", fill="black")
    image.save(path)


def create_pdf(path: Path, image_path: Path) -> None:
    doc = fitz.open()
    page = doc.new_page()
    text = (
        "University Funding Guide\n\n"
        "Students can apply for need-based financial aid, merit scholarships, "
        "and emergency bursaries. Applications should be submitted before "
        "30 June. Late applications may be reviewed only if funds remain."
    )
    page.insert_textbox((72, 72, 520, 740), text, fontsize=12)
    page.insert_image((72, 260, 520, 390), filename=image_path)
    doc.save(path)
    doc.close()


def create_docx(path: Path, image_path: Path) -> None:
    doc = Document()
    doc.add_heading("Student Support Notes", level=1)
    doc.add_paragraph(
        "Financial aid is available for students whose household income is "
        "below the required threshold."
    )
    doc.add_paragraph(
        "Students should prepare proof of income, academic records, and a "
        "completed application form."
    )

    table = doc.add_table(rows=1, cols=3)
    header_cells = table.rows[0].cells
    header_cells[0].text = "Support Type"
    header_cells[1].text = "Who Qualifies"
    header_cells[2].text = "Deadline"

    row_cells = table.add_row().cells
    row_cells[0].text = "Merit scholarship"
    row_cells[1].text = "High academic achievers"
    row_cells[2].text = "15 May"

    row_cells = table.add_row().cells
    row_cells[0].text = "Emergency bursary"
    row_cells[1].text = "Students with sudden financial hardship"
    row_cells[2].text = "Open all year"

    doc.add_paragraph("The image below contains text that OCR can read.")
    doc.add_picture(str(image_path))

    doc.save(path)


def create_xlsx(path: Path, image_path: Path) -> None:
    funding_rows = pd.DataFrame(
        [
            {
                "Programme": "Need-based aid",
                "Requirement": "Household income documents",
                "Contact": "financial-aid@example.edu",
            },
            {
                "Programme": "Textbook grant",
                "Requirement": "Registered undergraduate student",
                "Contact": "student-support@example.edu",
            },
        ]
    )
    deadlines = pd.DataFrame(
        [
            {"Item": "Funding application", "Date": "30 June"},
            {"Item": "Scholarship application", "Date": "15 May"},
        ]
    )

    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        funding_rows.to_excel(writer, sheet_name="Funding", index=False)
        deadlines.to_excel(writer, sheet_name="Deadlines", index=False)

    workbook = load_workbook(path)
    sheet = workbook["Funding"]
    sheet.add_image(ExcelImage(str(image_path)), "E2")
    workbook.save(path)


def main() -> None:
    DOCUMENTS_FOLDER.mkdir(exist_ok=True)
    ASSETS_FOLDER.mkdir(exist_ok=True)
    image_path = ASSETS_FOLDER / "ocr_sample.png"
    create_ocr_sample_image(image_path)
    create_pdf(DOCUMENTS_FOLDER / "example_funding.pdf", image_path)
    create_docx(DOCUMENTS_FOLDER / "example_support.docx", image_path)
    create_xlsx(DOCUMENTS_FOLDER / "example_finance.xlsx", image_path)
    print("Created example documents in documents/")


if __name__ == "__main__":
    main()
