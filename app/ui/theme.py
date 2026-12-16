import streamlit as st


def inject_app_css() -> None:
    css = """
    <style>
    html, body, [data-testid="stAppViewContainer"], .main {
        scroll-behavior: smooth !important;
        overflow-y: auto !important;
    }
    .stApp {
        background-color: #0b0f19;
        color: #f8fafc;
    }
    /* Custom Vertical Scrollbar (Chrome, Edge, Safari) */
    ::-webkit-scrollbar {
        width: 10px;
        height: 10px;
    }
    ::-webkit-scrollbar-track {
        background: #060911;
        border-left: 1px solid #1e293b;
    }
    ::-webkit-scrollbar-thumb {
        background: linear-gradient(180deg, #00e5ff 0%, #1e40af 100%);
        border-radius: 6px;
        border: 2px solid #060911;
    }
    ::-webkit-scrollbar-thumb:hover {
        background: #38bdf8;
    }
    /* Custom Vertical Scrollbar (Firefox) */
    * {
        scrollbar-width: thin;
        scrollbar-color: #00e5ff #060911;
    }
    header[data-testid="stHeader"] {
        background: transparent !important;
    }
    [data-testid="stToolbar"],
    [data-testid="stActionButton"],
    [data-testid="stDecoration"],
    .stAppDeployButton,
    #MainMenu,
    footer {
        display: none !important;
        visibility: hidden !important;
    }
    .block-container {
        padding-top: clamp(1rem, 2.5vh, 2rem) !important;
        padding-bottom: clamp(4.8rem, 9vh, 6rem) !important;
        padding-left: clamp(0.75rem, 2.5vw, 2.5rem) !important;
        padding-right: clamp(0.75rem, 2.5vw, 2.5rem) !important;
        max-width: 1400px !important;
    }
    div.stButton > button, div.stDownloadButton > button {
        border-radius: 10px !important;
        border: 1px solid #334155 !important;
        font-weight: 600 !important;
        transition: transform 0.1s ease, border-color 0.15s ease !important;
    }
    div.stButton > button:hover, div.stDownloadButton > button:hover {
        border-color: #00e5ff !important;
    }
    div.stButton > button:active, div.stDownloadButton > button:active {
        transform: scale(0.98) !important;
    }
    /* Floating Quick Vertical Scroll Button */
    .scroll-top-btn {
        position: fixed;
        right: 22px;
        bottom: 68px;
        width: 42px;
        height: 42px;
        border-radius: 50%;
        background-color: #0f172a;
        border: 1.5px solid #00e5ff;
        color: #00e5ff !important;
        font-size: 1.15rem;
        font-weight: bold;
        display: flex;
        align-items: center;
        justify-content: center;
        text-decoration: none !important;
        z-index: 100000;
        box-shadow: 0 4px 14px rgba(0, 229, 255, 0.25);
        transition: transform 0.15s ease, background-color 0.15s ease;
    }
    .scroll-top-btn:hover {
        background-color: #00e5ff;
        color: #060911 !important;
        transform: translateY(-3px);
    }
    @media (max-width: 640px) {
        .brand-footer {
            font-size: 0.72rem !important;
            padding: 6px 8px !important;
        }
        .footer-disclaimer {
            font-size: 0.65rem !important;
        }
        .scroll-top-btn {
            right: 14px;
            bottom: 62px;
            width: 36px;
            height: 36px;
        }
    }
    @media (min-width: 641px) {
        .brand-footer {
            font-size: 0.85rem !important;
            padding: 7px 16px !important;
        }
        .footer-disclaimer {
            font-size: 0.73rem !important;
        }
    }
    .brand-footer {
        position: fixed;
        left: 0;
        bottom: 0;
        width: 100%;
        background-color: #060911 !important;
        border-top: 1px solid #1e293b !important;
        color: #f8fafc !important;
        text-align: center;
        z-index: 99999;
        box-shadow: 0 -4px 16px rgba(0, 0, 0, 0.75);
        line-height: 1.35;
    }
    .brand-footer strong {
        color: #ffffff !important;
    }
    .brand-footer a {
        color: #00e5ff !important;
        text-decoration: none;
        font-weight: 600;
    }
    .brand-footer a:hover {
        color: #7dd3fc !important;
        text-decoration: underline;
    }
    .footer-separator {
        margin: 0 8px;
        color: #64748b !important;
    }
    .footer-disclaimer {
        display: block;
        color: #94a3b8 !important;
        margin-top: 2px;
    }
    </style>
    <div id="top-anchor"></div>
    """
    st.markdown(css, unsafe_allow_html=True)


def render_brand_footer() -> None:
    footer_html = """
    <a href="#top-anchor" class="scroll-top-btn" title="Scroll to Top">▲</a>
    <div class="brand-footer">
        <span>🎓 <strong>Enterprise PDF Assessment &amp; Exam Portal</strong> • Built by <strong>T A Srinivas (Srinivasta)</strong> • Tanakala AI Solutions</span>
        <span class="footer-separator">|</span>
        <a href="https://www.linkedin.com/in/srinivas-t-a-557637119" target="_blank" rel="noopener noreferrer">LinkedIn</a>
        <span class="footer-separator">•</span>
        <a href="https://srinivasta.github.io" target="_blank" rel="noopener noreferrer">Website</a>
        <span class="footer-separator">•</span>
        <a href="mailto:tasrinivass@gmail.com">Email</a>
        <span class="footer-disclaimer">🔐 Zero-Exposure Server-Side Answer Isolation &amp; Role-Based Examination Engine</span>
    </div>
    """
    st.markdown(footer_html, unsafe_allow_html=True)
