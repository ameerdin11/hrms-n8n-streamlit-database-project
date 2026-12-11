import streamlit as st


def apply_coral_theme(page_title, page_icon):
    st.set_page_config(
        page_title=page_title,
        page_icon=page_icon,
        layout="wide",
    )

    st.markdown(
        """
        <style>
        :root {
            --border: #e8eaf1;
            --text: #111827;
            --muted: #667085;
            --primary: #4f46e5;
            --primary-soft: #eef2ff;
            --surface: #ffffff;
            --background: #f6f7fb;
        }
        .stApp {
            background: var(--background);
            color: var(--text);
        }
        .block-container {
            max-width: 1380px;
            padding-top: 1.5rem;
            padding-left: 2rem;
            padding-right: 2rem;
        }
        [data-testid="stSidebar"] {
            background: #ffffff;
            border-right: 1px solid var(--border);
            box-shadow: 8px 0 24px rgba(15, 23, 42, 0.03);
        }
        [data-testid="stSidebar"] * {
            color: var(--text);
        }
        [data-testid="stSidebarNav"] {
            display: none;
        }
        [data-testid="stSidebar"] .block-container {
            padding: 1.25rem 1rem;
        }
        .hrms-brand {
            display: flex;
            align-items: center;
            gap: 0.75rem;
            padding: 0.25rem 0.25rem 1.5rem;
        }
        .hrms-brand-mark {
            display: grid;
            width: 2.25rem;
            height: 2.25rem;
            place-items: center;
            border-radius: 0.7rem;
            background: var(--primary);
            color: #ffffff;
            font-weight: 800;
            letter-spacing: -0.02em;
        }
        .hrms-brand-name {
            font-size: 1.05rem;
            font-weight: 750;
        }
        .hrms-nav-label {
            margin: 0.35rem 0.75rem 0.4rem;
            color: #98a2b3;
            font-size: 0.68rem;
            font-weight: 700;
            letter-spacing: 0.08em;
            text-transform: uppercase;
        }
        .hrms-nav-link {
            display: block;
            margin: 0.15rem 0;
            padding: 0.65rem 0.75rem;
            border-radius: 0.7rem;
            color: #475467;
            font-weight: 550;
            text-decoration: none;
        }
        .hrms-nav-link:hover {
            background: #f5f7ff;
            color: var(--primary);
        }
        .hrms-nav-link.active {
            background: var(--primary-soft);
            color: var(--primary);
            font-weight: 700;
        }
        .hrms-sidebar-status {
            position: fixed;
            bottom: 1.25rem;
            left: 1rem;
            width: 13.5rem;
            padding: 0.85rem;
            border: 1px solid var(--border);
            border-radius: 0.85rem;
            background: #f9fafb;
        }
        .hrms-sidebar-status strong {
            display: flex;
            align-items: center;
            gap: 0.45rem;
            font-size: 0.78rem;
        }
        .hrms-sidebar-status strong::before {
            width: 0.45rem;
            height: 0.45rem;
            border-radius: 50%;
            background: #22c55e;
            content: "";
        }
        .hrms-sidebar-status p {
            margin: 0.25rem 0 0;
            color: #98a2b3;
            font-size: 0.68rem;
            line-height: 1.35;
        }
        .hrms-topbar {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 1rem;
            margin-bottom: 1.25rem;
        }
        .hrms-topbar h1 {
            margin: 0;
            color: var(--text);
            font-size: 1.7rem;
            letter-spacing: -0.03em;
        }
        .hrms-topbar p {
            margin: 0.25rem 0 0;
            color: var(--muted);
            font-size: 0.85rem;
        }
        .hrms-badge {
            display: none;
        }
        .hrms-stat-card {
            min-height: 8.2rem;
            padding: 1.25rem;
            border: 1px solid var(--border);
            border-radius: 0.9rem;
            background: var(--surface) !important;
            box-shadow: 0 6px 18px rgba(15, 23, 42, 0.04);
        }
        .hrms-stat-card .icon {
            display: grid;
            width: 2.25rem;
            height: 2.25rem;
            place-items: center;
            border-radius: 0.65rem;
            background: var(--primary-soft);
            color: var(--primary);
            font-size: 1.15rem;
        }
        .hrms-stat-card h3 {
            margin: 0.85rem 0 0.15rem;
            color: var(--text);
            font-size: 1.15rem;
        }
        .hrms-stat-card p {
            margin: 0;
            color: var(--muted);
            font-size: 0.78rem;
        }
        div[data-testid="stMetric"] {
            padding: 1.15rem;
            border: 1px solid var(--border);
            border-radius: 0.9rem;
            background: var(--surface);
            box-shadow: 0 6px 18px rgba(15, 23, 42, 0.04);
        }
        div[data-testid="stVerticalBlockBorderWrapper"],
        div[data-testid="stForm"] {
            border: 1px solid var(--border) !important;
            border-radius: 0.9rem !important;
            background: var(--surface) !important;
            box-shadow: 0 6px 18px rgba(15, 23, 42, 0.04) !important;
        }
        .stButton > button, .stFormSubmitButton > button {
            border: 1px solid var(--primary);
            border-radius: 0.65rem;
            font-weight: 600;
            color: #ffffff;
            background: var(--primary);
            box-shadow: none;
        }
        .stButton > button:hover, .stFormSubmitButton > button:hover {
            border-color: #4338ca;
            background: #4338ca;
        }
        div[data-testid="stTextInput"] input,
        div[data-testid="stNumberInput"] input,
        div[data-testid="stTextArea"] textarea,
        div[data-testid="stSelectbox"] > div > div {
            border-radius: 0.65rem !important;
            border-color: var(--border) !important;
            background: #ffffff !important;
        }
        div[data-testid="stTabs"] {
            margin-top: 0.25rem;
        }
        div[data-testid="stTabs"] button[role="tab"] {
            border-radius: 0.65rem 0.65rem 0 0;
        }
        div[data-testid="stDataFrame"],
        div[data-testid="stDataEditor"] {
            border: 1px solid var(--border);
            border-radius: 0.85rem;
            overflow: hidden;
            background: #ffffff;
            box-shadow: 0 6px 18px rgba(15, 23, 42, 0.04);
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_topbar(title, subtitle, badge):
    st.markdown(
        f"""
        <div class="hrms-topbar">
            <div>
                <h1>{title}</h1>
                <p>{subtitle}</p>
            </div>
            <span class="hrms-badge">{badge}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_sidebar(active_page):
    with st.sidebar:
        st.markdown(
            """
            <div class="hrms-brand">
                <span class="hrms-brand-mark">HR</span>
                <span class="hrms-brand-name">HRMS</span>
            </div>
            <div class="hrms-nav-label">Workspace</div>
            """,
            unsafe_allow_html=True,
        )
        pages = [
            ("Dashboard", "/", "⌘"),
            ("Employees", "/employee", "♙"),
            ("Attendance", "/attendance", "◷"),
            ("Leave", "/leave", "□"),
            ("Payroll", "/payroll", "▣"),
        ]
        nav_html = "".join(
            (
                f'<a class="hrms-nav-link{" active" if label == active_page else ""}" '
                f'href="{path}" target="_self" rel="noopener">'
                f'{icon}&nbsp;&nbsp;{label}</a>'
            )
            for label, path, icon in pages
        )
        st.markdown(nav_html, unsafe_allow_html=True)

        st.markdown(
            """
            <div class="hrms-sidebar-status">
                <strong>n8n connected</strong>
                <p>Automation workflows are running.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_stat_card(icon, title, subtitle, background):
    st.markdown(
        f"""
        <div class="hrms-stat-card" style="background: {background};">
            <div class="icon">{icon}</div>
            <h3>{title}</h3>
            <p>{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
