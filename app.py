"""Smart Document Analyzer — Multipage Streamlit router."""

from dotenv import load_dotenv
import streamlit as st

from ui.components import (
    load_config,
    render_sidebar_brand,
    render_sidebar_cloud_status,
)
from ui.styles import inject_styles

# Load .env variables locally (existing Cloud Run environment variables stay untouched).
load_dotenv()


def main() -> None:
    """Configure page settings, inject SaaS CSS, build the sidebar, and run the active page."""
    st.set_page_config(
        page_title="Smart Document Analyzer",
        page_icon="⚡",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    inject_styles()
    config = load_config()

    # Define the four application pages with explicit URL paths for direct links & refreshes.
    home_page = st.Page("pages/home.py", title="Home", icon="🏠", default=True)
    analyze_page = st.Page("pages/analyze.py", title="Analyze", icon="📄", url_path="analyze")
    history_page = st.Page("pages/history.py", title="History", icon="🗂️", url_path="history")
    arch_page = st.Page(
        "pages/architecture.py", title="Architecture", icon="☁️", url_path="architecture"
    )

    # Hide Streamlit's default nav list so we can place a brand header above and Cloud status below.
    pg = st.navigation(
        [home_page, analyze_page, history_page, arch_page],
        position="hidden",
    )

    with st.sidebar:
        render_sidebar_brand()
        st.page_link(home_page, label="Home", icon="🏠", use_container_width=True)
        st.page_link(analyze_page, label="Analyze", icon="📄", use_container_width=True)
        st.page_link(history_page, label="History", icon="🗂️", use_container_width=True)
        st.page_link(arch_page, label="Architecture", icon="☁️", use_container_width=True)
        render_sidebar_cloud_status(config)

    pg.run()


if __name__ == "__main__":
    main()
