
import os
import math
import httpx
import os
import math
from dotenv import load_dotenv
import time

load_dotenv()
MODEL_NAME = "voyage-4-lite"
OUTPUT_DIMENSION = 512

VOYAGE_API_URL = "https://api.voyageai.com/v1/embeddings"


def generate_embedding(
    text: str,
    input_type: str | None = None,
) -> list[float]:

    api_key = os.getenv("VOYAGE_API_KEY")

    if not api_key:
        raise RuntimeError("VOYAGE_API_KEY is not configured")

    if not text or not text.strip():
        raise ValueError("Embedding input cannot be empty")

    payload = {
        "input": [text],
        "model": MODEL_NAME,
        "input_type": input_type,
        "output_dimension": OUTPUT_DIMENSION,
        "output_dtype": "float",
    }

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    try:

        time.sleep(22)
        
        response = httpx.post(
            VOYAGE_API_URL,
            headers=headers,
            json=payload,
            timeout=60.0,
        )

        response.raise_for_status()

        data = response.json()
        embedding = data["data"][0]["embedding"]

        # Normalize so dot product gives cosine similarity.
        magnitude = math.sqrt(
            sum(value * value for value in embedding)
        )

        if magnitude == 0:
            raise ValueError("Received a zero embedding vector")

        return [
            float(value / magnitude)
            for value in embedding
        ]

    except httpx.HTTPStatusError as exc:
        raise RuntimeError(
            f"Voyage API error: {exc.response.status_code} "
            f"- {exc.response.text}"
        ) from exc

    except httpx.RequestError as exc:
        raise RuntimeError(
            f"Could not connect to Voyage API: {exc}"
        ) from exc


def generate_document_embedding(text: str) -> list[float]:
    return generate_embedding(text, input_type="document")


def generate_query_embedding(text: str) -> list[float]:
    return generate_embedding(text, input_type="query")
