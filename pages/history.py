"""History page: search, filter, view details, and delete saved Firestore records."""

from html import escape
from typing import Any

import streamlit as st

from services.firestore_service import (
    FirestoreServiceError,
    delete_analysis,
    list_analyses,
)
from ui.components import (
    load_config,
    render_alert,
    render_empty_history,
    render_full_result_layout,
    render_html,
    render_page_header,
)


def _delete_record_and_refresh(doc_id: str, config: dict[str, str]) -> None:
    """Delete a Firestore record cleanly and return to the History card grid."""
    try:
        delete_analysis(
            doc_id=doc_id,
            project_id=config["project_id"],
            database=config["firestore_database"],
        )
        if st.session_state.get("selected_history_id") == doc_id:
            st.session_state.pop("selected_history_id", None)
        st.session_state["history_notice"] = f"Deleted analysis `{doc_id}` from Firestore."
        st.rerun()
    except FirestoreServiceError as exc:
        render_alert(str(exc), level="error", title="Could not delete record")


def render_history_page() -> None:
    """Render the History page with search, type filter, card grid, View, and Delete."""
    config = load_config()
    render_page_header(
        "Analysis History",
        "Browse, search, inspect, or delete past document analyses saved in Cloud Firestore.",
    )

    if not config["project_id"]:
        render_alert(
            "Missing PROJECT_ID. Set PROJECT_ID in your environment or .env file to load saved analyses from Firestore.",
            level="warning",
            title="Cloud configuration incomplete",
        )
        return

    notice = st.session_state.pop("history_notice", None)
    if notice:
        render_alert(notice, level="success", title="Updated history")

    try:
        records = list_analyses(
            limit=50,
            project_id=config["project_id"],
            database=config["firestore_database"],
        )
    except FirestoreServiceError as exc:
        render_alert(str(exc), level="error", title="Could not load history")
        return

    if not records:
        render_empty_history()
        return

    # Full detail view when the user clicks "View" on a card.
    selected_id = st.session_state.get("selected_history_id")
    if selected_id:
        selected_record = next((r for r in records if r["id"] == selected_id), None)
        if selected_record is not None:
            btn_back, btn_del, _ = st.columns([1.2, 1.0, 3.0], gap="small")
            with btn_back:
                if st.button("← Back to History", key="back_to_history_btn", use_container_width=True):
                    st.session_state.pop("selected_history_id", None)
                    st.rerun()
            with btn_del:
                if st.button("Delete Record", key=f"detail_del_{selected_id}", use_container_width=True):
                    _delete_record_and_refresh(selected_id, config)

            render_full_result_layout(
                selected_record,
                show_preview=False,
                key_prefix="history",
            )
            return
        st.session_state.pop("selected_history_id", None)

    # Search input, document-type filter, and Refresh button.
    doc_types = sorted(
        {
            str((r.get("extracted_fields") or {}).get("document_type", "Unknown")).strip()
            or "Unknown"
            for r in records
        }
    )
    search_col, filter_col, refresh_col = st.columns([2.2, 1.3, 0.7], gap="small")
    with search_col:
        search_query = st.text_input(
            "Search analyses",
            placeholder="Search by file name, vendor, or ID...",
            label_visibility="collapsed",
            key="history_search",
        ).strip().lower()
    with filter_col:
        selected_type = st.selectbox(
            "Document type",
            options=["All types"] + doc_types,
            label_visibility="collapsed",
            key="history_type_filter",
        )
    with refresh_col:
        if st.button("Refresh", use_container_width=True, key="history_refresh_btn"):
            st.rerun()

    filtered: list[dict[str, Any]] = []
    for record in records:
        fields = record.get("extracted_fields") or {}
        doc_type = str(fields.get("document_type", "Unknown")).strip() or "Unknown"
        if selected_type != "All types" and doc_type != selected_type:
            continue

        if search_query:
            haystack = " ".join(
                [
                    str(record.get("file_name", "")),
                    str(fields.get("name", "")),
                    str(fields.get("invoice_or_id_number", "")),
                    doc_type,
                ]
            ).lower()
            if search_query not in haystack:
                continue

        filtered.append(record)

    if not filtered:
        render_empty_history(
            title="No matching documents",
            subtitle="Try clearing your search text or choosing 'All types' in the filter.",
        )
        return

    # Responsive 3-column card grid with View and Delete buttons per record.
    cols_per_row = 3
    for start in range(0, len(filtered), cols_per_row):
        row_records = filtered[start : start + cols_per_row]
        cols = st.columns(cols_per_row, gap="medium")
        for col, record in zip(cols, row_records):
            fields = record.get("extracted_fields") or {}
            file_name = str(record.get("file_name", "Unnamed"))
            doc_type = str(fields.get("document_type", "Unknown")).strip() or "Unknown"
            doc_date = str(fields.get("date", "N/A")).strip() or "N/A"
            amount = str(fields.get("total_amount", "N/A")).strip() or "N/A"
            currency = str(fields.get("currency", "N/A")).strip() or "N/A"
            amount_display = (
                f"{currency} {amount}"
                if amount.upper() != "N/A" and currency.upper() != "N/A"
                else amount
            )

            date_html = (
                '<span class="muted-na">N/A</span>'
                if doc_date.upper() == "N/A"
                else escape(doc_date)
            )
            amount_html = (
                '<span class="muted-na">N/A</span>'
                if amount_display.upper() == "N/A"
                else escape(amount_display)
            )

            with col:
                render_html(
                    f"""
                    <div class="history-card">
                        <div>
                            <div class="history-file">{escape(file_name)}</div>
                            <span class="doc-badge">{escape(doc_type)}</span>
                        </div>
                        <div class="history-meta">
                            <div><strong>Date:</strong> {date_html}</div>
                            <div><strong>Total:</strong> {amount_html}</div>
                        </div>
                    </div>
                    """
                )
                act_view, act_del = st.columns([1.4, 1.0], gap="small")
                with act_view:
                    if st.button("View", key=f"view_{record['id']}", use_container_width=True):
                        st.session_state["selected_history_id"] = record["id"]
                        st.rerun()
                with act_del:
                    if st.button("Delete", key=f"del_{record['id']}", use_container_width=True):
                        _delete_record_and_refresh(record["id"], config)


render_history_page()
