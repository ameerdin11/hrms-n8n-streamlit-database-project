import requests
from dotenv import load_dotenv

load_dotenv()

BASE_URL = "http://localhost:5678/webhook"
TIMEOUT = 30


def _send_request(method, endpoint, **kwargs):
    url = f"{BASE_URL.rstrip('/')}/{endpoint.lstrip('/')}"

    try:
        response = requests.request(method, url, timeout=TIMEOUT, **kwargs)

    except requests.exceptions.Timeout:
        raise RuntimeError("Request timed out. Please try again.")

    except requests.exceptions.ConnectionError:
        raise RuntimeError("Cannot connect to n8n. Check if n8n is running.")

    except requests.exceptions.RequestException as e:
        raise RuntimeError(f"Request failed: {e}")

    try:
        result = response.json()
    except ValueError:
        raise RuntimeError("Invalid response received from n8n.")

    if not response.ok:
        if isinstance(result, dict):
            raise RuntimeError(result.get("message", "Request failed."))
        raise RuntimeError("Request failed.")

    return result


def _normalize_response(result):
    """
    Handle n8n responses returned as:
    - A normal dictionary
    - A single-item list containing a dictionary
    - A structured success/error response
    """

    while isinstance(result, list) and len(result) == 1:
        result = result[0]

    if isinstance(result, dict) and "success" in result:

        if not result["success"]:
            raise RuntimeError(result.get("message", "Operation failed."))

        return result.get("data")

    return result


def get_all_employees():
    result = _send_request("GET", "employees")
    employees = _normalize_response(result)

    if employees is None:
        return []

    if not isinstance(employees, list):
        raise RuntimeError("Invalid employee list received from n8n.")

    return employees


def create_employee(employee_data):
    result = _send_request("POST", "employees/create", json=employee_data)
    return _normalize_response(result)


def update_employee(employee_data):
    result = _send_request("PUT", "employees/update", json=employee_data)
    return _normalize_response(result)


def delete_employee(employee_id):
    result = _send_request("DELETE", "employees/delete", json={"id": employee_id})
    return _normalize_response(result)


def ask_ai_assistant(prompt):
    return _send_request("POST", "ai/employee", json={"prompt": prompt})
