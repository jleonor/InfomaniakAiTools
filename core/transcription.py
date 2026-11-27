import time

import requests

from .client import auth_headers, results_url, v1_url


def submit(file_path: str, model: str = "whisper", **kwargs) -> str:
    """Submit an audio file for transcription. Returns the batch_id (this endpoint is async)."""
    with open(file_path, "rb") as f:
        resp = requests.post(
            v1_url("audio/transcriptions"),
            headers=auth_headers(),
            files={"file": f},
            data={"model": model, **kwargs},
            timeout=120,
        )
    resp.raise_for_status()
    return resp.json()["batch_id"]


def poll_result(batch_id: str, interval: float = 3.0, timeout: float = 300.0) -> dict:
    # Exact status field/values aren't documented publicly — first real call may need
    # this adjusted once we see the actual response shape.
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        resp = requests.get(results_url(batch_id), headers=auth_headers(), timeout=30)
        resp.raise_for_status()
        body = resp.json()
        status = body.get("status")
        if status in ("ok", "success", "done", "completed"):
            return body
        if status in ("failed", "error"):
            raise RuntimeError(f"Transcription batch {batch_id} failed: {body}")
        time.sleep(interval)
    raise TimeoutError(f"Transcription batch {batch_id} did not complete within {timeout}s")


def transcribe(file_path: str, model: str = "whisper", interval: float = 3.0, timeout: float = 300.0, **kwargs) -> dict:
    batch_id = submit(file_path, model=model, **kwargs)
    return poll_result(batch_id, interval=interval, timeout=timeout)
