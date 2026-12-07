"""Custom CSS styles for the Smart Document Analyzer multipage SaaS UI."""

from ui.components import render_html


CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root {
    --bg-main: #0B0F19;
    --bg-sidebar: #0F1526;
    --bg-card: #13192B;
    --bg-card-elevated: #192138;
    --border-subtle: rgba(148, 163, 184, 0.16);
    --border-accent: rgba(99, 102, 241, 0.45);
    --text-primary: #F3F4F6;
    --text-secondary: #9CA3AF;
    --text-muted: #6B7280;
    --accent-indigo: #6366F1;
    --accent-violet: #8B5CF6;
    --accent-gradient: linear-gradient(135deg, #6366F1 0%, #8B5CF6 100%);
    --shadow-card: 0 10px 30px rgba(2, 6, 23, 0.45);
}

/* Global typography and layout */
html, body, [class*="css"], .stApp {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif !important;
    background-color: var(--bg-main);
    color: var(--text-primary);
}

.block-container {
    max-width: 1120px;
    padding-top: 2.6rem !important;
    padding-bottom: 3rem !important;
}

/* Keep header visible (transparent, no border/shadow) so the sidebar expand button stays accessible */
header[data-testid="stHeader"] {
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
}

/* Hide only the Deploy button, three-dots MainMenu, and default Streamlit footer */
[data-testid="stAppDeployButton"],
[data-testid="stDeployButton"],
[data-testid="stMainMenu"],
#MainMenu,
footer {
    display: none !important;
    visibility: hidden !important;
}

/* Sidebar: fixed ~280px width when expanded, dark theme, subtle right border */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0F1526 0%, #0B0F19 100%) !important;
    border-right: 1px solid var(--border-subtle) !important;
}

section[data-testid="stSidebar"][aria-expanded="true"] {
    width: 280px !important;
    min-width: 280px !important;
    max-width: 280px !important;
}

section[data-testid="stSidebar"][aria-expanded="false"] {
    min-width: 0 !important;
}

/* Ensure main content area resizes smoothly when sidebar expands or collapses */
[data-testid="stMain"],
[data-testid="stAppViewBlockContainer"] {
    transition: margin 0.2s ease, width 0.2s ease;
}

/* Keep sidebar collapse (inside sidebar) and expand (top-left) buttons always visible and styled */
[data-testid="stSidebarCollapseButton"],
[data-testid="stExpandSidebarButton"],
[data-testid="stSidebarCollapsedControl"] {
    visibility: visible !important;
    opacity: 1 !important;
}

[data-testid="stSidebarCollapseButton"] button,
[data-testid="stExpandSidebarButton"] button,
[data-testid="stSidebarCollapsedControl"] button,
button[data-testid="stExpandSidebarButton"],
button[data-testid="stSidebarCollapseButton"] {
    background: var(--bg-card) !important;
    border: 1px solid rgba(99, 102, 241, 0.35) !important;
    border-radius: 10px !important;
    color: #A5B4FC !important;
    box-shadow: 0 4px 12px rgba(2, 6, 23, 0.35) !important;
    opacity: 1 !important;
    visibility: visible !important;
    transition: all 0.15s ease !important;
}

[data-testid="stSidebarCollapseButton"] svg,
[data-testid="stExpandSidebarButton"] svg,
[data-testid="stSidebarCollapsedControl"] svg {
    color: #A5B4FC !important;
    fill: #A5B4FC !important;
}

[data-testid="stSidebarCollapseButton"] button:hover,
[data-testid="stExpandSidebarButton"] button:hover,
[data-testid="stSidebarCollapsedControl"] button:hover,
button[data-testid="stExpandSidebarButton"]:hover,
button[data-testid="stSidebarCollapseButton"]:hover {
    border-color: #8B5CF6 !important;
    background: rgba(99, 102, 241, 0.18) !important;
    box-shadow: 0 0 16px rgba(139, 92, 246, 0.45) !important;
}

section[data-testid="stSidebar"] > div:first-child {
    padding-top: 1.25rem;
    padding-bottom: 1.25rem;
}

.sidebar-brand {
    background: rgba(99, 102, 241, 0.08);
    border: 1px solid rgba(99, 102, 241, 0.28);
    border-radius: 14px;
    padding: 0.9rem 1rem;
    margin-bottom: 1.15rem;
}

.sidebar-brand-row {
    display: flex;
    align-items: center;
    gap: 0.65rem;
}

.sidebar-logo {
    width: 34px;
    height: 34px;
    border-radius: 10px;
    background: var(--accent-gradient);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1.05rem;
    box-shadow: 0 4px 12px rgba(99, 102, 241, 0.35);
    flex-shrink: 0;
}

.sidebar-title {
    font-size: 0.96rem;
    font-weight: 700;
    color: #FFFFFF;
    line-height: 1.2;
}

.sidebar-subtitle {
    font-size: 0.74rem;
    color: #A5B4FC;
    margin-top: 0.15rem;
}

.sidebar-section-label {
    font-size: 0.7rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: var(--text-muted);
    margin: 0.4rem 0 0.45rem 0.25rem;
}

/* Sidebar Page Links */
section[data-testid="stSidebar"] a[data-testid="stPageLink-NavLink"] {
    border-radius: 10px !important;
    padding: 0.55rem 0.85rem !important;
    margin-bottom: 0.25rem !important;
    border: 1px solid transparent !important;
    color: var(--text-secondary) !important;
    font-weight: 500 !important;
    transition: all 0.15s ease;
}

section[data-testid="stSidebar"] a[data-testid="stPageLink-NavLink"]:hover {
    background: rgba(99, 102, 241, 0.12) !important;
    border-color: rgba(99, 102, 241, 0.25) !important;
    color: #FFFFFF !important;
}

section[data-testid="stSidebar"] a[data-testid="stPageLink-NavLink"][aria-current="page"] {
    background: var(--accent-gradient) !important;
    color: #FFFFFF !important;
    font-weight: 600 !important;
    box-shadow: 0 4px 14px rgba(99, 102, 241, 0.35);
}

.cloud-status-box {
    background: var(--bg-card);
    border: 1px solid var(--border-subtle);
    border-radius: 12px;
    padding: 0.85rem 0.95rem;
    margin-top: 1.25rem;
}

.cloud-status-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: #A5B4FC;
    margin-bottom: 0.6rem;
}

.status-dot {
    display: inline-block;
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: #10B981;
    box-shadow: 0 0 8px rgba(16, 185, 129, 0.7);
}

.cloud-status-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 0.5rem;
    padding: 0.28rem 0;
    font-size: 0.78rem;
}

.cloud-status-key {
    color: var(--text-muted);
}

.cloud-status-val {
    color: #E5E7EB;
    font-weight: 600;
    text-align: right;
    max-width: 145px;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
}

/* Hero Banner */
.hero-card {
    background: radial-gradient(circle at top right, rgba(139, 92, 246, 0.16), transparent 45%),
                linear-gradient(180deg, #13192B 0%, #0F1526 100%);
    border: 1px solid var(--border-subtle);
    border-radius: 18px;
    padding: 2rem 2.25rem;
    margin-bottom: 1.4rem;
    box-shadow: var(--shadow-card);
}

.hero-eyebrow {
    display: inline-flex;
    align-items: center;
    gap: 0.4rem;
    font-size: 0.75rem;
    font-weight: 600;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #A5B4FC;
    background: rgba(99, 102, 241, 0.14);
    border: 1px solid rgba(99, 102, 241, 0.3);
    padding: 0.3rem 0.75rem;
    border-radius: 999px;
    margin-bottom: 0.85rem;
}

.hero-title {
    font-size: 2.1rem;
    font-weight: 800;
    letter-spacing: -0.03em;
    margin: 0 0 0.45rem 0;
    background: linear-gradient(135deg, #FFFFFF 0%, #C7D2FE 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.hero-tagline {
    font-size: 1.02rem;
    color: var(--text-secondary);
    margin: 0 0 1.2rem 0;
    line-height: 1.5;
}

.tech-badges {
    display: flex;
    flex-wrap: wrap;
    gap: 0.55rem;
}

.tech-badge {
    font-size: 0.78rem;
    font-weight: 500;
    color: #E5E7EB;
    background: rgba(255, 255, 255, 0.04);
    border: 1px solid var(--border-subtle);
    padding: 0.35rem 0.8rem;
    border-radius: 999px;
}

/* Home Feature Cards & How It Works */
.feature-grid {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 1rem;
    margin-bottom: 1.25rem;
}

@media (max-width: 900px) {
    .feature-grid {
        grid-template-columns: 1fr;
    }
}

.feature-card {
    background: var(--bg-card);
    border: 1px solid var(--border-subtle);
    border-radius: 14px;
    padding: 1.25rem 1.3rem;
    box-shadow: var(--shadow-card);
}

.feature-icon {
    width: 38px;
    height: 38px;
    border-radius: 10px;
    background: rgba(99, 102, 241, 0.16);
    border: 1px solid rgba(99, 102, 241, 0.32);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1.15rem;
    margin-bottom: 0.75rem;
}

.feature-title {
    font-size: 1rem;
    font-weight: 700;
    color: var(--text-primary);
    margin-bottom: 0.35rem;
}

.feature-desc {
    font-size: 0.86rem;
    color: var(--text-secondary);
    line-height: 1.5;
}

.how-grid {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 0.8rem;
}

@media (max-width: 900px) {
    .how-grid {
        grid-template-columns: repeat(2, minmax(0, 1fr));
    }
}

.how-step {
    background: var(--bg-card-elevated);
    border: 1px solid var(--border-subtle);
    border-radius: 12px;
    padding: 0.95rem 1rem;
}

.how-num {
    display: inline-block;
    font-size: 0.72rem;
    font-weight: 700;
    color: #C7D2FE;
    background: rgba(99, 102, 241, 0.2);
    padding: 0.18rem 0.55rem;
    border-radius: 999px;
    margin-bottom: 0.45rem;
}

.how-title {
    font-size: 0.9rem;
    font-weight: 700;
    color: var(--text-primary);
    margin-bottom: 0.2rem;
}

.how-desc {
    font-size: 0.8rem;
    color: var(--text-secondary);
    line-height: 1.4;
}

/* Upload Card & Dropzone */
.upload-header-card {
    background: var(--bg-card);
    border: 1px solid var(--border-subtle);
    border-radius: 14px 14px 0 0;
    border-bottom: none;
    padding: 1.25rem 1.5rem 0.5rem 1.5rem;
}

.upload-title {
    font-size: 1.05rem;
    font-weight: 600;
    color: var(--text-primary);
    margin: 0;
}

.upload-hint {
    font-size: 0.85rem;
    color: var(--text-secondary);
    margin: 0.25rem 0 0 0;
}

[data-testid="stFileUploader"] {
    background: var(--bg-card);
    border: 1px solid var(--border-subtle);
    border-radius: 14px;
    padding: 1rem 1.25rem;
    box-shadow: var(--shadow-card);
}

[data-testid="stFileUploaderDropzone"] {
    background: rgba(99, 102, 241, 0.05) !important;
    border: 1.5px dashed rgba(129, 140, 248, 0.45) !important;
    border-radius: 12px !important;
    padding: 2rem 1.25rem !important;
    transition: border-color 0.2s ease, background 0.2s ease;
}

[data-testid="stFileUploaderDropzone"]:hover {
    border-color: #8B5CF6 !important;
    background: rgba(99, 102, 241, 0.1) !important;
}

/* Primary Gradient Button */
div.stButton > button[kind="primary"],
div.stDownloadButton > button {
    border-radius: 10px !important;
    font-weight: 600 !important;
    padding: 0.65rem 1.25rem !important;
    transition: transform 0.12s ease, box-shadow 0.15s ease !important;
}

div.stButton > button[kind="primary"] {
    background: var(--accent-gradient) !important;
    border: none !important;
    color: #FFFFFF !important;
    box-shadow: 0 6px 20px rgba(99, 102, 241, 0.35) !important;
}

div.stButton > button[kind="primary"]:hover:not(:disabled) {
    transform: translateY(-1px);
    box-shadow: 0 10px 24px rgba(139, 92, 246, 0.45) !important;
}

div.stButton > button[kind="secondary"] {
    background: var(--bg-card-elevated) !important;
    border: 1px solid var(--border-subtle) !important;
    color: var(--text-primary) !important;
    border-radius: 10px !important;
    font-weight: 500 !important;
}

div.stButton > button[kind="secondary"]:hover {
    border-color: var(--border-accent) !important;
    background: #1F2945 !important;
}

/* Generic SaaS Cards */
.saas-card {
    background: var(--bg-card);
    border: 1px solid var(--border-subtle);
    border-radius: 14px;
    padding: 1.25rem 1.4rem;
    margin-bottom: 1rem;
    box-shadow: var(--shadow-card);
}

.saas-card-title {
    font-size: 0.82rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: #A5B4FC;
    margin: 0 0 0.85rem 0;
}

.page-header {
    margin-bottom: 1.15rem;
}

.page-title {
    font-size: 1.65rem;
    font-weight: 800;
    color: #FFFFFF;
    margin: 0 0 0.25rem 0;
}

.page-subtitle {
    font-size: 0.94rem;
    color: var(--text-secondary);
    margin: 0;
}

.file-meta-bar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 0.5rem;
    padding-bottom: 0.5rem;
    border-bottom: 1px solid var(--border-subtle);
}

.file-name-text {
    font-weight: 600;
    font-size: 0.96rem;
    color: var(--text-primary);
}

.file-size-pill {
    font-size: 0.78rem;
    font-weight: 500;
    color: #C7D2FE;
    background: rgba(99, 102, 241, 0.14);
    border: 1px solid rgba(99, 102, 241, 0.3);
    padding: 0.2rem 0.65rem;
    border-radius: 999px;
}

/* 4-Step Progress Tracker */
.progress-tracker {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 0.75rem;
    margin: 1rem 0 1.25rem 0;
}

@media (max-width: 768px) {
    .progress-tracker {
        grid-template-columns: repeat(2, minmax(0, 1fr));
    }
}

.step-card {
    background: var(--bg-card);
    border: 1px solid var(--border-subtle);
    border-radius: 12px;
    padding: 0.85rem 1rem;
    display: flex;
    align-items: center;
    gap: 0.65rem;
}

.step-card.running {
    border-color: #818CF8;
    background: rgba(99, 102, 241, 0.12);
    box-shadow: 0 0 0 1px rgba(99, 102, 241, 0.25);
}

.step-card.done {
    border-color: rgba(16, 185, 129, 0.45);
    background: rgba(16, 185, 129, 0.09);
}

.step-card.error {
    border-color: rgba(239, 68, 68, 0.5);
    background: rgba(239, 68, 68, 0.1);
}

.step-icon {
    font-size: 1.15rem;
    line-height: 1;
}

.step-label {
    font-size: 0.88rem;
    font-weight: 600;
    color: var(--text-primary);
}

.step-status {
    font-size: 0.74rem;
    color: var(--text-secondary);
}

/* Metric Cards Grid (3-col or 4-col) */
.metric-grid {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 0.85rem;
    margin-bottom: 1rem;
}

.metric-grid-3 {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 0.85rem;
    margin-bottom: 1rem;
}

@media (max-width: 900px) {
    .metric-grid, .metric-grid-3 {
        grid-template-columns: repeat(2, minmax(0, 1fr));
    }
}

.metric-card {
    background: var(--bg-card);
    border: 1px solid var(--border-subtle);
    border-radius: 14px;
    padding: 1rem 1.15rem;
    box-shadow: var(--shadow-card);
}

.metric-label {
    font-size: 0.75rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: var(--text-secondary);
    margin-bottom: 0.4rem;
}

.metric-value {
    font-size: 1.18rem;
    font-weight: 700;
    color: var(--text-primary);
    word-break: break-word;
}

.muted-na {
    color: var(--text-muted) !important;
    font-weight: 500 !important;
}

/* Key-Value Details List */
.kv-list {
    display: flex;
    flex-direction: column;
    gap: 0.4rem;
}

.kv-row {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 1rem;
    padding: 0.5rem 0;
    border-bottom: 1px solid rgba(148, 163, 184, 0.1);
}

.kv-row:last-child {
    border-bottom: none;
}

.kv-key {
    font-size: 0.88rem;
    color: var(--text-secondary);
    font-weight: 500;
    min-width: 145px;
}

.kv-val {
    font-size: 0.92rem;
    color: var(--text-primary);
    font-weight: 600;
    text-align: right;
    word-break: break-word;
}

.summary-text {
    font-size: 0.96rem;
    line-height: 1.65;
    color: #E5E7EB;
    margin: 0;
}

/* Styled Alert Cards */
.alert-card {
    border-radius: 12px;
    padding: 0.95rem 1.15rem;
    margin: 0.75rem 0 1rem 0;
    border: 1px solid var(--border-subtle);
    display: flex;
    align-items: flex-start;
    gap: 0.75rem;
}

.alert-error {
    background: rgba(239, 68, 68, 0.1);
    border-color: rgba(239, 68, 68, 0.45);
    color: #FCA5A5;
}

.alert-warning {
    background: rgba(245, 158, 11, 0.1);
    border-color: rgba(245, 158, 11, 0.45);
    color: #FCD34D;
}

.alert-info {
    background: rgba(99, 102, 241, 0.1);
    border-color: rgba(99, 102, 241, 0.4);
    color: #C7D2FE;
}

.alert-success {
    background: rgba(16, 185, 129, 0.1);
    border-color: rgba(16, 185, 129, 0.45);
    color: #6EE7B7;
}

.alert-title {
    font-weight: 700;
    font-size: 0.92rem;
    margin-bottom: 0.15rem;
}

.alert-body {
    font-size: 0.88rem;
    line-height: 1.45;
    color: #E5E7EB;
}

/* History Cards & Empty State */
.history-card {
    background: var(--bg-card);
    border: 1px solid var(--border-subtle);
    border-radius: 14px;
    padding: 1.15rem 1.2rem;
    margin-bottom: 0.6rem;
    box-shadow: var(--shadow-card);
    min-height: 158px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
}

.history-file {
    font-size: 0.98rem;
    font-weight: 700;
    color: var(--text-primary);
    margin-bottom: 0.45rem;
    word-break: break-word;
}

.doc-badge {
    display: inline-block;
    font-size: 0.74rem;
    font-weight: 600;
    color: #C7D2FE;
    background: rgba(99, 102, 241, 0.16);
    border: 1px solid rgba(99, 102, 241, 0.35);
    padding: 0.2rem 0.65rem;
    border-radius: 999px;
    margin-bottom: 0.7rem;
}

.history-meta {
    font-size: 0.82rem;
    color: var(--text-secondary);
    line-height: 1.55;
}

.empty-state {
    background: var(--bg-card);
    border: 1px dashed var(--border-subtle);
    border-radius: 16px;
    padding: 3rem 1.5rem;
    text-align: center;
    margin-top: 1rem;
}

.empty-icon {
    font-size: 2.4rem;
    margin-bottom: 0.65rem;
}

.empty-title {
    font-size: 1.1rem;
    font-weight: 700;
    color: var(--text-primary);
    margin-bottom: 0.3rem;
}

.empty-sub {
    font-size: 0.9rem;
    color: var(--text-secondary);
}

/* Architecture Flow Diagram & Table */
.arch-flow {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: center;
    gap: 0.55rem;
    padding: 1.1rem 0.5rem;
}

.arch-node {
    background: var(--bg-card-elevated);
    border: 1px solid var(--border-accent);
    border-radius: 12px;
    padding: 0.75rem 1rem;
    min-width: 125px;
    text-align: center;
    box-shadow: 0 4px 16px rgba(2, 6, 23, 0.35);
}

.arch-node-title {
    font-size: 0.86rem;
    font-weight: 700;
    color: #FFFFFF;
}

.arch-node-sub {
    font-size: 0.72rem;
    color: #A5B4FC;
    margin-top: 0.15rem;
}

.arch-arrow {
    font-size: 1.15rem;
    font-weight: 700;
    color: #818CF8;
}

.service-table {
    width: 100%;
    border-collapse: collapse;
    font-size: 0.88rem;
}

.service-table th {
    text-align: left;
    padding: 0.65rem 0.75rem;
    color: #A5B4FC;
    font-size: 0.76rem;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    border-bottom: 1px solid var(--border-subtle);
}

.service-table td {
    padding: 0.7rem 0.75rem;
    color: #E5E7EB;
    border-bottom: 1px solid rgba(148, 163, 184, 0.1);
    vertical-align: top;
}

.service-table tr:last-child td {
    border-bottom: none;
}
</style>
"""


def inject_styles() -> None:
    """Inject the custom SaaS CSS into the app using render_html."""
    render_html(CUSTOM_CSS)
