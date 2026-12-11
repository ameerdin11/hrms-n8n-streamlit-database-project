# Human Resource Management System (HRMS)

An end-to-end Human Resource Management System built with **Streamlit**, **n8n**, and **PostgreSQL**. It combines standard operational workflows with natural-language AI assistants across four core HR modules: **Employee**, **Leave**, **Attendance**, and **Payroll**.

---

## Key Features & Modules

### 1. Employee Management
- Full CRUD operations: create, view, search/filter, update, and delete employee records.
- Live directory summary metrics (total employees, departments, average and total base salary).
- **AI Employee Assistant** for natural-language employee management via n8n.

### 2. Leave Management
- Submit leave requests (such as `annual` and `casual` leaves) with date ranges and reasons.
- Approve or reject pending leave requests with reviewer details and rejection notes.
- Track leave balances and inspect full leave request history.
- **AI Leave Assistant** for applying, reviewing, and querying leave status and balances.

### 3. Attendance Management
- Record employee check-ins and check-outs (including late arrival tracking after `09:00` with a 15-minute grace period and working hours calculation).
- Log absences, half-days, and leave statuses.
- Generate monthly attendance reports with summary counts and working hours.
- **AI Attendance Assistant** for natural-language attendance actions and reporting.

### 4. Payroll Management (Workflows 1–6)
- **Workflow 1 — Salary Structure Setup:** Configure basic salary, allowances (`HRA`, medical, transport, other), deductions (`PF`, other), tax rate, and effective date.
- **Workflow 2 — Monthly Salary Processing:** Calculate gross pay, attendance/leave deductions, tax, and net pay for a given year and month.
- **Workflow 3 — Adjustments:** Apply bonus, extra allowance, or other deduction adjustments and recalculate payroll records.
- **Workflow 4 — Payslip Generation:** View an itemized payslip breakdown for an employee and pay period.
- **Workflow 5 — Monthly Payroll Report:** View monthly totals, filter by payment status, and export CSV reports.
- **Workflow 6 — AI Payroll Assistant:** Execute payroll commands and queries using natural language.

---

## Project Structure

```text
hrms-n8n-streamlit-database-project/
├── .gitignore
├── .env.example
├── README.md
├── frontend/
│   ├── .streamlit/
│   │   └── config.toml
│   ├── pages/
│   │   ├── attendance.py
│   │   ├── employee.py
│   │   ├── leave.py
│   │   └── payroll.py
│   ├── services/
│   │   ├── attendance_service.py
│   │   ├── employee_service.py
│   │   ├── leave_service.py
│   │   └── payroll_service.py
│   ├── app.py
│   ├── ui_theme.py
│   └── requirements.txt
└── n8n-workflows/
    ├── module_1/
    ├── module_2/
    ├── module_3/
    └── module_4/
```

---

## Prerequisites

- **Python 3.10+**
- **PostgreSQL** (with the HRMS database and tables created, e.g., `employees`, `employee_salaries`, `leave_balances`, `leave_requests`, `attendance_logs`, `payroll_records`)
- **n8n** (running locally, typically on `http://localhost:5678`, with workflows published/active)

---

## How to Run the Project

### Step 1: Set Up PostgreSQL Database
1. Start your PostgreSQL server and open pgAdmin or `psql`.
2. Ensure your database (for example `SEMI HRMS`) and required tables exist and are connected to your PostgreSQL credentials.

### Step 2: Start n8n & Import Workflows
1. Start **n8n** so it is accessible at `http://localhost:5678`.
2. Open n8n and import the workflow `.json` files from `n8n-workflows/`.
3. Attach your PostgreSQL credentials to the database nodes and **Publish / Activate** the workflows so production webhook endpoints (`http://localhost:5678/webhook/...`) respond properly.

### Step 3: Configure Environment Variables (Optional)
Copy `.env.example` to `.env` if you use custom environment variables:

```bash
cp .env.example .env
```

Default webhook URLs used by the app:
- Base Webhook URL: `http://localhost:5678/webhook`
- AI Attendance Webhook URL: `http://localhost:5678/webhook/ai/attendance`

### Step 4: Install Python Dependencies & Start Streamlit
1. Open a terminal and navigate to the `frontend` directory:

```bash
cd frontend
```

2. Create and activate a virtual environment (recommended):

```bash
# Windows (PowerShell)
python -m venv .venv
.venv\Scripts\Activate.ps1

# macOS / Linux
python3 -m venv .venv
source .venv/bin/activate
```

3. Install required packages:

```bash
pip install -r requirements.txt
```

4. Run the Streamlit application:

```bash
streamlit run app.py
```

5. Open the local URL shown in the terminal (usually `http://localhost:8501`) in your browser and verify the n8n Webhook Base URL in the sidebar.

---

## Contributing with a Pull Request

Create a feature branch, commit the changes, and open a pull request:

```bash
git checkout -b my-feature
git add .
git commit -m "Add HRMS application and workflows"
git push -u origin my-feature
```