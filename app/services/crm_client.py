import json

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from app.config import CRM_BASE_URL, CRM_TIMEOUT


def _make_session():
    """Session that retries GET requests on connection problems and 502/503/504.
    404 is NOT retried, because a missing customer will still be missing."""
    session = requests.Session()
    retry = Retry(
        total=3,
        backoff_factor=0.5,
        status_forcelist=(502, 503, 504),
        allowed_methods=frozenset(["GET"]),
        raise_on_status=False,
    )
    adapter = HTTPAdapter(max_retries=retry)
    session.mount("http://", adapter)
    session.mount("https://", adapter)
    return session


_session = _make_session()


def get_customer_details(customer_id):
    """Always returns a dict. Errors come back as {"error": "..."} so the model can explain them."""
    try:
        cid = int(customer_id)
    except (TypeError, ValueError):
        return {"error": f"'{customer_id}' is not a valid customer id. It must be a number."}

    try:
        resp = _session.get(f"{CRM_BASE_URL}/customers/{cid}", timeout=CRM_TIMEOUT)
    except requests.exceptions.RequestException:
        return {"error": "The CRM did not respond in time or is unavailable. Please try again later."}

    if resp.status_code == 404:
        return {"error": f"Customer {cid} was not found in the CRM."}
    if resp.status_code != 200:
        return {"error": f"The CRM returned an unexpected error (status {resp.status_code})."}

    try:
        return resp.json()
    except ValueError:
        return {"error": "The CRM returned an invalid response."}


TOOLS = [{
    "type": "function",
    "function": {
        "name": "get_customer_details",
        "description": "Look up a customer in the CRM by id. Returns name, plan, email and city.",
        "parameters": {
            "type": "object",
            "properties": {
                "customer_id": {"type": "integer", "description": "The numeric customer id, e.g. 3"}
            },
            "required": ["customer_id"],
        },
    },
}]

FUNCTIONS = {"get_customer_details": get_customer_details}


def execute_tool(name, raw_args):
    """Run a tool the model asked for. Never raises, and handles invented tool names."""
    func = FUNCTIONS.get(name)
    if func is None:
        return {"error": f"Unknown tool '{name}'. Available tools: {list(FUNCTIONS)}"}
    try:
        args = json.loads(raw_args) if raw_args else {}
    except json.JSONDecodeError:
        return {"error": "The tool arguments were not valid JSON."}
    try:
        return func(**args)
    except TypeError as e:
        return {"error": f"Bad arguments for '{name}': {e}"}