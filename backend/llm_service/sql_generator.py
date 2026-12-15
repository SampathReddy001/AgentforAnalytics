
import json
import time

from .config import OLLAMA_MODEL
from .ollama_client import chat
from .context_builder import build_context_text
from .prompts import SYSTEM_PROMPT
from .models import SQLGenerationResponse


def generate_sql(question: str):

    start_time = time.perf_counter()

    print("Building database context...", flush=True)

    database_context = build_context_text()

    print(
        "Context size:",
        len(database_context),
        "characters",
        flush=True
    )

    user_prompt = f"""
DATABASE CONTEXT:

{database_context}

USER QUESTION:

{json.dumps(question, ensure_ascii=False)}

Generate a response based on the database context,
semantic definitions, business rules, and verified
SQL examples.

Return only the required structured JSON response.
"""

    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        },
        {
            "role": "user",
            "content": user_prompt
        }
    ]

    print("Sending request to Ollama...", flush=True)
    print("Using model:", OLLAMA_MODEL, flush=True)

    raw_response = chat(
        messages=messages,
        response_format=(
            SQLGenerationResponse.model_json_schema()
        )
    )

    print("Response received from Ollama.", flush=True)

    print("\n--- RAW LLM RESPONSE ---", flush=True)
    print(raw_response, flush=True)
    print("------------------------\n", flush=True)

    result = SQLGenerationResponse.model_validate_json(
        raw_response
    )

    result.question = question

    elapsed_time = time.perf_counter() - start_time

    return {
        "model": OLLAMA_MODEL,
        "generation_time_seconds": round(
            elapsed_time, 2
        ),
        "result": result.model_dump()
    }


if __name__ == "__main__":

    question = input("Enter your analytics question: ")

    response = generate_sql(question)

    print(
        json.dumps(
            response,
            indent=2,
            ensure_ascii=False
        )
    )
