import requests

from .client import auth_headers, v2_url


def embed(texts: str | list[str], model: str = "Qwen/Qwen3-Embedding-8B", **kwargs) -> dict:
    resp = requests.post(
        v2_url("embeddings"),
        headers=auth_headers(),
        json={"model": model, "input": texts, **kwargs},
        timeout=60,
    )
    resp.raise_for_status()
    return resp.json()
