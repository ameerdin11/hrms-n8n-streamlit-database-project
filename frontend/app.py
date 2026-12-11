import streamlit as st
from ui_theme import apply_coral_theme, render_sidebar, render_stat_card, render_topbar

apply_coral_theme(page_title="HRMS Dashboard", page_icon="👥")
render_sidebar("Dashboard")

render_topbar(
    title="Dashboard",
    subtitle="Human Resource Management System Overview",
    badge="HRMS Workspace",
)

header_left, header_right = st.columns([3, 1])
with header_right:
    search = st.text_input(
        "Search employees",
        placeholder="Search employees",
        label_visibility="collapsed",
    )
    if st.button("+ Add employee", use_container_width=True):
        st.switch_page("pages/employee.py")

c1, c2, c3, c4 = st.columns(4)
with c1:
    render_stat_card("♙", "—", "Total employees", "#ffffff")
with c2:
    render_stat_card("◷", "—", "Present today", "#ffffff")
with c3:
    render_stat_card("□", "—", "On leave", "#ffffff")
with c4:
    render_stat_card("▣", "—", "Payroll status", "#ffffff")

st.markdown("")

left_big, right_stack = st.columns([2, 1])

with left_big:
    with st.container(border=True):
        st.subheader("Quick Module Access")
        st.caption("Open any core HRMS workspace directly.")

        m1, m2 = st.columns(2)
        with m1:
            st.markdown("**Employees**")
            st.caption("Directory, profiles, salary & AI assistant.")
            st.page_link(
                "pages/employee.py", label="Open Employees →", use_container_width=True
            )

            st.markdown("")
            st.markdown("**Attendance**")
            st.caption("Check-in/out, late hours & monthly reports.")
            st.page_link(
                "pages/attendance.py",
                label="Open Attendance →",
                use_container_width=True,
            )

        with m2:
            st.markdown("**Leave**")
            st.caption("Leave requests, approvals & balances.")
            st.page_link(
                "pages/leave.py", label="Open Leave →", use_container_width=True
            )

            st.markdown("")
            st.markdown("**Payroll**")
            st.caption("Salary structure, processing, payslips & AI.")
            st.page_link(
                "pages/payroll.py", label="Open Payroll →", use_container_width=True
            )

with right_stack:
    with st.container(border=True):
        st.subheader("System Status")
        st.caption("Active backend configuration")
        webhook_url = st.session_state.get(
            "n8n_base_url", "http://localhost:5678/webhook"
        )
        st.markdown(f"**Webhook:** `{webhook_url}`")
        st.markdown("**AI Mode:** Rule-Based / Deterministic")
        st.markdown("**Storage:** PostgreSQL")
