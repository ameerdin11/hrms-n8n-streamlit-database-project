from datetime import date, timedelta
from pathlib import Path
import sys

import pandas as pd
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from ui_theme import apply_coral_theme, render_sidebar, render_topbar
from services.leave_service import (
    apply_leave,
    approve_leave,
    ask_leave_assistant,
    get_leave_balances,
    get_leave_history,
    reject_leave,
)

apply_coral_theme(
    page_title="Leave Management",
    page_icon="📅",
)
render_sidebar("Leave")

render_topbar(
    title="Leave Management",
    subtitle="Apply for leave, review requests, track balances, and use the AI assistant",
    badge="HRMS Workspace",
)

# ==================================================
# SESSION STATE
# ==================================================

if "leave_chat_history" not in st.session_state:
    st.session_state.leave_chat_history = []

if "pending_leave_ai_prompt" not in st.session_state:
    st.session_state.pending_leave_ai_prompt = None

# ==================================================
# KPI SUMMARY STRIP
# ==================================================

try:
    all_hist_res = get_leave_history(status="All")
    all_rows = all_hist_res.get("data") if all_hist_res.get("success") else []
    rows_list = all_rows if isinstance(all_rows, list) else []

    pending_cnt = sum(
        1 for r in rows_list if str(r.get("status", "")).lower() == "pending"
    )
    approved_cnt = sum(
        1 for r in rows_list if str(r.get("status", "")).lower() == "approved"
    )
    rejected_cnt = sum(
        1 for r in rows_list if str(r.get("status", "")).lower() == "rejected"
    )

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Pending Approvals", pending_cnt)
    m2.metric("Approved Leaves", approved_cnt)
    m3.metric("Rejected Leaves", rejected_cnt)
    m4.metric("Total Requests", len(rows_list))
except Exception:
    st.caption("Connect n8n to view live leave summary metrics.")

st.markdown("")

# ==================================================
# TABS
# ==================================================

tab_ai, tab_apply, tab_review, tab_balances, tab_history = st.tabs(
    [
        "🤖 AI Leave Assistant",
        "📝 Apply for Leave",
        "✅ Approve / Reject",
        "📊 Leave Balances",
        "📜 Leave History",
    ]
)

# -------------------------------------------------------------------
# TAB 1: AI Leave Assistant
# -------------------------------------------------------------------
with tab_ai:
    st.subheader("AI Leave Assistant")
    st.caption("Manage leaves with natural language or click a sample command below.")

    sample_leave_prompts = [
        "Show all pending leave requests",
        "Show leave balances for employee 1",
        "Apply annual leave for employee 1 from 2026-12-20 to 2026-12-22 for family trip",
    ]

    p_cols = st.columns(len(sample_leave_prompts))
    for idx, sample in enumerate(sample_leave_prompts):
        if p_cols[idx].button(
            sample, key=f"leave_ai_sample_{idx}", use_container_width=True
        ):
            st.session_state.pending_leave_ai_prompt = sample

    st.markdown("")

    for msg in st.session_state.leave_chat_history:
        with st.chat_message(msg["role"]):
            if msg["role"] == "assistant":
                if msg.get("success", True):
                    st.success(msg["content"])
                else:
                    st.error(msg["content"])
                data = msg.get("data")
                if isinstance(data, list) and data:
                    st.dataframe(
                        pd.DataFrame(data), use_container_width=True, hide_index=True
                    )
                elif isinstance(data, dict) and data:
                    st.dataframe(
                        pd.DataFrame([data]), use_container_width=True, hide_index=True
                    )
            else:
                st.write(msg["content"])

    typed_prompt = st.chat_input("Ask your HR leave assistant to manage leaves...")
    user_prompt = typed_prompt or st.session_state.pending_leave_ai_prompt

    if user_prompt:
        st.session_state.pending_leave_ai_prompt = None
        st.session_state.leave_chat_history.append(
            {"role": "user", "content": user_prompt}
        )
        with st.spinner("Processing leave request..."):
            res = ask_leave_assistant(user_prompt)

        st.session_state.leave_chat_history.append(
            {
                "role": "assistant",
                "content": res.get("message", "Done."),
                "success": res.get("success", False),
                "data": res.get("data"),
            }
        )
        st.rerun()

    if st.session_state.leave_chat_history:
        col_clear, _ = st.columns([1.5, 4.5])
        with col_clear:
            if st.button("🧹 Clear Chat History", key="clear_leave_chat"):
                st.session_state.leave_chat_history = []
                st.rerun()

# -------------------------------------------------------------------
# TAB 2: Apply for Leave
# -------------------------------------------------------------------
with tab_apply:
    st.subheader("Submit a Leave Request")
    st.caption("Select employee, leave type, date range, and reason.")

    with st.form("apply_leave_form", clear_on_submit=True):
        c1, c2 = st.columns(2)
        with c1:
            emp_id = st.number_input("Employee ID", min_value=1, step=1, value=1)
            leave_type = st.selectbox("Leave Type", options=["annual", "casual"])
        with c2:
            start_dt = st.date_input("Start Date", value=date.today())
            end_dt = st.date_input("End Date", value=date.today() + timedelta(days=1))

        reason = st.text_area(
            "Reason",
            placeholder="Enter reason for leave (e.g., family trip, personal work)...",
        )
        submitted = st.form_submit_button(
            "Submit Leave Request", type="primary", use_container_width=True
        )

        if submitted:
            if end_dt < start_dt:
                st.error("End Date cannot be earlier than Start Date.")
            elif not reason.strip():
                st.error("Please provide a reason for the leave request.")
            else:
                with st.spinner("Submitting leave request..."):
                    result = apply_leave(
                        employee_id=int(emp_id),
                        leave_type=leave_type,
                        start_date=start_dt.isoformat(),
                        end_date=end_dt.isoformat(),
                        reason=reason,
                    )
                if result.get("success"):
                    st.success(result.get("message"))
                    if result.get("data"):
                        st.dataframe(
                            pd.DataFrame([result["data"]]),
                            use_container_width=True,
                            hide_index=True,
                        )
                else:
                    st.error(result.get("message"))

# -------------------------------------------------------------------
# TAB 3: Approve / Reject Leave Requests
# -------------------------------------------------------------------
with tab_review:
    top_l, top_r = st.columns([3, 1])
    with top_l:
        st.subheader("Pending Leave Requests")
    with top_r:
        if st.button(
            "🔄 Refresh Pending", key="refresh_pending", use_container_width=True
        ):
            st.rerun()

    pending_res = get_leave_history(status="pending")
    pending_rows = pending_res.get("data") if pending_res.get("success") else []

    if pending_rows:
        st.dataframe(
            pd.DataFrame(pending_rows), use_container_width=True, hide_index=True
        )
    else:
        st.info("No pending leave requests right now.")

    st.markdown("")
    with st.container(border=True):
        st.subheader("Review a Request")
        r1, r2, r3 = st.columns([1, 1.2, 2.3])
        with r1:
            target_leave_id = st.number_input(
                "Leave Request ID", min_value=1, step=1, value=1, key="review_leave_id"
            )
        with r2:
            reviewer_name = st.text_input("Reviewed By", value="HR Admin")
        with r3:
            rejection_note = st.text_input(
                "Rejection Reason (optional)",
                placeholder="e.g., Team coverage needed",
            )

        b1, b2, _ = st.columns([1.2, 1.2, 3.6])
        with b1:
            if st.button("✅ Approve Leave", type="primary", use_container_width=True):
                with st.spinner("Approving leave..."):
                    res = approve_leave(
                        leave_id=int(target_leave_id), reviewed_by=reviewer_name
                    )
                if res.get("success"):
                    st.success(res.get("message"))
                else:
                    st.error(res.get("message"))
        with b2:
            if st.button("❌ Reject Leave", use_container_width=True):
                with st.spinner("Rejecting leave..."):
                    res = reject_leave(
                        leave_id=int(target_leave_id),
                        reviewed_by=reviewer_name,
                        reason=rejection_note,
                    )
                if res.get("success"):
                    st.success(res.get("message"))
                else:
                    st.error(res.get("message"))

# -------------------------------------------------------------------
# TAB 4: Leave Balances (Annual & Casual Tracking)
# -------------------------------------------------------------------
with tab_balances:
    st.subheader("Annual & Casual Leave Balances")
    f1, f2, f3 = st.columns(3)
    with f1:
        bal_emp_filter = st.number_input(
            "Employee ID (0 = All)", min_value=0, step=1, value=0, key="bal_emp"
        )
    with f2:
        bal_year_filter = st.number_input(
            "Year",
            min_value=2000,
            max_value=2100,
            step=1,
            value=date.today().year,
            key="bal_year",
        )
    with f3:
        bal_type_filter = st.selectbox(
            "Leave Type", options=["All", "annual", "casual"], key="bal_type"
        )

    bal_res = get_leave_balances(
        employee_id=int(bal_emp_filter) if bal_emp_filter > 0 else None,
        year=int(bal_year_filter),
        leave_type=bal_type_filter,
    )

    if bal_res.get("success"):
        bal_data = bal_res.get("data") or []
        if bal_data:
            df_bal = pd.DataFrame(bal_data)
            st.dataframe(df_bal, use_container_width=True, hide_index=True)
        else:
            st.info(bal_res.get("message", "No leave balances found."))
    else:
        st.error(bal_res.get("message"))

# -------------------------------------------------------------------
# TAB 5: Leave History
# -------------------------------------------------------------------
with tab_history:
    st.subheader("Leave Request History")
    h1, h2, h3 = st.columns(3)
    with h1:
        hist_emp_filter = st.number_input(
            "Employee ID (0 = All)", min_value=0, step=1, value=0, key="hist_emp"
        )
    with h2:
        hist_status_filter = st.selectbox(
            "Status",
            options=["All", "pending", "approved", "rejected"],
            key="hist_status",
        )
    with h3:
        hist_type_filter = st.selectbox(
            "Leave Type", options=["All", "annual", "casual"], key="hist_type"
        )

    hist_res = get_leave_history(
        employee_id=int(hist_emp_filter) if hist_emp_filter > 0 else None,
        status=hist_status_filter,
        leave_type=hist_type_filter,
    )

    if hist_res.get("success"):
        hist_data = hist_res.get("data") or []
        if hist_data:
            st.dataframe(
                pd.DataFrame(hist_data), use_container_width=True, hide_index=True
            )
        else:
            st.info(hist_res.get("message", "No leave requests found."))
    else:
        st.error(hist_res.get("message"))
