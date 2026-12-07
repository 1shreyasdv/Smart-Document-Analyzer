"""Gemini on Vertex AI helper functions for structured document extraction."""

import json
import re
from typing import Any

from google import genai
from google.genai import errors as genai_errors
from google.genai import types
from pydantic import BaseModel, Field


class GeminiServiceError(Exception):
    """Raised when Gemini on Vertex AI fails or returns invalid JSON."""


class DocumentExtractionSchema(BaseModel):
    """Schema enforced on Gemini's JSON response."""

    document_type: str = Field(
        description="Type of document, e.g., Invoice, Receipt, ID Card, Bill, or Unknown"
    )
    name: str = Field(
        description="Person, company, or merchant name associated with the document, or 'N/A'"
    )
    date: str = Field(
        description="Primary document date (prefer YYYY-MM-DD if available), or 'N/A'"
    )
    invoice_or_id_number: str = Field(
        description="Invoice number, receipt number, or ID number, or 'N/A'"
    )
    total_amount: str = Field(
        description="Total amount shown on the document (numeric string like '1250.00'), or 'N/A'"
    )
    currency: str = Field(
        description="Currency code or symbol (such as INR, USD, EUR), or 'N/A'"
    )
    summary: str = Field(
        description="A clear 2-line summary describing who issued the document and what it is for."
    )


EXPECTED_FIELDS = (
    "document_type",
    "name",
    "date",
    "invoice_or_id_number",
    "total_amount",
    "currency",
    "summary",
)


def _parse_json_safely(raw_output: str) -> dict[str, Any]:
    """Parse Gemini's JSON text output safely, stripping markdown fences if present."""
    if not raw_output or not raw_output.strip():
        raise GeminiServiceError("Gemini returned an empty response.")

    cleaned = raw_output.strip()
    # In case a model ever wraps JSON in ```json ... ``` fences, strip them cleanly.
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
        cleaned = re.sub(r"\s*```$", "", cleaned)

    try:
        parsed = json.loads(cleaned)
    except json.JSONDecodeError as exc:
        raise GeminiServiceError(
            "Gemini returned a response that could not be parsed as valid JSON. "
            "Please try analyzing the document again."
        ) from exc

    if not isinstance(parsed, dict):
        raise GeminiServiceError(
            "Gemini returned JSON, but not in the expected object format."
        )

    # Guarantee every expected key is present as a clean string for table & Firestore storage.
    normalized: dict[str, str] = {}
    for key in EXPECTED_FIELDS:
        value = parsed.get(key)
        if value is None or str(value).strip() == "":
            normalized[key] = "N/A"
        else:
            normalized[key] = str(value).strip()

    return normalized


def extract_structured_fields(
    extracted_text: str,
    project_id: str,
    region: str = "asia-south1",
    model_name: str = "gemini-3.5-flash",
) -> dict[str, str]:
    """Send OCR text to Gemini on Vertex AI and return structured document fields.

    Args:
        extracted_text: Plain text obtained from Cloud Vision OCR.
        project_id: Google Cloud project ID.
        region: Vertex AI location (defaults to 'asia-south1').
        model_name: Vertex AI Gemini model ID (defaults to 'gemini-3.5-flash').

    Returns:
        Dictionary containing document_type, name, date, invoice_or_id_number,
        total_amount, currency, and summary.
    """
    if not project_id:
        raise GeminiServiceError(
            "PROJECT_ID is not configured. Please set it in your environment."
        )
    if not extracted_text or not extracted_text.strip():
        raise GeminiServiceError(
            "Cannot analyze empty text. Please make sure the document contains readable text."
        )

    prompt = (
        "You are an expert document information extractor. Read the OCR text below from an "
        "uploaded document (such as an invoice, receipt, or ID card) and extract the requested "
        "fields accurately.\n\n"
        "Rules:\n"
        "- If a field is missing or cannot be determined from the text, set it to 'N/A'.\n"
        "- Keep 'summary' to exactly 2 concise lines explaining what the document is, who issued "
        "it, and the key details.\n"
        "- Return ONLY valid JSON matching the schema.\n\n"
        f"OCR TEXT:\n{extracted_text}"
    )

    try:
        # Use the unified google-genai SDK routed through Vertex AI with ADC.
        client = genai.Client(
            vertexai=True,
            project=project_id,
            location=region or "asia-south1",
        )
        response = client.models.generate_content(
            model=model_name or "gemini-3.5-flash",
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0.1,
                response_mime_type="application/json",
                response_schema=DocumentExtractionSchema,
            ),
        )
    except genai_errors.APIError as exc:
        raise GeminiServiceError(
            f"Vertex AI Gemini API error: {exc.message or str(exc)}"
        ) from exc
    except Exception as exc:
        raise GeminiServiceError(
            f"Failed to call Gemini on Vertex AI: {exc}"
        ) from exc

    return _parse_json_safely(response.text or "")
