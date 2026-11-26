
import json
import time
import random

from google import genai
from google.genai import types
from google.genai.errors import APIError

from app.config import settings


def generate_analysis_json(prompt: str) -> dict:

    if not settings.gemini_api_key.strip():
        raise RuntimeError(
            "GEMINI_API_KEY is missing. "
            "Create a key at https://aistudio.google.com/apikey "
            "and add it to your project-root .env file."
        )

    client = genai.Client(
        api_key=settings.gemini_api_key.strip()
    )

    max_attempts = 4

    try:
        for attempt in range(max_attempts):

            try:
                print(
                    f"Calling Gemini API... "
                    f"Attempt {attempt + 1}/{max_attempts}"
                )

                response = client.models.generate_content(
                    model=settings.gemini_model,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json",
                        temperature=0.3,
                    ),
                )

                if not response.text:
                    raise RuntimeError(
                        "Gemini returned an empty response."
                    )

                try:
                    return json.loads(response.text)

                except json.JSONDecodeError as exc:
                    raise RuntimeError(
                        f"Gemini returned invalid JSON: {exc}"
                    ) from exc

            except APIError as exc:

                status = getattr(exc, "code", None)

                print(f"Gemini API error: {status} - {exc}")

                # Retry temporary server availability errors.
                if status in (500, 502, 503, 504):

                    if attempt < max_attempts - 1:

                        wait_time = (
                            2 ** (attempt + 1)
                            + random.uniform(0, 1)
                        )

                        print(
                            f"Gemini temporarily unavailable. "
                            f"Retrying in {wait_time:.1f} seconds..."
                        )

                        time.sleep(wait_time)
                        continue

                    raise RuntimeError(
                        "Gemini is temporarily unavailable after "
                        f"{max_attempts} attempts. Please try again later. "
                        f"Provider error: {exc}"
                    ) from exc

                # Do not retry authentication or other permanent errors.
                raise

        raise RuntimeError("Gemini request failed after all attempts.")

    finally:
        client.close()
