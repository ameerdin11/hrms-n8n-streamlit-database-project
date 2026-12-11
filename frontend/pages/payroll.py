from pathlib import Path
import sys
from typing import Any, Dict, Optional

import pandas as pd
import requests
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from ui_theme import apply_coral_theme, render_sidebar, render_topbar

DEFAULT_BASE_URL = st.session_state.get("n8n_base_url", "http://localhost:5678/webhook")

apply_coral_theme(
    page_title="HRMS - Payroll Management",
    page_icon="💰",
)
render_sidebar("Payroll")


def call_webhook(
    endpoint: str, payload: Dict[str, Any], base_url: str = DEFAULT_BASE_URL
) -> Dict[str, Any]:
    """Send POST request to an n8n webhook and return normalized dict response."""
    url = f"{base_url.rstrip('/')}/{endpoint.lstrip('/')}"
    try:
        resp = requests.post(url, json=payload, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        if isinstance(data, list) and len(data) > 0 and isinstance(data[0], dict):
            return data[0]
        if isinstance(data, dict):
            return data
        return {"success": True, "message": "Response received.", "data": data}
    except requests.exceptions.RequestException as exc:
        return {
            "success": False,
            "message": f"Webhook request failed: {exc}",
            "data": None,
        }
    except ValueError:
        return {
            "success": False,
            "message": "Invalid JSON returned by n8n webhook.",
            "data": None,
        }


def render_payslip_card(payslip: Optional[Dict[str, Any]]) -> None:
    """Render itemized payslip breakdown safely without assuming non-existent columns."""
    if not payslip:
        st.info("No payslip data available to display.")
        return

    if "earnings" in payslip and "deductions_and_tax" in payslip:
        earnings = payslip.get("earnings") or {}
        deductions = payslip.get("deductions_and_tax") or {}
        emp_id = payslip.get("employee_id")
        period = payslip.get("pay_period")
        status = payslip.get("payment_status", "processed")
        net_salary = payslip.get("net_salary", 0)
        notes = payslip.get("notes")
    else:
        emp_id = payslip.get("employee_id")
        period = (
            f"{payslip.get('pay_year', '')}-"
            f"{str(payslip.get('pay_month', '')).zfill(2)}"
        )
        status = payslip.get("payment_status", "processed")
        net_salary = payslip.get("net_salary", 0)
        notes = payslip.get("notes")
        earnings = {
            "basic_salary": payslip.get("basic_salary", 0),
            "house_rent_allowance": payslip.get("house_rent_allowance", 0),
            "medical_allowance": payslip.get("medical_allowance", 0),
            "transport_allowance": payslip.get("transport_allowance", 0),
            "total_allowances": payslip.get("total_allowances", 0),
            "bonus": payslip.get("bonus", 0),
            "gross_salary": payslip.get("gross_salary", 0),
        }
        deductions = {
            "absent_days": payslip.get("absent_days", 0),
            "attendance_deduction": payslip.get("attendance_deduction", 0),
            "provident_fund_deduction": payslip.get("provident_fund_deduction", 0),
            "other_deductions": payslip.get("other_deductions", 0),
            "tax_rate_percent": payslip.get("tax_rate_percent", 0),
            "tax_amount": payslip.get("tax_amount", 0),
            "total_deductions_and_tax": payslip.get(
                "total_deductions_and_tax",
                float(payslip.get("attendance_deduction", 0) or 0)
                + float(payslip.get("other_deductions", 0) or 0)
                + float(payslip.get("tax_amount", 0) or 0),
            ),
        }

    with st.container(border=True):
        st.subheader(f"Payslip — Employee #{emp_id} ({period})")
        m1, m2, m3 = st.columns(3)
        m1.metric(
            "Gross Salary",
            f"{float(earnings.get('gross_salary', 0) or 0):,.2f}",
        )
        m2.metric(
            "Deductions & Tax",
            f"{float(deductions.get('total_deductions_and_tax', 0) or 0):,.2f}",
        )
        m3.metric("Net Salary", f"{float(net_salary or 0):,.2f}")
        st.caption(f"Payment Status: **{status}**")

        col_earn, col_ded = st.columns(2)
        with col_earn:
            st.markdown("**Earnings Breakdown**")
            df_earn = pd.DataFrame(
                [{"Component": k, "Amount": v} for k, v in earnings.items()]
            )
            st.dataframe(
                df_earn,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "Component": st.column_config.TextColumn("Component"),
                    "Amount": st.column_config.NumberColumn("Amount", format="%.2f"),
                },
            )
        with col_ded:
            st.markdown("**Deductions & Tax Breakdown**")
            df_ded = pd.DataFrame(
                [{"Component": k, "Value": v} for k, v in deductions.items()]
            )
            st.dataframe(
                df_ded,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "Component": st.column_config.TextColumn("Component"),
                    "Value": st.column_config.NumberColumn("Value", format="%.2f"),
                },
            )

        if notes:
            st.info(f"Notes: {notes}")


render_topbar(
    title="Payroll Management",
    subtitle="Manage salary structures, payroll processing, adjustments, and payslips",
    badge="HRMS Workspace",
)

with st.sidebar:
    st.header("n8n Webhook Settings")
    base_url = st.text_input("n8n Webhook Base URL", value=DEFAULT_BASE_URL)
    st.session_state["n8n_base_url"] = base_url
    st.caption(f"Active Target: `{base_url.rstrip('/')}`")

if "payroll_chat_history" not in st.session_state:
    st.session_state["payroll_chat_history"] = []

if "pending_payroll_ai_prompt" not in st.session_state:
    st.session_state["pending_payroll_ai_prompt"] = None

if "payroll_report_result" not in st.session_state:
    st.session_state["payroll_report_result"] = None

tab_ai, tab_struct, tab_process, tab_adjust, tab_payslip, tab_report = st.tabs(
    [
        "🤖 AI Payroll Assistant",
        "💼 1. Salary Structure",
        "⚙️ 2. Monthly Processing",
        "➕ 3. Adjustments",
        "🧾 4. Payslip",
        "📊 5. Monthly Report",
    ]
)

# -------------------------------------------------------------------
# TAB 0: Workflow 6 - HRMS AI Payroll Assistant (/webhook/payroll/ai)
# -------------------------------------------------------------------
with tab_ai:
    st.subheader("HRMS AI Payroll Assistant")
    st.caption(
        "Send natural language commands to `/webhook/payroll/ai` or pick a quick command."
    )

    sample_payroll_prompts = [
        "Process payroll for December 2026",
        "Add 5000 bonus to employee 1 for December 2026",
        "Generate payslip for employee 1 for December 2026",
    ]

    p_cols = st.columns(len(sample_payroll_prompts))
    for idx, sample in enumerate(sample_payroll_prompts):
        if p_cols[idx].button(
            sample, key=f"pay_ai_sample_{idx}", use_container_width=True
        ):
            st.session_state["pending_payroll_ai_prompt"] = sample

    st.markdown("")

    for item in st.session_state["payroll_chat_history"]:
        with st.chat_message("user"):
            st.write(item["prompt"])

        with st.chat_message("assistant"):
            resp = item["response"]
            if resp.get("success"):
                st.success(resp.get("message", "Completed."))
            else:
                st.error(resp.get("message", "Action failed."))

            rows = resp.get("data")
            if isinstance(rows, list) and len(rows) > 0:
                st.dataframe(
                    pd.DataFrame(rows), use_container_width=True, hide_index=True
                )
            elif isinstance(rows, dict) and rows:
                st.json(rows)

    typed_prompt = st.chat_input(
        "Ask Payroll AI (e.g., Process payroll for December 2026)..."
    )
    active_prompt = typed_prompt or st.session_state["pending_payroll_ai_prompt"]

    if active_prompt:
        st.session_state["pending_payroll_ai_prompt"] = None
        clean_prompt = active_prompt.strip()
        with st.spinner("Sending command to Payroll AI..."):
            res = call_webhook("payroll/ai", {"message": clean_prompt}, base_url)
        st.session_state["payroll_chat_history"].append(
            {"prompt": clean_prompt, "response": res}
        )
        st.rerun()

    if st.session_state["payroll_chat_history"]:
        col_clr, _ = st.columns([1.5, 4.5])
        with col_clr:
            if st.button("🧹 Clear Chat History", key="clear_payroll_chat"):
                st.session_state["payroll_chat_history"] = []
                st.rerun()

# -------------------------------------------------------------------
# TAB 1: Workflow 1 - Salary Structure Setup (/webhook/payroll/salary-structure)
# -------------------------------------------------------------------
with tab_struct:
    st.subheader("Workflow 1 — Salary Structure Setup")
    st.caption(
        "Configure base salary, allowances, deductions, tax rate, and effective date."
    )

    with st.container(border=True):
        with st.form("salary_structure_form"):
            c1, c2, c3 = st.columns(3)
            employee_id = c1.number_input("Employee ID", min_value=1, step=1, value=1)
            basic_salary = c2.number_input(
                "Basic Salary", min_value=0.0, step=1000.0, value=80000.0, format="%.2f"
            )
            tax_rate_percent = c3.number_input(
                "Tax Rate (%)",
                min_value=0.0,
                max_value=100.0,
                step=0.5,
                value=5.0,
                format="%.2f",
            )

            c4, c5, c6, c7 = st.columns(4)
            hra = c4.number_input(
                "House Rent Allowance",
                min_value=0.0,
                step=500.0,
                value=15000.0,
                format="%.2f",
            )
            med = c5.number_input(
                "Medical Allowance",
                min_value=0.0,
                step=500.0,
                value=5000.0,
                format="%.2f",
            )
            trans = c6.number_input(
                "Transport Allowance",
                min_value=0.0,
                step=500.0,
                value=5000.0,
                format="%.2f",
            )
            other_all = c7.number_input(
                "Other Allowances",
                min_value=0.0,
                step=500.0,
                value=0.0,
                format="%.2f",
            )

            c8, c9, c10 = st.columns(3)
            pf_ded = c8.number_input(
                "Provident Fund Deduction",
                min_value=0.0,
                step=500.0,
                value=2000.0,
                format="%.2f",
            )
            other_ded = c9.number_input(
                "Other Deductions",
                min_value=0.0,
                step=500.0,
                value=0.0,
                format="%.2f",
            )
            effective_from = c10.date_input("Effective From")

            submitted_struct = st.form_submit_button(
                "💾 Save Salary Structure", type="primary", use_container_width=True
            )
            if submitted_struct:
                payload = {
                    "employee_id": int(employee_id),
                    "basic_salary": float(basic_salary),
                    "house_rent_allowance": float(hra),
                    "medical_allowance": float(med),
                    "transport_allowance": float(trans),
                    "other_allowances": float(other_all),
                    "provident_fund_deduction": float(pf_ded),
                    "other_deductions": float(other_ded),
                    "tax_rate_percent": float(tax_rate_percent),
                    "effective_from": str(effective_from),
                }
                with st.spinner("Saving salary structure..."):
                    res = call_webhook("payroll/salary-structure", payload, base_url)
                if res.get("success"):
                    st.success(res.get("message", "Saved."))
                    if res.get("data"):
                        row = (
                            res["data"][0]
                            if isinstance(res["data"], list)
                            else res["data"]
                        )
                        st.dataframe(
                            pd.DataFrame([row]),
                            use_container_width=True,
                            hide_index=True,
                        )
                else:
                    st.error(res.get("message", "Failed to save salary structure."))

# -------------------------------------------------------------------
# TAB 2: Workflow 2 - Monthly Salary Processing (/webhook/payroll/process)
# -------------------------------------------------------------------
with tab_process:
    st.subheader("Workflow 2 — Monthly Salary Processing")
    st.caption(
        "Calculate attendance deductions, tax, gross salary, and net salary for a period."
    )

    with st.container(border=True):
        with st.form("process_payroll_form"):
            p1, p2, p3 = st.columns(3)
            pay_year = p1.number_input(
                "Pay Year", min_value=2020, max_value=2100, step=1, value=2026
            )
            pay_month = p2.number_input(
                "Pay Month (1-12)", min_value=1, max_value=12, step=1, value=12
            )
            emp_filter = p3.text_input(
                "Employee ID (Leave blank for all employees)",
                value="",
                placeholder="e.g., 1",
            )

            submitted_process = st.form_submit_button(
                "⚙️ Process Monthly Payroll", type="primary", use_container_width=True
            )
            if submitted_process:
                payload: Dict[str, Any] = {
                    "pay_year": int(pay_year),
                    "pay_month": int(pay_month),
                }
                if emp_filter.strip():
                    payload["employee_id"] = int(emp_filter.strip())

                with st.spinner("Processing monthly payroll..."):
                    res = call_webhook("payroll/process", payload, base_url)

                if res.get("success"):
                    st.success(res.get("message", "Payroll processed."))
                else:
                    st.warning(res.get("message", "No records processed."))

                if isinstance(res.get("data"), list) and len(res["data"]) > 0:
                    st.dataframe(
                        pd.DataFrame(res["data"]),
                        use_container_width=True,
                        hide_index=True,
                    )

# -------------------------------------------------------------------
# TAB 3: Workflow 3 - Allowances & Deductions Adjustment (/webhook/payroll/adjust)
# -------------------------------------------------------------------
with tab_adjust:
    st.subheader("Workflow 3 — Allowances & Deductions Adjustment")
    st.caption(
        "Apply bonus, allowance, or deduction adjustments and recalculate net pay."
    )

    with st.container(border=True):
        with st.form("adjust_payroll_form"):
            a1, a2, a3 = st.columns(3)
            adj_emp_id = a1.number_input(
                "Employee ID", min_value=1, step=1, value=1, key="adj_emp"
            )
            adj_year = a2.number_input(
                "Pay Year",
                min_value=2020,
                max_value=2100,
                step=1,
                value=2026,
                key="adj_yr",
            )
            adj_month = a3.number_input(
                "Pay Month (1-12)",
                min_value=1,
                max_value=12,
                step=1,
                value=12,
                key="adj_mo",
            )

            a4, a5, a6 = st.columns(3)
            bonus_delta = a4.number_input(
                "Bonus Adjustment (+/-)",
                step=500.0,
                value=5000.0,
                format="%.2f",
            )
            extra_all_delta = a5.number_input(
                "Extra Allowance Adjustment (+/-)",
                step=500.0,
                value=0.0,
                format="%.2f",
            )
            other_ded_delta = a6.number_input(
                "Other Deduction Adjustment (+/-)",
                step=500.0,
                value=1000.0,
                format="%.2f",
            )

            adj_notes = st.text_input(
                "Adjustment Notes", placeholder="e.g., December performance bonus"
            )
            submitted_adj = st.form_submit_button(
                "✅ Apply Adjustment", type="primary", use_container_width=True
            )
            if submitted_adj:
                payload = {
                    "employee_id": int(adj_emp_id),
                    "pay_year": int(adj_year),
                    "pay_month": int(adj_month),
                    "bonus_delta": float(bonus_delta),
                    "extra_allowance_delta": float(extra_all_delta),
                    "other_deductions_delta": float(other_ded_delta),
                    "notes": adj_notes.strip() or None,
                }
                with st.spinner("Applying adjustment..."):
                    res = call_webhook("payroll/adjust", payload, base_url)

                if res.get("success"):
                    st.success(res.get("message", "Adjustment applied."))
                    if res.get("data"):
                        row = (
                            res["data"][0]
                            if isinstance(res["data"], list)
                            else res["data"]
                        )
                        st.dataframe(
                            pd.DataFrame([row]),
                            use_container_width=True,
                            hide_index=True,
                        )
                else:
                    st.error(res.get("message", "Adjustment failed."))

# -------------------------------------------------------------------
# TAB 4: Workflow 4 - Payslip Generation (/webhook/payroll/payslip)
# -------------------------------------------------------------------
with tab_payslip:
    st.subheader("Workflow 4 — Payslip Generation")
    st.caption("Generate an itemized payslip for an employee and pay period.")

    with st.container(border=True):
        with st.form("payslip_form"):
            s1, s2, s3 = st.columns(3)
            slip_emp_id = s1.number_input(
                "Employee ID", min_value=1, step=1, value=1, key="slip_emp"
            )
            slip_year = s2.number_input(
                "Pay Year",
                min_value=2020,
                max_value=2100,
                step=1,
                value=2026,
                key="slip_yr",
            )
            slip_month = s3.number_input(
                "Pay Month (1-12)",
                min_value=1,
                max_value=12,
                step=1,
                value=12,
                key="slip_mo",
            )

            submitted_slip = st.form_submit_button(
                "🧾 Generate Payslip", type="primary", use_container_width=True
            )
            if submitted_slip:
                payload = {
                    "employee_id": int(slip_emp_id),
                    "pay_year": int(slip_year),
                    "pay_month": int(slip_month),
                }
                with st.spinner("Generating payslip..."):
                    res = call_webhook("payroll/payslip", payload, base_url)
                if res.get("success"):
                    st.success(res.get("message", "Payslip generated."))
                    render_payslip_card(res.get("data"))
                else:
                    st.warning(res.get("message", "Payslip not found."))

# -------------------------------------------------------------------
# TAB 5: Workflow 5 - Monthly Payroll Report (/webhook/payroll/report)
# -------------------------------------------------------------------
with tab_report:
    st.subheader("Workflow 5 — Monthly Payroll Report")
    st.caption("Review monthly totals, filter by payment status, and export CSV.")

    with st.container(border=True):
        with st.form("report_form"):
            r1, r2, r3 = st.columns(3)
            rep_year = r1.number_input(
                "Pay Year",
                min_value=2020,
                max_value=2100,
                step=1,
                value=2026,
                key="rep_yr",
            )
            rep_month = r2.number_input(
                "Pay Month (1-12)",
                min_value=1,
                max_value=12,
                step=1,
                value=12,
                key="rep_mo",
            )
            rep_status = r3.selectbox(
                "Payment Status Filter", options=["All", "processed", "paid", "hold"]
            )

            submitted_rep = st.form_submit_button(
                "📊 Load Monthly Report", type="primary", use_container_width=True
            )
            if submitted_rep:
                payload: Dict[str, Any] = {
                    "pay_year": int(rep_year),
                    "pay_month": int(rep_month),
                }
                if rep_status != "All":
                    payload["payment_status"] = rep_status

                with st.spinner("Loading monthly report..."):
                    res = call_webhook("payroll/report", payload, base_url)

                st.session_state["payroll_report_result"] = res

    report_result = st.session_state["payroll_report_result"]
    if report_result:
        if report_result.get("success"):
            st.success(report_result.get("message", "Report loaded."))
            summary = report_result.get("summary") or {}
            if summary:
                k1, k2, k3, k4 = st.columns(4)
                k1.metric(
                    "Total Employees",
                    int(summary.get("total_employees", 0) or 0),
                )
                k2.metric(
                    "Total Gross",
                    f"{float(summary.get('total_gross_salary', 0) or 0):,.2f}",
                )
                k3.metric(
                    "Total Deductions & Tax",
                    f"{float(float(summary.get('total_deductions', 0) or 0) + float(summary.get('total_tax', 0) or 0)):,.2f}",
                )
                k4.metric(
                    "Total Net Payout",
                    f"{float(summary.get('total_net_payout', 0) or 0):,.2f}",
                )

            rows = report_result.get("data") or []
            if len(rows) > 0:
                df_rep = pd.DataFrame(rows)
                st.dataframe(df_rep, use_container_width=True, hide_index=True)
                csv_bytes = df_rep.to_csv(index=False).encode("utf-8")
                st.download_button(
                    label="⬇️ Download CSV Report",
                    data=csv_bytes,
                    file_name=(
                        f"payroll_report_{int(rep_year)}_"
                        f"{int(rep_month):02d}.csv"
                    ),
                    mime="text/csv",
                )
            else:
                st.info("No payroll rows for the selected period.")
        else:
            st.error(report_result.get("message", "Failed to load report."))
