import os
import requests
from dotenv import load_dotenv

load_dotenv()

BASE_URL = os.getenv("N8N_BASE_URL", "http://localhost:5678/webhook").rstrip("/")
AI_ATTENDANCE_WEBHOOK_URL = os.getenv(
    "N8N_AI_ATTENDANCE_WEBHOOK_URL",
    "http://localhost:5678/webhook/ai/attendance",
).strip()
TIMEOUT = 30


def _parse_json_response(response):
    text = (response.text or "").strip()
    if not text:
        return {
            "success": False,
            "message": (
                f"n8n returned an empty response (HTTP {response.status_code}). "
                "Verify the workflow is Published, not listening on a Test URL, and reaches 'Respond to Webhook'."
            ),
        }

    try:
        result = response.json()
    except ValueError:
        return {
            "success": False,
            "message": f"Invalid JSON response from n8n (HTTP {response.status_code}): {text[:200]}",
        }

    if isinstance(result, list) and len(result) == 1:
        result = result[0]

    if isinstance(result, dict) and "success" in result:
        return result

    if not response.ok:
        message = (
            result.get("message", f"Request failed with HTTP {response.status_code}.")
            if isinstance(result, dict)
            else f"Request failed with HTTP {response.status_code}."
        )
        return {"success": False, "message": message}

    return {
        "success": True,
        "message": "Request processed successfully.",
        "data": result,
    }


def _send_request(method, endpoint, url=None, **kwargs):
    clean_endpoint = endpoint.lstrip("/")
    target_url = url or f"{BASE_URL}/{clean_endpoint}"
    try:
        response = requests.request(
            method.upper(),
            target_url,
            timeout=TIMEOUT,
            **kwargs,
        )
    except requests.exceptions.Timeout:
        return {"success": False, "message": "Request timed out. Please try again."}
    except requests.exceptions.ConnectionError:
        return {
            "success": False,
            "message": "Cannot connect to n8n. Check if n8n is running.",
        }
    except requests.exceptions.RequestException as exc:
        return {"success": False, "message": f"Request failed: {exc}"}

    return _parse_json_response(response)


def check_in_employee(employee_id, attendance_date=None, check_in_at=None, notes=None):
    payload = {"employee_id": int(employee_id)}
    if attendance_date:
        payload["attendance_date"] = str(attendance_date).strip()
    if check_in_at:
        payload["check_in_at"] = str(check_in_at).strip()
    if notes and str(notes).strip():
        payload["notes"] = str(notes).strip()
    return _send_request("POST", "attendance/check-in", json=payload)


def check_out_employee(
    employee_id, attendance_date=None, check_out_at=None, notes=None
):
    payload = {"employee_id": int(employee_id)}
    if attendance_date:
        payload["attendance_date"] = str(attendance_date).strip()
    if check_out_at:
        payload["check_out_at"] = str(check_out_at).strip()
    if notes and str(notes).strip():
        payload["notes"] = str(notes).strip()
    return _send_request("PUT", "attendance/check-out", json=payload)


def mark_absent(employee_id, attendance_date=None, status="absent", notes=None):
    payload = {
        "employee_id": int(employee_id),
        "status": str(status).strip().lower() if status else "absent",
    }
    if attendance_date:
        payload["attendance_date"] = str(attendance_date).strip()
    if notes and str(notes).strip():
        payload["notes"] = str(notes).strip()
    return _send_request("POST", "attendance/absent", json=payload)


def get_monthly_attendance_report(year=None, month=None, employee_id=None, status=None):
    params = {}
    if year:
        params["year"] = int(year)
    if month:
        params["month"] = int(month)
    if employee_id:
        params["employee_id"] = int(employee_id)
    if status and str(status).strip().lower() != "all":
        params["status"] = str(status).strip().lower()
    return _send_request("GET", "attendance/report", params=params)


def ask_attendance_assistant(prompt):
    return _send_request(
        "POST",
        "ai/attendance",
        url=AI_ATTENDANCE_WEBHOOK_URL,
        json={"prompt": str(prompt).strip()},
    )
