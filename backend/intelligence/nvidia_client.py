# backend/intelligence/nvidia_client.py
# NVIDIA NIM API is accessed via OpenAI-compatible SDK
# Base URL: https://integrate.api.nvidia.com/v1

import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

NVIDIA_API_KEY = os.getenv("NVIDIA_API_KEY")
NVIDIA_BASE_URL = "https://integrate.api.nvidia.com/v1"

# Primary model — best reasoning for financial analysis
PRIMARY_MODEL = "meta/llama-3.1-405b-instruct"
# Fallback model (faster, cheaper)
FALLBACK_MODEL = "meta/llama-3.1-70b-instruct"


def get_nvidia_client() -> OpenAI:
    """Returns OpenAI client pointed at NVIDIA NIM endpoint."""
    return OpenAI(
        api_key=NVIDIA_API_KEY,
        base_url=NVIDIA_BASE_URL
    )


def nvidia_complete(
    system_prompt: str,
    user_prompt: str,
    model: str = PRIMARY_MODEL,
    temperature: float = 0.1,
    max_tokens: int = 2048,
    response_format: str = "text"  # "text" or "json"
) -> str:
    """
    Core completion wrapper for NVIDIA NIM API.
    Uses OpenAI-compatible interface.
    """
    client = get_nvidia_client()

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt}
    ]

    kwargs = {
        "model": model,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
        "stream": False
    }

    if response_format == "json":
        kwargs["response_format"] = {"type": "json_object"}

    try:
        response = client.chat.completions.create(**kwargs)
        return response.choices[0].message.content
    except Exception as e:
        if model == PRIMARY_MODEL:
            # Auto-fallback to smaller model
            print(f"Primary model failed ({e}), falling back to {FALLBACK_MODEL}")
            kwargs["model"] = FALLBACK_MODEL
            try:
                response = client.chat.completions.create(**kwargs)
                return response.choices[0].message.content
            except Exception as fallback_e:
                raise RuntimeError(f"Both primary and fallback models failed: {fallback_e}")
        raise
