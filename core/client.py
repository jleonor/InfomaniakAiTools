import os

BASE_URL = os.environ.get("INFOMANIAK_BASE_URL", "https://api.infomaniak.com")


def product_id() -> str:
    return os.environ["INFOMANIAK_PRODUCT_ID"]


def auth_headers() -> dict:
    return {"Authorization": f"Bearer {os.environ['INFOMANIAK_API_TOKEN']}"}


def v2_url(path: str) -> str:
    """Current OpenAI-compliant routes (chat/completions, embeddings, models)."""
    return f"{BASE_URL}/2/ai/{product_id()}/openai/v1/{path}"


def v1_url(path: str) -> str:
    """Routes not yet migrated to v2, e.g. audio/transcriptions."""
    return f"{BASE_URL}/1/ai/{product_id()}/openai/{path}"


def results_url(batch_id: str, suffix: str = "") -> str:
    return f"{BASE_URL}/1/ai/{product_id()}/results/{batch_id}{suffix}"
