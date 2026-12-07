"""Architecture page: Cloud flow diagram, Service/Purpose/Why table, and Cloud config card."""

from html import escape

from ui.components import (
    load_config,
    render_architecture_flow,
    render_cloud_config_card,
    render_html,
    render_page_header,
)


def render_architecture_page() -> None:
    """Render the Architecture page with flow diagram, service mapping table, and config."""
    config = load_config()
    render_page_header(
        "System Architecture",
        "End-to-end Google Cloud pipeline powering Smart Document Analyzer.",
    )

    render_architecture_flow()

    services_rows = [
        (
            "Cloud Run",
            "Serverless container hosting for Streamlit",
            "Runs the web app from a slim Docker container and scales to zero when idle.",
        ),
        (
            "Cloud Storage",
            "Object storage for uploaded files",
            "Archives original PNG, JPG, and PDF documents under unique gs:// paths.",
        ),
        (
            "Cloud Vision API",
            "Optical Character Recognition (OCR)",
            "Extracts dense printed text from images and rendered PDF pages reliably.",
        ),
        (
            "Gemini (Vertex AI)",
            "Structured JSON extraction",
            "Turns unstructured OCR text into schema-validated fields and a 2-line summary.",
        ),
        (
            "Cloud Firestore",
            "NoSQL document database",
            "Stores extracted records in the 'analyses' collection for fast History lookup.",
        ),
    ]

    rows_html = []
    for service, purpose, why in services_rows:
        rows_html.append(
            f"""
            <tr>
                <td><strong>{escape(service)}</strong></td>
                <td>{escape(purpose)}</td>
                <td>{escape(why)}</td>
            </tr>
            """
        )

    render_html(
        f"""
        <div class="saas-card">
            <div class="saas-card-title">Google Cloud Services</div>
            <table class="service-table">
                <thead>
                    <tr>
                        <th>Service</th>
                        <th>Purpose</th>
                        <th>Why used</th>
                    </tr>
                </thead>
                <tbody>
                    {"".join(rows_html)}
                </tbody>
            </table>
        </div>
        """
    )

    render_cloud_config_card(config)


render_architecture_page()
