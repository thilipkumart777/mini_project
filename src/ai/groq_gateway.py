import os
from groq import Groq
from src.settings import (
    get_groq_api_key,
    PRIMARY_GROQ_MODEL,
    FALLBACK_GROQ_MODEL,
    PROMPTS_DIR,
)


def read_prompt_file(filename: str) -> str:
    path = os.path.join(PROMPTS_DIR, filename)
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def run_groq_completion(user_prompt: str, temperature: float = 0.15, max_tokens: int = 320) -> str:
    api_key = get_groq_api_key()
    if not api_key:
        raise RuntimeError(
            "GROQ_API_KEY is missing. Add it to .streamlit/secrets.toml or .env before running AI features."
        )

    client = Groq(api_key=api_key)
    messages = [
        {
            "role": "system",
            "content": "You follow instructions strictly and never invent facts outside provided property rows.",
        },
        {"role": "user", "content": user_prompt},
    ]

    try:
        resp = client.chat.completions.create(
            model=PRIMARY_GROQ_MODEL,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
        )
    except Exception:
        resp = client.chat.completions.create(
            model=FALLBACK_GROQ_MODEL,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
        )

    text = resp.choices[0].message.content
    if not text or not text.strip():
        raise ValueError("Groq API returned an empty response.")
    return text.strip()
