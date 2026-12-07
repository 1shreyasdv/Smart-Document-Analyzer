"""Reusable HTML and Streamlit UI components for Smart Document Analyzer."""

from datetime import datetime
from html import escape
import json
import os
from typing import Any

import streamlit as st

from services.vision_service import MAX_PDF_PAGES, render_pdf_to_images


def render_html(html: str) -> None:
    """Strip leading indentation and blank lines so Markdown never treats HTML as code."""
    cleaned_lines = [line.lstrip() for line in html.splitlines() if line.strip()]
    cleaned_html = "\n".join(cleaned_lines)
    st.markdown(cleaned_html, unsafe_allow_html=True)


def load_config() -> dict[str, str]:
    """Read Google Cloud settings from environment variables with safe defaults."""
    return {
        "project_id": os.getenv("PROJECT_ID", "").strip(),
        "bucket_name": os.getenv("BUCKET_NAME", "").strip(),
        "region": os.getenv("REGION", "asia-south1").strip() or "asia-south1",
        "gemini_model": (
            os.getenv("GEMINI_MODEL", "gemini-3.5-flash").strip() or "gemini-3.5-flash"
        ),
        "firestore_database": (
            os.getenv("FIRESTORE_DATABASE", "(default)").strip() or "(default)"
        ),
    }


def format_file_size(num_bytes: int) -> str:
    """Turn a byte count into a human-readable KB or MB label."""
    if num_bytes < 1024 * 1024:
        return f"{num_bytes / 1024:.1f} KB"
    return f"{num_bytes / (1024 * 1024):.2f} MB"


def format_timestamp(value: Any) -> str:
    """Format a Firestore timestamp or datetime object into a clean UTC string."""
    if value is None:
        return "Unknown time"
    if isinstance(value, datetime):
        return value.strftime("%Y-%m-%d %H:%M:%S UTC")
    return str(value)


def _format_value_html(value: Any) -> str:
    """Escape a field value for safe HTML and style 'N/A' in muted gray."""
    text = str(value).strip() if value is not None else "N/A"
    if not text or text.upper() == "N/A":
        return '<span class="muted-na">N/A</span>'
    return escape(text)


def _format_total_amount(fields: dict[str, Any]) -> str:
    """Combine currency and total_amount cleanly, or return 'N/A'."""
    amount = str(fields.get("total_amount", "N/A")).strip()
    currency = str(fields.get("currency", "N/A")).strip()
    if not amount or amount.upper() == "N/A":
        return "N/A"
    if currency and currency.upper() != "N/A":
        return f"{currency} {amount}"
    return amount


def render_page_header(title: str, subtitle: str) -> None:
    """Render a consistent top title and subtitle for subpages."""
    render_html(
        f"""
        <div class="page-header">
            <h1 class="page-title">{escape(title)}</h1>
            <p class="page-subtitle">{escape(subtitle)}</p>
        </div>
        """
    )


def render_sidebar_brand() -> None:
    """Render the custom logo and product title at the top of the sidebar."""
    render_html(
        """
        <div class="sidebar-brand">
            <div class="sidebar-brand-row">
                <div class="sidebar-logo">⚡</div>
                <div>
                    <div class="sidebar-title">Smart Document Analyzer</div>
                    <div class="sidebar-subtitle">Cloud AI Document Suite</div>
                </div>
            </div>
        </div>
        <div class="sidebar-section-label">Workspace</div>
        """
    )


def render_sidebar_cloud_status(config: dict[str, str]) -> None:
    """Render a compact Cloud status box at the bottom of the sidebar."""
    project_id = config.get("project_id") or "Not set"
    region = config.get("region") or "asia-south1"
    model = config.get("gemini_model") or "gemini-3.5-flash"
    render_html(
        f"""
        <div class="cloud-status-box">
            <div class="cloud-status-header">
                <span>Cloud status</span>
                <span class="status-dot"></span>
            </div>
            <div class="cloud-status-row">
                <span class="cloud-status-key">Project</span>
                <span class="cloud-status-val">{escape(project_id)}</span>
            </div>
            <div class="cloud-status-row">
                <span class="cloud-status-key">Region</span>
                <span class="cloud-status-val">{escape(region)}</span>
            </div>
            <div class="cloud-status-row">
                <span class="cloud-status-key">Model</span>
                <span class="cloud-status-val">{escape(model)}</span>
            </div>
        </div>
        """
    )


def render_hero() -> None:
    """Display the top SaaS hero banner with product name, tagline, and tech badges."""
    render_html(
        """
        <div class="hero-card">
            <div class="hero-eyebrow">⚡ Google Cloud AI Document Pipeline</div>
            <h1 class="hero-title">Smart Document Analyzer</h1>
            <p class="hero-tagline">Upload any document. Get structured data in seconds.</p>
            <div class="tech-badges">
                <span class="tech-badge">Cloud Vision</span>
                <span class="tech-badge">Gemini</span>
                <span class="tech-badge">Cloud Storage</span>
                <span class="tech-badge">Firestore</span>
            </div>
        </div>
        """
    )


def render_alert(message: str, level: str = "error", title: str | None = None) -> None:
    """Show a friendly, styled alert card instead of raw technical tracebacks."""
    icons = {
        "error": "⛔",
        "warning": "⚠️",
        "info": "ℹ️",
        "success": "✅",
    }
    default_titles = {
        "error": "Something went wrong",
        "warning": "Configuration needed",
        "info": "Heads up",
        "success": "Success",
    }
    chosen_level = level if level in icons else "info"
    card_title = escape(title or default_titles[chosen_level])
    card_msg = escape(message)

    render_html(
        f"""
        <div class="alert-card alert-{chosen_level}">
            <div class="alert-icon">{icons[chosen_level]}</div>
            <div>
                <div class="alert-title">{card_title}</div>
                <div class="alert-body">{card_msg}</div>
            </div>
        </div>
        """
    )


def render_step_tracker(step_states: dict[str, str]) -> None:
    """Render the 4-step progress tracker (Upload, OCR, AI extraction, Save)."""
    steps = [
        ("upload", "Upload"),
        ("ocr", "OCR"),
        ("ai", "AI extraction"),
        ("save", "Save"),
    ]
    status_meta = {
        "pending": ("⏳", "Pending"),
        "running": ("🔄", "Running..."),
        "done": ("✅", "Done"),
        "error": ("❌", "Failed"),
    }

    cards_html = []
    for key, label in steps:
        state = step_states.get(key, "pending")
        icon, status_text = status_meta.get(state, status_meta["pending"])
        cards_html.append(
            f"""
            <div class="step-card {escape(state)}">
                <div class="step-icon">{icon}</div>
                <div>
                    <div class="step-label">{escape(label)}</div>
                    <div class="step-status">{escape(status_text)}</div>
                </div>
            </div>
            """
        )

    render_html(f'<div class="progress-tracker">{"".join(cards_html)}</div>')


def render_metric_cards(fields: dict[str, Any]) -> None:
    """Render the 4 top KPI cards: Document Type, Total Amount, Date, and ID Number."""
    metrics = [
        ("Document Type", fields.get("document_type", "N/A")),
        ("Total Amount", _format_total_amount(fields)),
        ("Date", fields.get("date", "N/A")),
        ("ID Number", fields.get("invoice_or_id_number", "N/A")),
    ]

    cards_html = []
    for label, val in metrics:
        cards_html.append(
            f"""
            <div class="metric-card">
                <div class="metric-label">{escape(label)}</div>
                <div class="metric-value">{_format_value_html(val)}</div>
            </div>
            """
        )

    render_html(f'<div class="metric-grid">{"".join(cards_html)}</div>')


def render_details_card(
    fields: dict[str, Any],
    metadata_rows: list[tuple[str, Any]] | None = None,
) -> None:
    """Render the 'Details' card displaying extracted fields as a key-value list."""
    rows: list[tuple[str, Any]] = [
        ("Document Type", fields.get("document_type", "N/A")),
        ("Name / Vendor", fields.get("name", "N/A")),
        ("Date", fields.get("date", "N/A")),
        ("Invoice / ID Number", fields.get("invoice_or_id_number", "N/A")),
        ("Total Amount", fields.get("total_amount", "N/A")),
        ("Currency", fields.get("currency", "N/A")),
    ]
    if metadata_rows:
        rows.extend(metadata_rows)

    rows_html = []
    for key, val in rows:
        rows_html.append(
            f"""
            <div class="kv-row">
                <div class="kv-key">{escape(key)}</div>
                <div class="kv-val">{_format_value_html(val)}</div>
            </div>
            """
        )

    render_html(
        f"""
        <div class="saas-card">
            <div class="saas-card-title">Details</div>
            <div class="kv-list">{"".join(rows_html)}</div>
        </div>
        """
    )


def render_summary_card(summary: Any) -> None:
    """Render the 'Summary' card containing Gemini's 2-line summary."""
    render_html(
        f"""
        <div class="saas-card">
            <div class="saas-card-title">Summary</div>
            <p class="summary-text">{_format_value_html(summary)}</p>
        </div>
        """
    )


def render_document_preview(
    file_bytes: bytes,
    content_type: str,
    pdf_pages: list[bytes] | None = None,
) -> None:
    """Show an uploaded PNG/JPG thumbnail or rendered PDF pages."""
    if content_type in ("image/png", "image/jpeg"):
        st.image(file_bytes, use_container_width=True)
    elif content_type == "application/pdf":
        pages = pdf_pages if pdf_pages is not None else render_pdf_to_images(file_bytes)
        total = len(pages)
        for index, page_png in enumerate(pages, start=1):
            caption = f"Page {index} of {total}" if total > 1 else "PDF Preview"
            st.image(page_png, caption=caption, use_container_width=True)
        if total == MAX_PDF_PAGES:
            st.caption(f"Showing and scanning up to the first {MAX_PDF_PAGES} pages.")


def build_download_payload(record: dict[str, Any]) -> str:
    """Serialize one analysis record into formatted JSON for downloading."""
    payload = {
        "id": record.get("id", ""),
        "file_name": record.get("file_name", ""),
        "gcs_path": record.get("gcs_path", ""),
        "timestamp": format_timestamp(record.get("timestamp"))
        if record.get("timestamp")
        else "",
        "extracted_fields": record.get("extracted_fields") or {},
        "raw_text": record.get("raw_text", ""),
    }
    return json.dumps(payload, indent=2, ensure_ascii=False)


def render_full_result_layout(
    record: dict[str, Any],
    show_preview: bool = False,
    key_prefix: str = "result",
) -> None:
    """Render the shared full result view (metrics, details, summary, raw OCR, download)."""
    fields = record.get("extracted_fields") or {}
    raw_text = record.get("raw_text", "")
    file_name = record.get("file_name", "document")

    render_metric_cards(fields)

    metadata_rows: list[tuple[str, Any]] = [
        ("File Name", file_name),
        ("GCS Path", record.get("gcs_path", "N/A")),
    ]
    if record.get("timestamp"):
        metadata_rows.append(("Saved At", format_timestamp(record.get("timestamp"))))
    if record.get("id"):
        metadata_rows.append(("Firestore ID", record.get("id")))

    if show_preview and record.get("file_bytes"):
        left_col, right_col = st.columns([0.95, 1.25], gap="large")
        with left_col:
            render_html(
                f"""
                <div class="saas-card">
                    <div class="saas-card-title">Document Preview</div>
                    <div class="file-meta-bar">
                        <span class="file-name-text">{escape(file_name)}</span>
                        <span class="file-size-pill">{escape(format_file_size(len(record['file_bytes'])))}</span>
                    </div>
                </div>
                """
            )
            render_document_preview(
                file_bytes=record["file_bytes"],
                content_type=record["content_type"],
                pdf_pages=record.get("pdf_pages"),
            )
        with right_col:
            render_details_card(fields, metadata_rows=metadata_rows)
            render_summary_card(fields.get("summary", "N/A"))
    else:
        col_details, col_summary = st.columns([1.2, 1.0], gap="large")
        with col_details:
            render_details_card(fields, metadata_rows=metadata_rows)
        with col_summary:
            render_summary_card(fields.get("summary", "N/A"))

    with st.expander("Raw OCR text", expanded=False):
        if raw_text:
            st.code(raw_text, language=None)
        else:
            st.caption("No raw OCR text was saved for this record.")

    json_str = build_download_payload(record)
    base_name = file_name.rsplit(".", 1)[0] if "." in file_name else file_name
    st.download_button(
        label="Download JSON",
        data=json_str,
        file_name=f"{base_name}_analysis.json",
        mime="application/json",
        key=f"{key_prefix}_download_{record.get('id', 'latest')}",
    )


def render_empty_history(
    title: str = "No analyses yet",
    subtitle: str = "Upload an invoice, receipt, or ID on the Analyze page to see your saved documents here.",
) -> None:
    """Display a friendly empty state card when there are no matching history records."""
    render_html(
        f"""
        <div class="empty-state">
            <div class="empty-icon">🗂️</div>
            <div class="empty-title">{escape(title)}</div>
            <div class="empty-sub">{escape(subtitle)}</div>
        </div>
        """
    )


def render_architecture_flow() -> None:
    """Render the visual Cloud architecture flow using styled HTML boxes and arrows."""
    nodes = [
        ("User", "Browser Upload"),
        ("Cloud Run", "Streamlit UI"),
        ("Cloud Storage", "Raw File Archive"),
        ("Vision API", "Document OCR"),
        ("Gemini", "Vertex AI JSON"),
        ("Firestore", "History DB"),
    ]
    items = []
    for idx, (title, sub) in enumerate(nodes):
        items.append(
            f"""
            <div class="arch-node">
                <div class="arch-node-title">{escape(title)}</div>
                <div class="arch-node-sub">{escape(sub)}</div>
            </div>
            """
        )
        if idx < len(nodes) - 1:
            items.append('<div class="arch-arrow">→</div>')

    render_html(
        f"""
        <div class="saas-card">
            <div class="saas-card-title">Architecture Flow</div>
            <div class="arch-flow">{"".join(items)}</div>
        </div>
        """
    )


def render_cloud_config_card(config: dict[str, str]) -> None:
    """Render the 'Cloud configuration' card including the Firestore database name."""
    rows = [
        ("Project ID", config.get("project_id") or "Not set"),
        ("Storage Bucket", config.get("bucket_name") or "Not set"),
        ("Region", config.get("region") or "asia-south1"),
        ("Gemini Model", config.get("gemini_model") or "gemini-3.5-flash"),
        ("Firestore Database", config.get("firestore_database") or "(default)"),
    ]
    rows_html = []
    for key, val in rows:
        rows_html.append(
            f"""
            <div class="kv-row">
                <div class="kv-key">{escape(key)}</div>
                <div class="kv-val">{escape(val)}</div>
            </div>
            """
        )

    render_html(
        f"""
        <div class="saas-card">
            <div class="saas-card-title">Cloud configuration</div>
            <div class="kv-list">{"".join(rows_html)}</div>
        </div>
        """
    )
