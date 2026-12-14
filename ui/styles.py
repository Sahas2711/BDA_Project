"""Centralized CSS design system for the MovieLens Big Data dashboard."""

CSS = r"""
<style>
:root {
  --bg: #0b0f19;
  --bg-2: #111827;
  --surface: #161b27;
  --card: #1a2233;
  --card-2: #1f2937;
  --border: #2a3347;
  --border-2: #374151;
  --text: #e5e7eb;
  --text-muted: #9ca3af;
  --text-dim: #6b7280;
  --accent: #6366f1;
  --accent-2: #8b5cf6;
  --cyan: #22d3ee;
  --teal: #2dd4bf;
  --success: #10b981;
  --warning: #f59e0b;
  --danger: #ef4444;
  --radius: 12px;
  --radius-sm: 8px;
  --shadow: 0 4px 16px rgba(0,0,0,0.35);
  --shadow-sm: 0 2px 8px rgba(0,0,0,0.25);
}

html, body, [class*="css"] {
  font-family: 'Inter', 'Segoe UI', system-ui, -apple-system, sans-serif;
}

.block-container {
  padding-top: 1.2rem !important;
  padding-bottom: 2rem !important;
  max-width: 1400px;
}

/* Headings */
h1, h2, h3, h4 {
  color: var(--text) !important;
  font-weight: 700 !important;
  letter-spacing: -0.3px;
}
h1 { font-size: 1.9rem !important; margin-bottom: 0.2rem !important; }
h2 { font-size: 1.4rem !important; margin-top: 1.4rem !important; margin-bottom: 0.6rem !important; }
h3 { font-size: 1.15rem !important; margin-top: 1.1rem !important; margin-bottom: 0.4rem !important; color: var(--text) !important; }
p, li, span { color: var(--text); }

/* Sidebar */
section[data-testid="stSidebar"] {
  background: linear-gradient(180deg, #0d1321 0%, #111827 100%) !important;
  border-right: 1px solid var(--border);
}
section[data-testid="stSidebar"] .block-container { padding-top: 1.2rem; }
section[data-testid="stSidebar"] h1, section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3 { color: var(--text) !important; }
section[data-testid="stSidebar"] label { color: var(--text-muted) !important; }

/* Cards */
.ml-card {
  background: var(--card);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 1.1rem 1.3rem;
  margin-bottom: 0.9rem;
  box-shadow: var(--shadow-sm);
  transition: border-color 0.15s ease;
}
.ml-card:hover { border-color: var(--accent); }
.ml-card-title {
  font-size: 0.78rem;
  font-weight: 600;
  color: var(--text-muted);
  text-transform: uppercase;
  letter-spacing: 0.6px;
  margin-bottom: 0.4rem;
}
.ml-card-value {
  font-size: 1.9rem;
  font-weight: 700;
  color: var(--text);
  line-height: 1.1;
}
.ml-card-sub {
  font-size: 0.85rem;
  color: var(--text-dim);
  margin-top: 0.3rem;
}

/* KPI */
.kpi-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 0.8rem; margin: 0.8rem 0 1.2rem; }
.kpi-card {
  background: linear-gradient(135deg, #1a2233 0%, #1f2937 100%);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 1rem 1.2rem;
  box-shadow: var(--shadow-sm);
  position: relative;
  overflow: hidden;
}
.kpi-card::before {
  content: '';
  position: absolute;
  top: 0; left: 0; right: 0;
  height: 3px;
  background: linear-gradient(90deg, var(--accent), var(--cyan));
}
.kpi-icon { font-size: 1.3rem; margin-bottom: 0.3rem; }
.kpi-label { font-size: 0.78rem; color: var(--text-muted); text-transform: uppercase; letter-spacing: 0.6px; }
.kpi-value { font-size: 1.7rem; font-weight: 700; color: var(--text); margin-top: 0.2rem; }

/* Hero */
.hero {
  background: linear-gradient(135deg, #111827 0%, #1a2233 60%, #1f2937 100%);
  border: 1px solid var(--border);
  border-radius: 16px;
  padding: 1.6rem 1.8rem;
  margin-bottom: 1.2rem;
  box-shadow: var(--shadow);
}
.hero-title { font-size: 1.7rem; font-weight: 800; color: var(--text); margin: 0; }
.hero-sub { color: var(--text-muted); font-size: 0.95rem; margin-top: 0.4rem; line-height: 1.5; }
.hero-chips { margin-top: 0.8rem; display: flex; flex-wrap: wrap; gap: 0.4rem; }
.chip {
  background: rgba(99,102,241,0.12);
  border: 1px solid rgba(99,102,241,0.35);
  color: #c7d2fe;
  padding: 0.25rem 0.7rem;
  border-radius: 999px;
  font-size: 0.78rem;
  font-weight: 500;
}

/* Section header */
.section-h {
  display: flex; align-items: center; gap: 0.6rem;
  margin: 1.4rem 0 0.6rem;
  padding-bottom: 0.4rem;
  border-bottom: 1px solid var(--border);
}
.section-h .title { font-size: 1.25rem; font-weight: 700; color: var(--text); }
.section-h .sub { color: var(--text-muted); font-size: 0.85rem; margin-left: auto; }

/* Capability cards */
.cap-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 0.7rem; margin: 0.6rem 0 1rem; }
.cap-card {
  background: var(--card);
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  padding: 0.85rem 1rem;
  display: flex; align-items: center; gap: 0.7rem;
}
.cap-icon { font-size: 1.4rem; }
.cap-name { font-size: 0.9rem; font-weight: 600; color: var(--text); }
.cap-desc { font-size: 0.75rem; color: var(--text-dim); }

/* Status badge */
.status-badge {
  display: inline-flex; align-items: center; gap: 0.35rem;
  padding: 0.2rem 0.6rem;
  border-radius: 999px;
  font-size: 0.75rem;
  font-weight: 600;
}
.status-real { background: rgba(16,185,129,0.15); color: #6ee7b7; border: 1px solid rgba(16,185,129,0.35); }
.status-ref { background: rgba(245,158,11,0.15); color: #fcd34d; border: 1px solid rgba(245,158,11,0.35); }
.status-local { background: rgba(34,211,238,0.15); color: #67e8f9; border: 1px solid rgba(34,211,238,0.35); }

/* Empty state */
.empty-state {
  background: var(--card);
  border: 1px dashed var(--border-2);
  border-radius: var(--radius);
  padding: 1.6rem;
  text-align: center;
  color: var(--text-muted);
}
.empty-state .title { font-size: 1rem; font-weight: 600; color: var(--text); margin-bottom: 0.3rem; }
.empty-state .msg { font-size: 0.85rem; }

/* Layer architecture */
.layer {
  background: var(--card);
  border: 1px solid var(--border);
  border-left: 4px solid var(--accent);
  border-radius: var(--radius);
  padding: 0.9rem 1.1rem;
  margin-bottom: 0.6rem;
}
.layer .name { font-weight: 700; color: var(--text); font-size: 0.95rem; }
.layer .tech { color: var(--cyan); font-size: 0.8rem; font-weight: 500; margin-top: 0.2rem; }
.layer .desc { color: var(--text-muted); font-size: 0.85rem; margin-top: 0.3rem; line-height: 1.45; }
.layer-arrow { text-align: center; color: var(--text-dim); font-size: 1.2rem; margin: -0.2rem 0 0.4rem; }

/* Phase timeline */
.phase {
  background: var(--card);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 0.9rem 1.1rem;
  margin-bottom: 0.6rem;
  display: flex; gap: 0.9rem;
}
.phase-num {
  width: 34px; height: 34px;
  border-radius: 50%;
  background: linear-gradient(135deg, var(--accent), var(--accent-2));
  color: white; font-weight: 700; font-size: 0.85rem;
  display: flex; align-items: center; justify-content: center;
  flex-shrink: 0;
}
.phase-title { font-weight: 600; color: var(--text); font-size: 0.95rem; }
.phase-desc { color: var(--text-muted); font-size: 0.85rem; margin-top: 0.2rem; line-height: 1.45; }
.phase-tech { color: var(--cyan); font-size: 0.78rem; margin-top: 0.3rem; font-weight: 500; }

/* File explorer */
.file-row {
  display: flex; align-items: center; gap: 0.7rem;
  padding: 0.5rem 0.7rem;
  border-bottom: 1px solid var(--border);
  font-size: 0.88rem;
}
.file-row:last-child { border-bottom: none; }
.file-icon { font-size: 1.1rem; }
.file-name { color: var(--text); font-weight: 500; flex: 1; }
.file-type { color: var(--text-dim); font-size: 0.78rem; }

/* Streamlit overrides */
div[data-testid="stMetric"] {
  background: var(--card) !important;
  border: 1px solid var(--border) !important;
  border-radius: var(--radius-sm) !important;
  padding: 0.7rem 0.9rem !important;
}
div[data-testid="stMetric"] label { color: var(--text-muted) !important; }
div[data-testid="stMetric"] [data-testid="stMetricValue"] { color: var(--text) !important; }

div[data-testid="stDataFrame"] { border: 1px solid var(--border); border-radius: var(--radius-sm); overflow: hidden; }

.stButton>button, .stDownloadButton>button {
  background: linear-gradient(135deg, var(--accent), var(--accent-2)) !important;
  color: white !important;
  border: none !important;
  border-radius: var(--radius-sm) !important;
  font-weight: 600 !important;
  padding: 0.45rem 1rem !important;
}
.stButton>button:hover, .stDownloadButton>button:hover { filter: brightness(1.1); }

.stSelectbox label, .stRadio label { color: var(--text-muted) !important; }

.stTabs [data-baseweb="tab-list"] { gap: 0.4rem; border-bottom: 1px solid var(--border); }
.stTabs [data-baseweb="tab"] {
  background: transparent; color: var(--text-muted);
  border-radius: var(--radius-sm) var(--radius-sm) 0 0;
  padding: 0.5rem 1rem; font-weight: 500;
}
.stTabs [aria-selected="true"] { color: var(--text) !important; background: var(--card) !important; }

.stExpander { border: 1px solid var(--border) !important; border-radius: var(--radius-sm) !important; background: var(--card) !important; }

/* Hide streamlit chrome */
#MainMenu { visibility: hidden; }
footer { visibility: hidden; }
header { visibility: hidden; }

@media (max-width: 768px) {
  .block-container { padding-left: 0.8rem !important; padding-right: 0.8rem !important; }
  .hero-title { font-size: 1.4rem; }
  .kpi-value { font-size: 1.4rem; }
}
</style>
"""


def inject():
    import streamlit as st
    st.markdown(CSS, unsafe_allow_html=True)
