from pathlib import Path
import sys

import streamlit as st
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from ui_theme import apply_coral_theme, render_sidebar, render_topbar
from services.employee_service import (
    get_all_employees,
    create_employee,
    update_employee,
    delete_employee,
    ask_ai_assistant,
)

apply_coral_theme(
    page_title="Employee Management",
    page_icon="👥",
)
render_sidebar("Employees")

render_topbar(
    title="Employee Management",
    subtitle="Manage employee profiles, compensation, and natural-language HR commands",
    badge="HRMS Workspace",
)


# ==================================================
# SESSION STATE & MODE SELECTION
# ==================================================

if "employee_mode" not in st.session_state:
    st.session_state.employee_mode = "Manual CRUD"

if "ai_chat_history" not in st.session_state:
    st.session_state.ai_chat_history = []

if "pending_ai_prompt" not in st.session_state:
    st.session_state.pending_ai_prompt = None

if "employees_cache" not in st.session_state:
    st.session_state.employees_cache = None


def load_employees_safe(force_refresh: bool = False):
    if st.session_state.employees_cache is None or force_refresh:
        st.session_state.employees_cache = get_all_employees()
    return st.session_state.employees_cache or []


mode = (
    st.segmented_control(
        "Workspace Mode",
        options=["Manual CRUD", "AI Assistant"],
        key="employee_mode",
        label_visibility="collapsed",
    )
    or "Manual CRUD"
)


# ==================================================
# KPI SUMMARY STRIP
# ==================================================

try:
    summary_employees = load_employees_safe(force_refresh=False)
    total_emp = len(summary_employees)
    departments = sorted(
        {
            str(e.get("department")).strip()
            for e in summary_employees
            if e.get("department")
        }
    )
    salaries = [
        float(e.get("salary") or 0)
        for e in summary_employees
        if e.get("salary") is not None
    ]
    total_payroll = sum(salaries)
    avg_salary = (total_payroll / total_emp) if total_emp > 0 else 0.0

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Total Employees", total_emp)
    k2.metric("Departments", len(departments))
    k3.metric("Average Salary", f"{avg_salary:,.0f}")
    k4.metric("Total Base Payroll", f"{total_payroll:,.0f}")
except Exception:
    st.caption("Connect n8n to view live employee KPIs.")

st.markdown("")


# ==================================================
# MANUAL CRUD MODE
# ==================================================

if mode == "Manual CRUD":

    tab1, tab2, tab3, tab4 = st.tabs(
        [
            "📋 View Employees",
            "➕ Add Employee",
            "✏️ Update Employee",
            "🗑️ Delete Employee",
        ]
    )

    # ----------------------------------------------
    # VIEW EMPLOYEES
    # ----------------------------------------------

    with tab1:
        top_left, top_right = st.columns([3, 1])
        with top_left:
            st.subheader("Employee Directory")
        with top_right:
            refresh_clicked = st.button(
                "🔄 Refresh Directory", use_container_width=True
            )

        try:
            employees = load_employees_safe(force_refresh=refresh_clicked)

            if employees:
                df = pd.DataFrame(employees)

                f_col1, f_col2 = st.columns([2, 1])
                with f_col1:
                    search_query = (
                        st.text_input(
                            "Search by Name, Email, or Designation",
                            placeholder="Type name, email, or role...",
                        )
                        .strip()
                        .lower()
                    )

                dept_list = ["All Departments"]
                if "department" in df.columns:
                    dept_list += sorted(
                        {
                            str(x)
                            for x in df["department"].dropna().unique()
                            if str(x).strip()
                        }
                    )

                with f_col2:
                    selected_dept = st.selectbox("Filter Department", dept_list)

                filtered_df = df.copy()
                if (
                    selected_dept != "All Departments"
                    and "department" in filtered_df.columns
                ):
                    filtered_df = filtered_df[
                        filtered_df["department"].astype(str) == selected_dept
                    ]

                if search_query:
                    searchable_cols = [
                        c
                        for c in [
                            "first_name",
                            "last_name",
                            "email",
                            "designation",
                            "department",
                        ]
                        if c in filtered_df.columns
                    ]
                    if searchable_cols:
                        mask = pd.Series(False, index=filtered_df.index)
                        for col in searchable_cols:
                            mask = mask | filtered_df[col].fillna("").astype(
                                str
                            ).str.lower().str.contains(search_query, regex=False)
                        filtered_df = filtered_df[mask]

                st.caption(f"Showing {len(filtered_df)} of {len(df)} employees")

                col_cfg = {}
                if "id" in filtered_df.columns:
                    col_cfg["id"] = st.column_config.NumberColumn("ID", format="%d")
                if "first_name" in filtered_df.columns:
                    col_cfg["first_name"] = st.column_config.TextColumn("First Name")
                if "last_name" in filtered_df.columns:
                    col_cfg["last_name"] = st.column_config.TextColumn("Last Name")
                if "email" in filtered_df.columns:
                    col_cfg["email"] = st.column_config.TextColumn("Email")
                if "department" in filtered_df.columns:
                    col_cfg["department"] = st.column_config.TextColumn("Department")
                if "designation" in filtered_df.columns:
                    col_cfg["designation"] = st.column_config.TextColumn("Designation")
                if "salary" in filtered_df.columns:
                    col_cfg["salary"] = st.column_config.NumberColumn(
                        "Salary", format="%.2f"
                    )

                st.dataframe(
                    filtered_df,
                    use_container_width=True,
                    hide_index=True,
                    column_config=col_cfg,
                )
            else:
                st.info(
                    "No employees found. Use the **Add Employee** tab to create one."
                )

        except Exception as e:
            st.error(str(e))

    # ----------------------------------------------
    # ADD EMPLOYEE
    # ----------------------------------------------

    with tab2:
        st.subheader("Register New Employee")
        st.caption("Fields marked with * are required.")

        with st.form("employee_form", clear_on_submit=False):
            c1, c2 = st.columns(2)
            with c1:
                first_name = st.text_input("First Name *", placeholder="e.g., Bilal")
                email = st.text_input("Email *", placeholder="e.g., bilal@company.com")
                designation = st.text_input(
                    "Designation", placeholder="e.g., Software Engineer"
                )
            with c2:
                last_name = st.text_input("Last Name *", placeholder="e.g., Ahmed")
                department = st.text_input(
                    "Department", placeholder="e.g., Engineering"
                )
                salary = st.number_input(
                    "Base Salary", min_value=0.0, step=1000.0, format="%.2f"
                )

            submitted = st.form_submit_button(
                "Create Employee", type="primary", use_container_width=True
            )

            if submitted:
                employee_data = {
                    "first_name": first_name.strip(),
                    "last_name": last_name.strip(),
                    "email": email.strip(),
                    "department": department.strip(),
                    "designation": designation.strip(),
                    "salary": salary,
                }

                if not all(
                    [
                        employee_data["first_name"],
                        employee_data["last_name"],
                        employee_data["email"],
                    ]
                ):
                    st.error("First name, last name, and email are required.")
                else:
                    try:
                        result = create_employee(employee_data)
                        st.session_state.employees_cache = None

                        if isinstance(result, dict):
                            st.success(
                                f"Employee **{result.get('first_name', first_name)} "
                                f"{result.get('last_name', last_name)}** "
                                f"(ID: `{result.get('id', 'N/A')}`) created successfully."
                            )
                        else:
                            st.success("Employee created successfully.")

                    except Exception as e:
                        st.error(str(e))

    # ----------------------------------------------
    # UPDATE EMPLOYEE
    # ----------------------------------------------

    with tab3:
        st.subheader("Update Employee Profile")

        try:
            employees = load_employees_safe(force_refresh=False)

            if employees:
                employee_options = {
                    f"#{emp['id']} — {emp['first_name']} {emp['last_name']} ({emp.get('department') or 'No Dept'})": emp
                    for emp in employees
                }

                selected = st.selectbox(
                    "Select Employee to Update", list(employee_options.keys())
                )
                employee = employee_options[selected]

                with st.form("update_employee_form"):
                    c1, c2 = st.columns(2)
                    with c1:
                        first_name = st.text_input(
                            "First Name", value=employee["first_name"]
                        )
                        email = st.text_input("Email", value=employee["email"])
                        designation = st.text_input(
                            "Designation", value=employee.get("designation") or ""
                        )
                    with c2:
                        last_name = st.text_input(
                            "Last Name", value=employee["last_name"]
                        )
                        department = st.text_input(
                            "Department", value=employee.get("department") or ""
                        )
                        salary = st.number_input(
                            "Base Salary",
                            min_value=0.0,
                            value=float(employee.get("salary") or 0),
                            step=1000.0,
                            format="%.2f",
                        )

                    submitted = st.form_submit_button(
                        "Save Changes", type="primary", use_container_width=True
                    )

                    if submitted:
                        employee_data = {
                            "id": employee["id"],
                            "first_name": first_name.strip(),
                            "last_name": last_name.strip(),
                            "email": email.strip(),
                            "department": department.strip(),
                            "designation": designation.strip(),
                            "salary": salary,
                        }

                        try:
                            result = update_employee(employee_data)
                            st.session_state.employees_cache = None

                            if isinstance(result, dict):
                                st.success(
                                    f"Employee **#{result.get('id', employee['id'])}** "
                                    f"({result.get('first_name', first_name)} "
                                    f"{result.get('last_name', last_name)}) updated successfully."
                                )
                            else:
                                st.success(
                                    f"Employee **#{employee['id']}** updated successfully."
                                )

                        except Exception as e:
                            st.error(str(e))
            else:
                st.info("No employees available to update.")

        except Exception as e:
            st.error(str(e))

    # ----------------------------------------------
    # DELETE EMPLOYEE
    # ----------------------------------------------

    with tab4:
        st.subheader("Remove Employee Record")

        try:
            employees = load_employees_safe(force_refresh=False)

            if employees:
                employee_options = {
                    f"#{emp['id']} — {emp['first_name']} {emp['last_name']} ({emp.get('email', '')})": emp
                    for emp in employees
                }

                selected = st.selectbox(
                    "Select Employee to Remove",
                    list(employee_options.keys()),
                    key="delete_employee",
                )
                employee = employee_options[selected]

                with st.container(border=True):
                    st.warning(
                        f"You are about to permanently delete "
                        f"**{employee['first_name']} {employee['last_name']}** "
                        f"(ID: `{employee['id']}`). This action cannot be undone."
                    )
                    confirm = st.checkbox(
                        "I confirm that I want to delete this employee record."
                    )

                    if st.button(
                        "🗑️ Delete Employee",
                        type="primary",
                        disabled=not confirm,
                    ):
                        try:
                            result = delete_employee(employee["id"])
                            st.session_state.employees_cache = None

                            if result is not None:
                                st.success(
                                    f"Employee **#{employee['id']}** "
                                    f"({employee['first_name']} {employee['last_name']}) "
                                    f"deleted successfully."
                                )
                            else:
                                st.error("Employee could not be deleted.")

                        except Exception as e:
                            st.error(str(e))
            else:
                st.info("No employees available to delete.")

        except Exception as e:
            st.error(str(e))


# ==================================================
# AI ASSISTANT MODE
# ==================================================

elif mode == "AI Assistant":

    st.subheader("AI Employee Assistant")
    st.caption("Send natural-language commands to manage employee records via n8n.")

    sample_prompts = [
        "Show all employees",
        "Add employee Ali Khan in Engineering as Backend Developer with salary 95000",
        "Update employee 1 salary to 100000",
    ]

    p_cols = st.columns(len(sample_prompts))
    for idx, sample in enumerate(sample_prompts):
        if p_cols[idx].button(
            sample, key=f"emp_ai_sample_{idx}", use_container_width=True
        ):
            st.session_state.pending_ai_prompt = sample

    st.markdown("")

    for chat in st.session_state.ai_chat_history:
        with st.chat_message("user"):
            st.write(chat["prompt"])

        with st.chat_message("assistant"):
            if chat["success"]:
                st.success(chat["message"])
                if isinstance(chat["data"], list) and chat["data"]:
                    st.dataframe(
                        pd.DataFrame(chat["data"]),
                        use_container_width=True,
                        hide_index=True,
                    )
            else:
                st.error(chat["message"])

    typed_prompt = st.chat_input("Ask your HR assistant to manage employees...")
    prompt = typed_prompt or st.session_state.pending_ai_prompt

    if prompt:
        st.session_state.pending_ai_prompt = None

        with st.chat_message("user"):
            st.write(prompt)

        with st.chat_message("assistant"):
            try:
                with st.spinner("Processing your request..."):
                    result = ask_ai_assistant(prompt)

                if isinstance(result, dict):
                    success = result.get("success", True)
                    message = result.get("message", "Request processed successfully.")
                    data = result.get("data")
                else:
                    success = True
                    message = "Request processed successfully."
                    data = result

                if success:
                    st.success(message)
                    st.session_state.employees_cache = None

                    if isinstance(data, list) and data:
                        st.dataframe(
                            pd.DataFrame(data),
                            use_container_width=True,
                            hide_index=True,
                        )
                    elif isinstance(data, list):
                        st.info("No employees found.")
                else:
                    st.error(message)

                st.session_state.ai_chat_history.append(
                    {
                        "prompt": prompt,
                        "success": success,
                        "message": message,
                        "data": data,
                    }
                )

            except Exception as e:
                st.error(str(e))
                st.session_state.ai_chat_history.append(
                    {
                        "prompt": prompt,
                        "success": False,
                        "message": str(e),
                        "data": None,
                    }
                )

    if st.session_state.ai_chat_history:
        if st.button("🧹 Clear Chat History"):
            st.session_state.ai_chat_history = []
            st.rerun()
