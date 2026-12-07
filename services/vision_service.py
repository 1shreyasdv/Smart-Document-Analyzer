"""Cloud Vision OCR helper functions for extracting text from images and PDFs."""

import io

import pymupdf  # PyMuPDF: converts PDF pages into PNG images without external OS tools
from google.api_core.exceptions import GoogleAPIError
from google.cloud import vision
from PIL import Image, UnidentifiedImageError

MAX_PDF_PAGES = 10


class VisionServiceError(Exception):
    """Raised when document validation or Cloud Vision OCR fails."""


def render_pdf_to_images(pdf_bytes: bytes, max_pages: int = MAX_PDF_PAGES) -> list[bytes]:
    """Convert each page of a PDF into PNG bytes for display and Vision OCR.

    Why we do this: Cloud Vision's `document_text_detection` works directly on images
    synchronously, whereas PDFs natively require asynchronous GCS batch jobs. Converting
    pages to PNGs first keeps the pipeline simple, fast, and reliable, and also lets
    us preview the PDF pages directly in Streamlit.
    """
    if not pdf_bytes:
        raise VisionServiceError("The uploaded PDF file is empty.")

    try:
        doc = pymupdf.open(stream=pdf_bytes, filetype="pdf")
    except Exception as exc:
        raise VisionServiceError(
            "Could not open the PDF file. Please check that it is a valid, uncorrupted PDF."
        ) from exc

    try:
        if doc.page_count == 0:
            raise VisionServiceError("The uploaded PDF has no pages.")

        page_images: list[bytes] = []
        pages_to_process = min(doc.page_count, max_pages)
        # 2x zoom (~144 DPI) gives sharp text for OCR while keeping payload sizes small.
        zoom_matrix = pymupdf.Matrix(2.0, 2.0)

        for page_index in range(pages_to_process):
            page = doc.load_page(page_index)
            pixmap = page.get_pixmap(matrix=zoom_matrix, alpha=False)
            page_images.append(pixmap.tobytes("png"))

        return page_images
    finally:
        doc.close()


def validate_image_bytes(image_bytes: bytes) -> None:
    """Verify that the uploaded bytes represent a valid PNG or JPEG image."""
    if not image_bytes:
        raise VisionServiceError("The uploaded image file is empty.")
    try:
        with Image.open(io.BytesIO(image_bytes)) as img:
            img.verify()
    except (UnidentifiedImageError, OSError, ValueError) as exc:
        raise VisionServiceError(
            "The uploaded image appears invalid or corrupted. Please upload a valid PNG or JPG."
        ) from exc


def _ocr_single_image(client: vision.ImageAnnotatorClient, image_bytes: bytes) -> str:
    """Send one image to Cloud Vision's document_text_detection API and return its text."""
    image = vision.Image(content=image_bytes)
    response = client.document_text_detection(image=image)

    if response.error.message:
        raise VisionServiceError(
            f"Cloud Vision API returned an error: {response.error.message}"
        )

    if response.full_text_annotation and response.full_text_annotation.text:
        return response.full_text_annotation.text.strip()

    # Fallback to basic text annotations if full_text_annotation is missing.
    if response.text_annotations:
        return response.text_annotations[0].description.strip()

    return ""


def extract_text_from_document(
    file_bytes: bytes,
    content_type: str,
    page_images: list[bytes] | None = None,
) -> str:
    """Extract all readable text from an image (PNG/JPG) or PDF using Cloud Vision API.

    Args:
        file_bytes: Raw bytes of the uploaded file.
        content_type: MIME type ('image/png', 'image/jpeg', or 'application/pdf').
        page_images: Optional pre-rendered PNG bytes for PDFs to avoid rendering twice.

    Returns:
        Combined plain text extracted from the document.
    """
    if not file_bytes:
        raise VisionServiceError("The uploaded file is empty.")

    try:
        # Uses Application Default Credentials automatically.
        client = vision.ImageAnnotatorClient()

        if content_type == "application/pdf":
            pages = page_images if page_images is not None else render_pdf_to_images(file_bytes)
            extracted_pages: list[str] = []
            for idx, page_png in enumerate(pages, start=1):
                page_text = _ocr_single_image(client, page_png)
                if page_text:
                    if len(pages) > 1:
                        extracted_pages.append(f"--- Page {idx} ---\n{page_text}")
                    else:
                        extracted_pages.append(page_text)
            full_text = "\n\n".join(extracted_pages).strip()
        elif content_type in ("image/png", "image/jpeg"):
            validate_image_bytes(file_bytes)
            full_text = _ocr_single_image(client, file_bytes)
        else:
            raise VisionServiceError(
                f"Unsupported file type '{content_type}'. Please upload a PNG, JPG, or PDF."
            )
    except VisionServiceError:
        raise
    except GoogleAPIError as exc:
        raise VisionServiceError(
            f"Cloud Vision API request failed: {exc.message or str(exc)}"
        ) from exc
    except Exception as exc:
        raise VisionServiceError(
            f"Unexpected error during text extraction: {exc}"
        ) from exc

    if not full_text:
        raise VisionServiceError(
            "No readable text was found in this document. Please try a clearer image or PDF."
        )

    return full_text
