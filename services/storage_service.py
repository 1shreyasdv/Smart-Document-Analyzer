"""Cloud Storage helper functions for uploading user documents."""

from datetime import datetime, timezone
import os
import re
import uuid

from google.cloud import storage
from google.cloud.exceptions import GoogleCloudError


class StorageServiceError(Exception):
    """Raised when uploading a file to Google Cloud Storage fails."""


def _sanitize_filename(filename: str) -> str:
    """Clean a file name so it is safe to store as a Cloud Storage object key."""
    base_name = os.path.basename(filename or "document")
    # Replace anything other than letters, numbers, dots, hyphens, or underscores.
    cleaned = re.sub(r"[^A-Za-z0-9._-]", "_", base_name)
    return cleaned or "document"


def upload_file_to_gcs(
    file_bytes: bytes,
    filename: str,
    content_type: str,
    bucket_name: str,
    project_id: str | None = None,
) -> str:
    """Upload the raw file bytes to Google Cloud Storage and return its gs:// path.

    Args:
        file_bytes: Raw bytes of the uploaded image or PDF.
        filename: Original name of the uploaded file.
        content_type: MIME type (for example, 'image/png' or 'application/pdf').
        bucket_name: Name of the target Cloud Storage bucket.
        project_id: Optional Google Cloud project ID (uses ADC defaults if omitted).

    Returns:
        The full GCS URI string, such as 'gs://my-bucket/uploads/20261205_abc_invoice.pdf'.
    """
    if not bucket_name:
        raise StorageServiceError(
            "BUCKET_NAME is not configured. Please set it in your environment."
        )
    if not file_bytes:
        raise StorageServiceError("Cannot upload an empty file.")

    safe_name = _sanitize_filename(filename)
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    unique_id = uuid.uuid4().hex[:8]
    blob_name = f"uploads/{timestamp}_{unique_id}_{safe_name}"

    try:
        # Application Default Credentials (ADC) are picked up automatically here.
        client = storage.Client(project=project_id or None)
        bucket = client.bucket(bucket_name)
        blob = bucket.blob(blob_name)
        blob.upload_from_string(file_bytes, content_type=content_type)
    except GoogleCloudError as exc:
        raise StorageServiceError(
            f"Google Cloud Storage upload failed: {exc}"
        ) from exc
    except Exception as exc:
        raise StorageServiceError(
            f"Unexpected error while uploading to Cloud Storage: {exc}"
        ) from exc

    return f"gs://{bucket_name}/{blob_name}"
