from typing import Any, Dict, Optional
import requests
from dotenv import load_dotenv

load_dotenv()


class PayrollService:
    """Service client for HRMS Module 4 (Payroll Management) n8n webhooks."""

    def __init__(
        self, base_url: str = "http://localhost:5678/webhook", timeout: int = 30
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def _post(self, path: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        url = f"{self.base_url}/{path.lstrip('/')}"
        try:
            response = requests.post(url, json=payload, timeout=self.timeout)
            response.raise_for_status()
            body = response.json()

            if isinstance(body, list) and len(body) > 0 and isinstance(body[0], dict):
                return body[0]
            if isinstance(body, dict):
                return body
            return {"success": True, "message": "Request completed.", "data": body}
        except requests.exceptions.RequestException as exc:
            return {
                "success": False,
                "message": f"Payroll webhook error: {exc}",
                "data": None,
            }
        except ValueError:
            return {
                "success": False,
                "message": "Invalid JSON response from Payroll webhook.",
                "data": None,
            }

    def ask_ai(
        self,
        message: str,
        action: Optional[str] = None,
        params: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Workflow 6: HRMS AI Payroll Assistant (/webhook/payroll/ai)."""
        payload: Dict[str, Any] = {"message": message}
        if action:
            payload["action"] = action
        if params:
            payload["params"] = params
        return self._post("payroll/ai", payload)

    def upsert_salary_structure(
        self,
        employee_id: int,
        basic_salary: float,
        house_rent_allowance: float = 0.0,
        medical_allowance: float = 0.0,
        transport_allowance: float = 0.0,
        other_allowances: float = 0.0,
        provident_fund_deduction: float = 0.0,
        other_deductions: float = 0.0,
        tax_rate_percent: float = 0.0,
        effective_from: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Workflow 1: Salary Structure Setup (/webhook/payroll/salary-structure)."""
        payload: Dict[str, Any] = {
            "employee_id": int(employee_id),
            "basic_salary": float(basic_salary),
            "house_rent_allowance": float(house_rent_allowance),
            "medical_allowance": float(medical_allowance),
            "transport_allowance": float(transport_allowance),
            "other_allowances": float(other_allowances),
            "provident_fund_deduction": float(provident_fund_deduction),
            "other_deductions": float(other_deductions),
            "tax_rate_percent": float(tax_rate_percent),
        }
        if effective_from:
            payload["effective_from"] = effective_from
        return self._post("payroll/salary-structure", payload)

    def process_monthly_payroll(
        self,
        pay_year: int,
        pay_month: int,
        employee_id: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Workflow 2: Monthly Salary Processing (/webhook/payroll/process)."""
        payload: Dict[str, Any] = {
            "pay_year": int(pay_year),
            "pay_month": int(pay_month),
        }
        if employee_id is not None:
            payload["employee_id"] = int(employee_id)
        return self._post("payroll/process", payload)

    def adjust_payroll(
        self,
        employee_id: int,
        pay_year: int,
        pay_month: int,
        bonus_delta: float = 0.0,
        extra_allowance_delta: float = 0.0,
        other_deductions_delta: float = 0.0,
        notes: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Workflow 3: Allowances & Deductions Adjustment (/webhook/payroll/adjust)."""
        payload: Dict[str, Any] = {
            "employee_id": int(employee_id),
            "pay_year": int(pay_year),
            "pay_month": int(pay_month),
            "bonus_delta": float(bonus_delta),
            "extra_allowance_delta": float(extra_allowance_delta),
            "other_deductions_delta": float(other_deductions_delta),
        }
        if notes:
            payload["notes"] = notes
        return self._post("payroll/adjust", payload)

    def get_payslip(
        self, employee_id: int, pay_year: int, pay_month: int
    ) -> Dict[str, Any]:
        """Workflow 4: Payslip Generation (/webhook/payroll/payslip)."""
        return self._post(
            "payroll/payslip",
            {
                "employee_id": int(employee_id),
                "pay_year": int(pay_year),
                "pay_month": int(pay_month),
            },
        )

    def get_monthly_report(
        self,
        pay_year: int,
        pay_month: int,
        payment_status: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Workflow 5: Monthly Payroll Report (/webhook/payroll/report)."""
        payload: Dict[str, Any] = {
            "pay_year": int(pay_year),
            "pay_month": int(pay_month),
        }
        if payment_status:
            payload["payment_status"] = payment_status
        return self._post("payroll/report", payload)
