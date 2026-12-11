from datetime import date, datetime, time
from pathlib import Path
import sys

import pandas as pd
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from ui_theme import apply_coral_theme, render_sidebar, render_topbar
from services.attendance_service import (
    ask_attendance_assistant,
    check_in_employee,
    check_out_employee,
    get_monthly_attendance_report,
    mark_absent,
)

apply_coral_theme(
    page_title="Attendance Management",
    page_icon="🕒",
)
render_sidebar("Attendance")

render_topbar(
    title="Attendance Management",
    subtitle="Track check-ins, check-outs, working hours, absences, and reports",
    badge="HRMS Workspace",
)

# ==================================================
# SESSION STATE
# ==================================================

if "attendance_chat_history" not in st.session_state:
    st.session_state.attendance_chat_history = []

if "pending_att_ai_prompt" not in st.session_state:
    st.session_state.pending_att_ai_prompt = None

# ==================================================
# CURRENT MONTH KPI SUMMARY STRIP
# ==================================================

today = date.today()

try:
    current_rep = get_monthly_attendance_report(year=today.year, month=today.month)
    if current_rep.get("success") and isinstance(current_rep.get("summary"), dict):
        s = current_rep["summary"]
        k1, k2, k3, k4, k5 = st.columns(5)
        k1.metric("Total Logs", s.get("total_records", 0))
        k2.metric("Present", s.get("present_count", 0))
        k3.metric("Late", s.get("late_count", 0))
        k4.metric("Absent", s.get("absent_count", 0))
        k5.metric("Total Hours", f"{float(s.get('total_working_hours') or 0):.2f}h")
except Exception:
    st.caption("Connect n8n to view live attendance KPIs.")

st.markdown("")

# ==================================================
# TABS
# ==================================================

tab_ai, tab_checkin, tab_checkout, tab_absent, tab_report = st.tabs(
    [
        "🤖 AI Attendance Assistant",
        "🟢 Check-In",
        "🔴 Check-Out",
        "🚫 Mark Absent",
        "📊 Monthly Report",
    ]
)

# -------------------------------------------------------------------
# TAB 1: AI Attendance Assistant
# -------------------------------------------------------------------
with tab_ai:
    st.subheader("AI Attendance Assistant")
    st.caption(
        "Manage attendance with natural language or click a sample command below."
    )

    sample_att_prompts = [
        "Check in employee 1 today",
        "Check out employee 1 at 18:00 today",
        "Show monthly attendance report for December 2026",
    ]

    p_cols = st.columns(len(sample_att_prompts))
    for idx, sample in enumerate(sample_att_prompts):
        if p_cols[idx].button(
            sample, key=f"att_ai_sample_{idx}", use_container_width=True
        ):
            st.session_state.pending_att_ai_prompt = sample

    st.markdown("")

    for msg in st.session_state.attendance_chat_history:
        with st.chat_message(msg["role"]):
            if msg["role"] == "assistant":
                if msg.get("success", True):
                    st.success(msg["content"])
                else:
                    st.error(msg["content"])

                summary = msg.get("summary")
                if isinstance(summary, dict) and summary:
                    m1, m2, m3, m4 = st.columns(4)
                    m1.metric("Records", summary.get("total_records", 0))
                    m2.metric("Present", summary.get("present_count", 0))
                    m3.metric("Late", summary.get("late_count", 0))
                    m4.metric(
                        "Total Hours",
                        f"{float(summary.get('total_working_hours') or 0):.2f}h",
                    )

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

    typed_prompt = st.chat_input("Ask your HR attendance assistant...")
    user_prompt = typed_prompt or st.session_state.pending_att_ai_prompt

    if user_prompt:
        st.session_state.pending_att_ai_prompt = None
        st.session_state.attendance_chat_history.append(
            {"role": "user", "content": user_prompt}
        )
        with st.spinner("Processing attendance request..."):
            res = ask_attendance_assistant(user_prompt)

        st.session_state.attendance_chat_history.append(
            {
                "role": "assistant",
                "content": res.get("message", "Done."),
                "success": res.get("success", False),
                "summary": res.get("summary"),
                "data": res.get("data"),
            }
        )
        st.rerun()

    if st.session_state.attendance_chat_history:
        col_clear, _ = st.columns([1.5, 4.5])
        with col_clear:
            if st.button("🧹 Clear Chat History", key="clear_attendance_chat"):
                st.session_state.attendance_chat_history = []
                st.rerun()

# -------------------------------------------------------------------
# TAB 2: Check-In
# -------------------------------------------------------------------
with tab_checkin:
    st.subheader("Employee Check-In")
    st.caption("Shift starts at 09:00 with a 15-minute grace window.")

    with st.container(border=True):
        with st.form("check_in_form", clear_on_submit=True):
            c1, c2, c3 = st.columns(3)
            with c1:
                ci_emp_id = st.number_input(
                    "Employee ID", min_value=1, step=1, value=1, key="ci_emp_id"
                )
            with c2:
                ci_date = st.date_input(
                    "Attendance Date", value=date.today(), key="ci_date"
                )
            with c3:
                use_custom_ci_time = st.checkbox(
                    "Specify custom check-in time", value=False, key="use_ci_time"
                )
                ci_time = st.time_input(
                    "Check-In Time", value=time(9, 0), key="ci_time"
                )

            ci_notes = st.text_input(
                "Notes (optional)",
                placeholder="e.g., Arrived at office",
                key="ci_notes",
            )
            ci_submitted = st.form_submit_button(
                "🟢 Record Check-In", type="primary", use_container_width=True
            )

            if ci_submitted:
                check_in_iso = None
                if use_custom_ci_time:
                    dt_local = datetime.combine(ci_date, ci_time).astimezone()
                    check_in_iso = dt_local.isoformat()

                with st.spinner("Recording check-in..."):
                    result = check_in_employee(
                        employee_id=int(ci_emp_id),
                        attendance_date=ci_date.isoformat(),
                        check_in_at=check_in_iso,
                        notes=ci_notes,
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
# TAB 3: Check-Out
# -------------------------------------------------------------------
with tab_checkout:
    st.subheader("Employee Check-Out & Working Hours")
    st.caption("Log check-out to calculate total daily working hours.")

    with st.container(border=True):
        with st.form("check_out_form", clear_on_submit=True):
            o1, o2, o3 = st.columns(3)
            with o1:
                co_emp_id = st.number_input(
                    "Employee ID", min_value=1, step=1, value=1, key="co_emp_id"
                )
            with o2:
                co_date = st.date_input(
                    "Attendance Date", value=date.today(), key="co_date"
                )
            with o3:
                use_custom_co_time = st.checkbox(
                    "Specify custom check-out time", value=False, key="use_co_time"
                )
                co_time = st.time_input(
                    "Check-Out Time", value=time(17, 30), key="co_time"
                )

            co_notes = st.text_input(
                "Notes (optional)",
                placeholder="e.g., Completed daily deliverables",
                key="co_notes",
            )
            co_submitted = st.form_submit_button(
                "🔴 Record Check-Out", type="primary", use_container_width=True
            )

            if co_submitted:
                check_out_iso = None
                if use_custom_co_time:
                    dt_local = datetime.combine(co_date, co_time).astimezone()
                    check_out_iso = dt_local.isoformat()

                with st.spinner("Recording check-out..."):
                    result = check_out_employee(
                        employee_id=int(co_emp_id),
                        attendance_date=co_date.isoformat(),
                        check_out_at=check_out_iso,
                        notes=co_notes,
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
# TAB 4: Mark Absent
# -------------------------------------------------------------------
with tab_absent:
    st.subheader("Record Absence / Leave Status")
    st.caption("Mark an employee as absent, half day, or on leave for a specific date.")

    with st.container(border=True):
        with st.form("mark_absent_form", clear_on_submit=True):
            a1, a2, a3 = st.columns(3)
            with a1:
                ab_emp_id = st.number_input(
                    "Employee ID", min_value=1, step=1, value=1, key="ab_emp_id"
                )
            with a2:
                ab_date = st.date_input(
                    "Attendance Date", value=date.today(), key="ab_date"
                )
            with a3:
                ab_status = st.selectbox(
                    "Status",
                    options=["absent", "half_day", "on_leave"],
                    key="ab_status",
                )

            ab_notes = st.text_input(
                "Reason / Notes (optional)",
                placeholder="e.g., Sick leave or unexcused absence",
                key="ab_notes",
            )
            ab_submitted = st.form_submit_button(
                "Save Attendance Status", type="primary", use_container_width=True
            )

            if ab_submitted:
                with st.spinner("Saving attendance status..."):
                    result = mark_absent(
                        employee_id=int(ab_emp_id),
                        attendance_date=ab_date.isoformat(),
                        status=ab_status,
                        notes=ab_notes,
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
# TAB 5: Monthly Attendance Report
# -------------------------------------------------------------------
with tab_report:
    st.subheader("Monthly Attendance Report")
    st.caption("Filter logs by year, month, employee, or attendance status.")

    r1, r2, r3, r4 = st.columns(4)
    with r1:
        rep_year = st.number_input(
            "Year",
            min_value=2000,
            max_value=2100,
            step=1,
            value=today.year,
            key="rep_year",
        )
    with r2:
        rep_month = st.number_input(
            "Month (1-12)",
            min_value=1,
            max_value=12,
            step=1,
            value=today.month,
            key="rep_month",
        )
    with r3:
        rep_emp = st.number_input(
            "Employee ID (0 = All)", min_value=0, step=1, value=0, key="rep_emp"
        )
    with r4:
        rep_status = st.selectbox(
            "Status",
            options=["All", "present", "late", "absent", "half_day", "on_leave"],
            key="rep_status",
        )

    rep_res = get_monthly_attendance_report(
        year=int(rep_year),
        month=int(rep_month),
        employee_id=int(rep_emp) if rep_emp > 0 else None,
        status=rep_status,
    )

    if rep_res.get("success"):
        summary = rep_res.get("summary") or {}
        if summary:
            s1, s2, s3, s4, s5 = st.columns(5)
            s1.metric("Total Logs", summary.get("total_records", 0))
            s2.metric("Present", summary.get("present_count", 0))
            s3.metric("Late", summary.get("late_count", 0))
            s4.metric("Absent", summary.get("absent_count", 0))
            s5.metric(
                "Total Hours",
                f"{float(summary.get('total_working_hours') or 0):.2f}h",
            )

        rows = rep_res.get("data") or []
        if rows:
            df_rep = pd.DataFrame(rows)
            col_cfg = {}
            if "employee_id" in df_rep.columns:
                col_cfg["employee_id"] = st.column_config.NumberColumn(
                    "Employee ID", format="%d"
                )
            if "working_hours" in df_rep.columns:
                col_cfg["working_hours"] = st.column_config.NumberColumn(
                    "Working Hours", format="%.2f"
                )

            st.dataframe(
                df_rep,
                use_container_width=True,
                hide_index=True,
                column_config=col_cfg,
            )
        else:
            st.info(
                rep_res.get(
                    "message", "No attendance records found for the selected month."
                )
            )
    else:
        st.error(rep_res.get("message"))
