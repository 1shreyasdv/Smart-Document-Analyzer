"""Firestore helper functions for saving and loading document analysis history."""

from datetime import datetime, timezone
from typing import Any

from google.cloud import firestore
from google.cloud.exceptions import GoogleCloudError

COLLECTION_NAME = "analyses"


class FirestoreServiceError(Exception):
    """Raised when reading from or writing to Cloud Firestore fails."""


def _get_client(
    project_id: str | None = None,
    database: str | None = None,
) -> firestore.Client:
    """Create a Firestore client using Application Default Credentials."""
    return firestore.Client(
        project=project_id or None,
        database=database or "(default)",
    )


def save_analysis(
    file_name: str,
    gcs_path: str,
    extracted_fields: dict[str, Any],
    raw_text: str = "",
    content_type: str = "",
    project_id: str | None = None,
    database: str | None = None,
) -> str:
    """Save one document analysis result to the 'analyses' Firestore collection.

    Args:
        file_name: Original file name uploaded by the user.
        gcs_path: Google Cloud Storage gs:// URI where the original file is saved.
        extracted_fields: Structured fields returned by Gemini.
        raw_text: Raw OCR text extracted by Cloud Vision.
        content_type: MIME type of the uploaded file.
        project_id: Optional Google Cloud project ID.
        database: Optional Firestore database ID (defaults to '(default)').

    Returns:
        The auto-generated Firestore document ID.
    """
    if not file_name or not gcs_path:
        raise FirestoreServiceError(
            "Both file_name and gcs_path are required to save an analysis."
        )

    record = {
        "file_name": file_name,
        "gcs_path": gcs_path,
        "timestamp": datetime.now(timezone.utc),
        "extracted_fields": extracted_fields,
        "raw_text": raw_text,
        "content_type": content_type,
    }

    try:
        db = _get_client(project_id, database=database)
        _, doc_ref = db.collection(COLLECTION_NAME).add(record)
        return doc_ref.id
    except GoogleCloudError as exc:
        raise FirestoreServiceError(
            f"Failed to save analysis to Firestore: {exc}"
        ) from exc
    except Exception as exc:
        raise FirestoreServiceError(
            f"Unexpected Firestore error while saving: {exc}"
        ) from exc


def list_analyses(
    limit: int = 50,
    project_id: str | None = None,
    database: str | None = None,
) -> list[dict[str, Any]]:
    """Fetch recent document analyses from Firestore, ordered newest first.

    Args:
        limit: Maximum number of records to return.
        project_id: Optional Google Cloud project ID.
        database: Optional Firestore database ID (defaults to '(default)').

    Returns:
        A list of analysis dictionaries, each including its Firestore 'id'.
    """
    try:
        db = _get_client(project_id, database=database)
        query = (
            db.collection(COLLECTION_NAME)
            .order_by("timestamp", direction=firestore.Query.DESCENDING)
            .limit(limit)
        )
        results: list[dict[str, Any]] = []
        for doc in query.stream():
            data = doc.to_dict() or {}
            data["id"] = doc.id
            results.append(data)
        return results
    except GoogleCloudError as exc:
        raise FirestoreServiceError(
            f"Failed to load analysis history from Firestore: {exc}"
        ) from exc
    except Exception as exc:
        raise FirestoreServiceError(
            f"Unexpected Firestore error while loading history: {exc}"
        ) from exc


def delete_analysis(
    doc_id: str,
    project_id: str | None = None,
    database: str | None = None,
) -> None:
    """Delete one saved analysis document from the 'analyses' Firestore collection.

    Args:
        doc_id: The Firestore document ID to delete.
        project_id: Optional Google Cloud project ID.
        database: Optional Firestore database ID (defaults to '(default)').
    """
    if not doc_id:
        raise FirestoreServiceError("A document ID is required to delete an analysis.")

    try:
        db = _get_client(project_id, database=database)
        db.collection(COLLECTION_NAME).document(doc_id).delete()
    except GoogleCloudError as exc:
        raise FirestoreServiceError(
            f"Failed to delete analysis from Firestore: {exc}"
        ) from exc
    except Exception as exc:
        raise FirestoreServiceError(
            f"Unexpected Firestore error while deleting: {exc}"
        ) from exc
