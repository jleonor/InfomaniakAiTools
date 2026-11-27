import requests

from .client import auth_headers, v2_url


def chat(messages: list[dict], model: str = "qwen3", **kwargs) -> dict:
    resp = requests.post(
        v2_url("chat/completions"),
        headers=auth_headers(),
        json={"model": model, "messages": messages, **kwargs},
        timeout=60,
    )
    resp.raise_for_status()
    return resp.json()
