import os
import requests
from dotenv import load_dotenv

load_dotenv()

BASE_URL = os.getenv("N8N_BASE_URL", "http://localhost:5678/webhook").rstrip("/")
TIMEOUT = 30


def _send_request(method, endpoint, **kwargs):
    clean_endpoint = endpoint.lstrip("/")
    try:
        response = requests.request(
            method.upper(),
            f"{BASE_URL}/{clean_endpoint}",
            timeout=TIMEOUT,
            **kwargs,
        )
        result = response.json()
    except requests.exceptions.Timeout:
        return {"success": False, "message": "Request timed out. Please try again."}
    except requests.exceptions.ConnectionError:
        return {
            "success": False,
            "message": "Cannot connect to n8n. Check if n8n is running.",
        }
    except requests.exceptions.RequestException as exc:
        return {"success": False, "message": f"Request failed: {exc}"}
    except ValueError:
        return {"success": False, "message": "Invalid response received from n8n."}

    if isinstance(result, list) and len(result) == 1:
        result = result[0]

    if isinstance(result, dict) and "success" in result:
        return result

    if not response.ok:
        message = (
            result.get("message", "Request failed.")
            if isinstance(result, dict)
            else "Request failed."
        )
        return {"success": False, "message": message}

    return {
        "success": True,
        "message": "Request processed successfully.",
        "data": result,
    }


def apply_leave(employee_id, leave_type, start_date, end_date, reason):
    return _send_request(
        "POST",
        "leaves/apply",
        json={
            "employee_id": int(employee_id),
            "leave_type": str(leave_type).strip().lower(),
            "start_date": str(start_date),
            "end_date": str(end_date),
            "reason": str(reason).strip(),
        },
    )


def approve_leave(leave_id, reviewed_by="HR Admin"):
    return _send_request(
        "PUT",
        "leaves/approve",
        json={
            "leave_id": int(leave_id),
            "reviewed_by": (str(reviewed_by).strip() if reviewed_by else "HR Admin"),
        },
    )


def reject_leave(leave_id, reviewed_by="HR Admin", reason=None):
    payload = {
        "leave_id": int(leave_id),
        "reviewed_by": (str(reviewed_by).strip() if reviewed_by else "HR Admin"),
    }
    if reason and str(reason).strip():
        payload["reason"] = str(reason).strip()
    return _send_request(
        "PUT",
        "leaves/reject",
        json=payload,
    )


def get_leave_balances(employee_id=None, year=None, leave_type=None):
    params = {}
    if employee_id:
        params["employee_id"] = int(employee_id)
    if year:
        params["year"] = int(year)
    if leave_type and str(leave_type).strip().lower() != "all":
        params["leave_type"] = str(leave_type).strip().lower()
    return _send_request("GET", "leaves/balances", params=params)


def get_leave_history(employee_id=None, status=None, leave_type=None):
    params = {}
    if employee_id:
        params["employee_id"] = int(employee_id)
    if status and str(status).strip().lower() != "all":
        params["status"] = str(status).strip().lower()
    if leave_type and str(leave_type).strip().lower() != "all":
        params["leave_type"] = str(leave_type).strip().lower()
    return _send_request("GET", "leaves/history", params=params)


def ask_leave_assistant(prompt):
    return _send_request("POST", "ai/leave", json={"prompt": str(prompt).strip()})
