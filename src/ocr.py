from io import BytesIO
from pathlib import Path

import numpy as np

from PIL import Image, ImageOps


OCR_MODEL_FOLDER = Path(".easyocr_models")
_reader = None


def is_ocr_available() -> bool:
    """Return True when EasyOCR can be imported."""
    try:
        import easyocr  # noqa: F401
    except ImportError:
        return False

    return True


def get_reader():
    """Load EasyOCR once and keep its downloaded model files in the project."""
    global _reader

    if _reader is None:
        import easyocr

        OCR_MODEL_FOLDER.mkdir(exist_ok=True)
        _reader = easyocr.Reader(
            ["en"],
            gpu=False,
            model_storage_directory=str(OCR_MODEL_FOLDER),
            user_network_directory=str(OCR_MODEL_FOLDER),
        )

    return _reader


def image_from_bytes(image_bytes: bytes) -> Image.Image:
    """Open image bytes and return a normal RGB image."""
    image = Image.open(BytesIO(image_bytes))
    return ImageOps.exif_transpose(image).convert("RGB")


def ocr_image(image: Image.Image) -> str:
    """
    Extract text from an image using local EasyOCR.

    This reads text inside the image. It does not describe non-text visual
    content such as people, objects, charts, or diagrams.
    """
    if not is_ocr_available():
        raise RuntimeError(
            "EasyOCR is not installed. Install it with "
            "`python -m pip install easyocr`, then run the app again."
        )

    reader = get_reader()
    results = reader.readtext(np.array(image), detail=0, paragraph=True)
    return " ".join(" ".join(results).split())


def format_ocr_text(text: str) -> str:
    """Make OCR text explicit before it is embedded for search."""
    return f"Text extracted from an image by OCR: {text}"
