"""Home page: hero banner, feature cards, workflow steps, and live Firestore metrics."""

from collections import Counter
from html import escape

from services.firestore_service import FirestoreServiceError, list_analyses
from ui.components import (
    format_timestamp,
    load_config,
    render_hero,
    render_html,
)


def _fetch_home_stats(config: dict[str, str]) -> tuple[int, str, str]:
    """Read recent analyses from Firestore and summarize totals cleanly.

    If Firestore is empty or not configured yet, return safe zero/N/A defaults
    instead of showing an error on the Home dashboard.
    """
    if not config["project_id"]:
        return 0, "N/A", "N/A"

    try:
        records = list_analyses(
            limit=200,
            project_id=config["project_id"],
            database=config["firestore_database"],
        )
    except FirestoreServiceError:
        return 0, "N/A", "N/A"

    if not records:
        return 0, "N/A", "N/A"

    total_docs = len(records)
    doc_types = [
        str((r.get("extracted_fields") or {}).get("document_type", "Unknown")).strip()
        or "Unknown"
        for r in records
    ]
    most_common_type = Counter(doc_types).most_common(1)[0][0]
    last_analyzed = format_timestamp(records[0].get("timestamp"))
    return total_docs, most_common_type, last_analyzed


def render_home_page() -> None:
    """Render the Home dashboard with hero, features, how-it-works, and live stats."""
    config = load_config()
    render_hero()

    # 3 Feature Cards: OCR, AI extraction, History
    render_html(
        """
        <div class="feature-grid">
            <div class="feature-card">
                <div class="feature-icon">🔍</div>
                <div class="feature-title">Cloud Vision OCR</div>
                <div class="feature-desc">Reads dense text from PNG, JPG, and multi-page PDF documents accurately using Google Cloud Vision.</div>
            </div>
            <div class="feature-card">
                <div class="feature-icon">✨</div>
                <div class="feature-title">Gemini AI Extraction</div>
                <div class="feature-desc">Extracts document type, name, date, ID number, total amount, currency, and a 2-line summary in strict JSON.</div>
            </div>
            <div class="feature-card">
                <div class="feature-icon">🗂️</div>
                <div class="feature-title">Firestore History</div>
                <div class="feature-desc">Saves every result in Cloud Firestore so you can search, filter, inspect, or delete past analyses anytime.</div>
            </div>
        </div>
        """
    )

    # "How it works" 4-step row
    render_html(
        """
        <div class="saas-card">
            <div class="saas-card-title">How it works</div>
            <div class="how-grid">
                <div class="how-step">
                    <span class="how-num">Step 1</span>
                    <div class="how-title">Upload Document</div>
                    <div class="how-desc">Drop any PNG, JPG, or PDF (up to 10 MB) and archive it in Cloud Storage.</div>
                </div>
                <div class="how-step">
                    <span class="how-num">Step 2</span>
                    <div class="how-title">Extract Text</div>
                    <div class="how-desc">Cloud Vision scans images or rendered PDF pages for all readable text.</div>
                </div>
                <div class="how-step">
                    <span class="how-num">Step 3</span>
                    <div class="how-title">Structure with AI</div>
                    <div class="how-desc">Gemini on Vertex AI converts raw text into clean, schema-validated fields.</div>
                </div>
                <div class="how-step">
                    <span class="how-num">Step 4</span>
                    <div class="how-title">Save &amp; Review</div>
                    <div class="how-desc">Results are persisted in Firestore and available instantly in History.</div>
                </div>
            </div>
        </div>
        """
    )

    # Live Firestore Metric Cards
    total_docs, top_type, last_date = _fetch_home_stats(config)
    top_type_html = (
        '<span class="muted-na">N/A</span>'
        if top_type == "N/A"
        else escape(top_type)
    )
    last_date_html = (
        '<span class="muted-na">N/A</span>'
        if last_date == "N/A"
        else escape(last_date)
    )

    render_html(
        f"""
        <div class="metric-grid-3">
            <div class="metric-card">
                <div class="metric-label">Total Documents Analyzed</div>
                <div class="metric-value">{total_docs}</div>
            </div>
            <div class="metric-card">
                <div class="metric-label">Most Common Document Type</div>
                <div class="metric-value">{top_type_html}</div>
            </div>
            <div class="metric-card">
                <div class="metric-label">Last Analyzed Date</div>
                <div class="metric-value">{last_date_html}</div>
            </div>
        </div>
        """
    )


render_home_page()
