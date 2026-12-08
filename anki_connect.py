import requests
import time
from config import config


_request_id = 0


def call(method: str, **params) -> dict:
    """
    Call the Anki-Connect API with a method and associated parameters.
    If the call succeeds, return the result.
    """
    global _request_id
    _request_id += 1
    body = {
        "jsonrpc": "2.0",
        "id": _request_id,
        "method": method,
        "params": params,
    }
    
    host = config["anki_connect"]["host"]
    port = config["anki_connect"]["port"]
    response_obj = requests.post(
        f"http://{host}:{port}/api/v1", json=body,
    ).json()
    if response_obj["id"] != _request_id:
        raise RuntimeError(f"Unexpected response ID: {response_obj["id"]}")
    if "error" in response_obj:
        raise RuntimeError(response_obj["error"])

    return response_obj["result"]


def wait_for_operation(handle: dict, timeout=300) -> dict:
    """Poll an operation until it succeeds or fails"""
    deadline = time.monotonic() + timeout
    sleep_time = 0.25
    while True:
        operation = call("operations.get", operationId=handle["operationId"])
        if operation["state"] == "succeeded":
            return operation["result"]
        if operation["state"] in ("failed", "cancelled"):
            raise RuntimeError(operation["error"])
        if time.monotonic() >= deadline:
            raise TimeoutError("Operation is still pending; retain the handle")
        time.sleep(sleep_time)
        sleep_time = min(sleep_time * 1.5, 2)
