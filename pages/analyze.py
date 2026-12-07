"""Analyze page: upload document, preview, run 4-step cloud pipeline, and show results."""

from html import escape

import streamlit as st

from services.firestore_service import FirestoreServiceError, save_analysis
from services.gemini_service import GeminiServiceError, extract_structured_fields
from services.storage_service import StorageServiceError, upload_file_to_gcs
from services.vision_service import (
    VisionServiceError,
    extract_text_from_document,
    render_pdf_to_images,
)
from ui.components import (
    format_file_size,
    load_config,
    render_alert,
    render_document_preview,
    render_full_result_layout,
    render_html,
    render_page_header,
    render_step_tracker,
)

MAX_UPLOAD_MB = 10
MAX_UPLOAD_BYTES = MAX_UPLOAD_MB * 1024 * 1024
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "pdf"}
EXTENSION_TO_MIME = {
    "png": "image/png",
    "jpg": "image/jpeg",
    "jpeg": "image/jpeg",
    "pdf": "application/pdf",
}


def detect_content_type(filename: str, reported_type: str | None) -> str | None:
    """Validate the file extension and return a standard MIME type (or None if unsupported)."""
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if ext not in ALLOWED_EXTENSIONS:
        return None
    expected_mime = EXTENSION_TO_MIME[ext]
    if reported_type and reported_type in (
        "image/png",
        "image/jpeg",
        "image/jpg",
        "application/pdf",
    ):
        return "image/jpeg" if reported_type == "image/jpg" else reported_type
    return expected_mime


def render_analyze_page() -> None:
    """Render the Analyze page with upload validation, 4-step tracker, and persistent results."""
    config = load_config()
    render_page_header(
        "Analyze Document",
        "Upload an invoice, receipt, academic slip, or ID to extract structured JSON fields.",
    )

    missing_vars = []
    if not config["project_id"]:
        missing_vars.append("PROJECT_ID")
    if not config["bucket_name"]:
        missing_vars.append("BUCKET_NAME")

    if missing_vars:
        render_alert(
            f"Missing {', '.join(missing_vars)}. Set these environment variables (or add them to .env) before analyzing documents.",
            level="warning",
            title="Cloud configuration incomplete",
        )

    latest = st.session_state.get("latest_result")

    # Show the saved result across reruns until the user clicks "Analyze another document".
    if latest is not None:
        render_alert(
            f"Stored safely in Cloud Storage and Firestore (analyses/{latest['id']}).",
            level="success",
            title="Analysis complete",
        )
        render_full_result_layout(latest, show_preview=True, key_prefix="analyze")

        if st.button("Analyze another document", type="secondary", key="reset_analyze_btn"):
            st.session_state.pop("latest_result", None)
            st.session_state["uploader_key"] = st.session_state.get("uploader_key", 0) + 1
            st.rerun()
        return

    render_html(
        """
        <div class="upload-header-card">
            <p class="upload-title">Upload Document</p>
            <p class="upload-hint">PNG, JPG, PDF · max 10 MB · Stored securely in Google Cloud Storage</p>
        </div>
        """
    )

    uploader_idx = st.session_state.get("uploader_key", 0)
    uploaded_file = st.file_uploader(
        "PNG, JPG, PDF, max 10 MB",
        type=["png", "jpg", "jpeg", "pdf"],
        key=f"doc_uploader_{uploader_idx}",
        label_visibility="collapsed",
    )

    if uploaded_file is None:
        return

    file_bytes = uploaded_file.getvalue()
    if len(file_bytes) > MAX_UPLOAD_BYTES:
        render_alert(
            f"This file is {format_file_size(len(file_bytes))}, which exceeds the {MAX_UPLOAD_MB} MB limit. Please upload a smaller file.",
            level="error",
            title="File too large",
        )
        return

    if len(file_bytes) == 0:
        render_alert(
            "The selected file is empty (0 bytes). Please choose a valid document.",
            level="error",
            title="Empty file",
        )
        return

    content_type = detect_content_type(uploaded_file.name, uploaded_file.type)
    if content_type is None:
        render_alert(
            "Unsupported file format. Please upload a PNG, JPG/JPEG, or PDF file.",
            level="error",
            title="Unsupported file type",
        )
        return

    # Pre-render PDF pages once so both the preview card and Cloud Vision OCR reuse them.
    pdf_pages: list[bytes] | None = None
    if content_type == "application/pdf":
        try:
            pdf_pages = render_pdf_to_images(file_bytes)
        except VisionServiceError as exc:
            render_alert(str(exc), level="error", title="Could not read PDF")
            return

    render_html(
        f"""
        <div class="saas-card">
            <div class="saas-card-title">Ready to Analyze</div>
            <div class="file-meta-bar">
                <span class="file-name-text">{escape(uploaded_file.name)}</span>
                <span class="file-size-pill">{escape(format_file_size(len(file_bytes)))}</span>
            </div>
        </div>
        """
    )
    preview_col, _ = st.columns([1, 1])
    with preview_col:
        render_document_preview(file_bytes, content_type, pdf_pages=pdf_pages)

    st.write("")
    analyze_clicked = st.button(
        "Analyze Document",
        type="primary",
        use_container_width=True,
        disabled=bool(missing_vars),
        key="analyze_submit_btn",
    )

    if not analyze_clicked:
        return

    tracker_slot = st.empty()
    step_states = {
        "upload": "running",
        "ocr": "pending",
        "ai": "pending",
        "save": "pending",
    }
    current_step = "upload"

    try:
        with tracker_slot.container():
            render_step_tracker(step_states)

        gcs_path = upload_file_to_gcs(
            file_bytes=file_bytes,
            filename=uploaded_file.name,
            content_type=content_type,
            bucket_name=config["bucket_name"],
            project_id=config["project_id"],
        )

        step_states["upload"] = "done"
        step_states["ocr"] = "running"
        current_step = "ocr"
        with tracker_slot.container():
            render_step_tracker(step_states)

        raw_text = extract_text_from_document(
            file_bytes=file_bytes,
            content_type=content_type,
            page_images=pdf_pages,
        )

        step_states["ocr"] = "done"
        step_states["ai"] = "running"
        current_step = "ai"
        with tracker_slot.container():
            render_step_tracker(step_states)

        extracted_fields = extract_structured_fields(
            extracted_text=raw_text,
            project_id=config["project_id"],
            region=config["region"],
            model_name=config["gemini_model"],
        )

        step_states["ai"] = "done"
        step_states["save"] = "running"
        current_step = "save"
        with tracker_slot.container():
            render_step_tracker(step_states)

        doc_id = save_analysis(
            file_name=uploaded_file.name,
            gcs_path=gcs_path,
            extracted_fields=extracted_fields,
            raw_text=raw_text,
            content_type=content_type,
            project_id=config["project_id"],
            database=config["firestore_database"],
        )

        step_states["save"] = "done"
        with tracker_slot.container():
            render_step_tracker(step_states)

        st.session_state["latest_result"] = {
            "id": doc_id,
            "file_name": uploaded_file.name,
            "gcs_path": gcs_path,
            "content_type": content_type,
            "file_bytes": file_bytes,
            "pdf_pages": pdf_pages,
            "raw_text": raw_text,
            "extracted_fields": extracted_fields,
        }
        st.rerun()

    except (
        StorageServiceError,
        VisionServiceError,
        GeminiServiceError,
        FirestoreServiceError,
    ) as exc:
        step_states[current_step] = "error"
        with tracker_slot.container():
            render_step_tracker(step_states)
        render_alert(str(exc), level="error", title="Processing failed")
    except Exception:
        step_states[current_step] = "error"
        with tracker_slot.container():
            render_step_tracker(step_states)
        render_alert(
            "An unexpected error occurred while processing this document. Please try again.",
            level="error",
            title="Unexpected error",
        )


render_analyze_page()
