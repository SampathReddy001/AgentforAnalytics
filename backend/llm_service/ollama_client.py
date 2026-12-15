
import httpx

from .config import (
    OLLAMA_BASE_URL,
    OLLAMA_MODEL,
    OLLAMA_TIMEOUT,
    OLLAMA_TEMPERATURE,
    OLLAMA_CONTEXT_LENGTH
)


def check_ollama_connection():

    try:
        response = httpx.get(
            f"{OLLAMA_BASE_URL}/api/tags",
            timeout=10
        )

        response.raise_for_status()

        models = response.json().get("models", [])

        available_models = [
            model["name"] for model in models
        ]

        return {
            "connected": True,
            "configured_model": OLLAMA_MODEL,
            "model_available": (
                OLLAMA_MODEL in available_models
            ),
            "available_models": available_models
        }

    except httpx.HTTPError as error:

        return {
            "connected": False,
            "configured_model": OLLAMA_MODEL,
            "model_available": False,
            "error": str(error)
        }


def chat(messages, response_format=None):

    payload = {
        "model": OLLAMA_MODEL,
        "messages": messages,
        "stream": False,
        "options": {
            "temperature": OLLAMA_TEMPERATURE,
            "num_ctx": OLLAMA_CONTEXT_LENGTH,
            "num_predict": 1024
        }
    }

    if response_format is not None:
        payload["format"] = response_format

    response = httpx.post(
        f"{OLLAMA_BASE_URL}/api/chat",
        json=payload,
        timeout=OLLAMA_TIMEOUT
    )

    response.raise_for_status()

    result = response.json()

    return result["message"]["content"]


if __name__ == "__main__":
    print(check_ollama_connection())
