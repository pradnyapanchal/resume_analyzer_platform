# """
# llm_service.py
# ---------------
# A single, unified interface for calling either OpenAI's ChatGPT models or
# Llama, so the rest of the app (interview_generator.py, chatbot.py) never
# needs to know which provider is active — it just calls `generate_chat_completion()`.

# Providers supported:
#     - "openai": uses the official `openai` Python SDK. Requires OPENAI_API_KEY.
#     - "llama":  uses either
#           (a) a local Ollama server (default, no API key needed), or
#           (b) the Hugging Face Inference API (requires HUGGINGFACE_API_KEY)
#         controlled by settings.LLAMA_PROVIDER.

# If a call to the requested provider fails (e.g. missing/invalid key, or
# Ollama not running), we raise a clear, descriptive exception rather than
# silently returning bad data — the view layer turns this into a helpful
# error message for the frontend.
# """
# import requests
# from django.conf import settings
# from openai import OpenAI


# class LLMServiceError(Exception):
#     """Raised when an LLM provider call fails for any reason."""
#     pass


# def generate_chat_completion(messages: list[dict], provider: str | None = None, temperature: float = 0.7) -> str:
#     """
#     messages: list of {"role": "system"|"user"|"assistant", "content": str}
#     provider: "openai" or "llama" (defaults to settings.DEFAULT_LLM_PROVIDER)

#     Returns the assistant's reply text.
#     """
#     provider = provider or settings.DEFAULT_LLM_PROVIDER

#     if provider == "openai":
#         return _call_openai(messages, temperature)
#     elif provider == "llama":
#         return _call_llama(messages, temperature)
#     else:
#         raise LLMServiceError(f"Unknown LLM provider: {provider}")


# def _call_openai(messages: list[dict], temperature: float) -> str:
#     if not settings.OPENAI_API_KEY:
#         raise LLMServiceError(
#             "OPENAI_API_KEY is not set. Add it to backend/.env to use ChatGPT."
#         )
#     try:
#         client = OpenAI(api_key=settings.OPENAI_API_KEY)
#         response = client.chat.completions.create(
#             model=settings.OPENAI_MODEL,
#             messages=messages,
#             temperature=temperature,
#         )
#         return response.choices[0].message.content.strip()
#     except Exception as exc:
#         raise LLMServiceError(f"OpenAI call failed: {exc}") from exc


# def _call_llama(messages: list[dict], temperature: float) -> str:
#     if settings.LLAMA_PROVIDER == "ollama":
#         return _call_llama_via_ollama(messages, temperature)
#     elif settings.LLAMA_PROVIDER == "huggingface":
#         return _call_llama_via_huggingface(messages, temperature)
#     else:
#         raise LLMServiceError(f"Unknown LLAMA_PROVIDER: {settings.LLAMA_PROVIDER}")


# def _call_llama_via_ollama(messages: list[dict], temperature: float) -> str:
#     """
#     Calls a locally running Ollama server (https://ollama.com).
#     Start it with:  ollama pull llama3   &&   ollama serve
#     """
#     url = f"{settings.LLAMA_BASE_URL}/api/chat"
#     payload = {
#         "model": settings.LLAMA_MODEL,
#         "messages": messages,
#         "stream": False,
#         "options": {"temperature": temperature},
#     }
#     try:
#         resp = requests.post(url, json=payload, timeout=120)
#         resp.raise_for_status()
#         data = resp.json()
#         return data["message"]["content"].strip()
#     except Exception as exc:
#         raise LLMServiceError(
#             f"Llama (Ollama) call failed — is 'ollama serve' running at "
#             f"{settings.LLAMA_BASE_URL}? Original error: {exc}"
#         ) from exc


# def _call_llama_via_huggingface(messages: list[dict], temperature: float) -> str:
#     """Calls Llama through the Hugging Face Inference API instead of Ollama."""
#     if not settings.HUGGINGFACE_API_KEY:
#         raise LLMServiceError(
#             "HUGGINGFACE_API_KEY is not set. Add it to backend/.env to use "
#             "Llama via Hugging Face."
#         )
#     url = f"https://api-inference.huggingface.co/models/{settings.LLAMA_MODEL}"
#     headers = {"Authorization": f"Bearer {settings.HUGGINGFACE_API_KEY}"}
#     prompt = "\n".join(f"{m['role']}: {m['content']}" for m in messages)
#     try:
#         resp = requests.post(
#             url,
#             headers=headers,
#             json={"inputs": prompt, "parameters": {"temperature": temperature}},
#             timeout=120,
#         )
#         resp.raise_for_status()
#         data = resp.json()
#         if isinstance(data, list) and data and "generated_text" in data[0]:
#             return data[0]["generated_text"].strip()
#         raise LLMServiceError(f"Unexpected Hugging Face response: {data}")
#     except Exception as exc:
#         raise LLMServiceError(f"Llama (Hugging Face) call failed: {exc}") from exc



"""
llm_service.py
---------------
A single, unified interface for calling either OpenAI's ChatGPT models or
Llama, so the rest of the app (interview_generator.py, chatbot.py) never
needs to know which provider is active — it just calls `generate_chat_completion()`.

Providers supported:
    - "groq":   FREE cloud API (generous free tier, no credit card) that hosts
                Llama 3 models. Uses the openai SDK pointed at Groq's endpoint.
                Requires GROQ_API_KEY from https://console.groq.com/keys.
    - "openai": uses the official `openai` Python SDK. Requires OPENAI_API_KEY
                and billing set up — this is a PAID provider.
    - "llama":  uses either
          (a) a local Ollama server (free, no API key needed), or
          (b) the Hugging Face Inference API (requires HUGGINGFACE_API_KEY)
        controlled by settings.LLAMA_PROVIDER.

DEFAULT_LLM_PROVIDER is "groq" out of the box so the app works for free
without needing a paid OpenAI key.

If a call to the requested provider fails (e.g. missing/invalid key, or
Ollama not running), we raise a clear, descriptive exception rather than
silently returning bad data — the view layer turns this into a helpful
error message for the frontend.
"""
import requests
from django.conf import settings
from openai import OpenAI


class LLMServiceError(Exception):
    """Raised when an LLM provider call fails for any reason."""
    pass


def generate_chat_completion(messages: list[dict], provider: str | None = None, temperature: float = 0.7) -> str:
    """
    messages: list of {"role": "system"|"user"|"assistant", "content": str}
    provider: "groq", "openai", or "llama" (defaults to settings.DEFAULT_LLM_PROVIDER)

    Returns the assistant's reply text.
    """
    provider = provider or settings.DEFAULT_LLM_PROVIDER

    if provider == "groq":
        return _call_groq(messages, temperature)
    elif provider == "openai":
        return _call_openai(messages, temperature)
    elif provider == "llama":
        return _call_llama(messages, temperature)
    else:
        raise LLMServiceError(f"Unknown LLM provider: {provider}")


def _call_groq(messages: list[dict], temperature: float) -> str:
    """
    Calls Groq's free-tier API. Groq's API is OpenAI-compatible, so we reuse
    the `openai` SDK and just point it at Groq's base_url instead of OpenAI's.
    Get a free key (no credit card required) at https://console.groq.com/keys
    """
    if not settings.GROQ_API_KEY:
        raise LLMServiceError(
            "GROQ_API_KEY is not set. Get a free key at "
            "https://console.groq.com/keys and add it to backend/.env."
        )
    try:
        client = OpenAI(api_key=settings.GROQ_API_KEY, base_url="https://api.groq.com/openai/v1")
        response = client.chat.completions.create(
            model=settings.GROQ_MODEL,
            messages=messages,
            temperature=temperature,
        )
        return response.choices[0].message.content.strip()
    except Exception as exc:
        raise LLMServiceError(f"Groq call failed: {exc}") from exc


def _call_openai(messages: list[dict], temperature: float) -> str:
    if not settings.OPENAI_API_KEY:
        raise LLMServiceError(
            "OPENAI_API_KEY is not set. Add it to backend/.env to use ChatGPT."
        )
    try:
        client = OpenAI(api_key=settings.OPENAI_API_KEY)
        response = client.chat.completions.create(
            model=settings.OPENAI_MODEL,
            messages=messages,
            temperature=temperature,
        )
        return response.choices[0].message.content.strip()
    except Exception as exc:
        raise LLMServiceError(f"OpenAI call failed: {exc}") from exc


def _call_llama(messages: list[dict], temperature: float) -> str:
    if settings.LLAMA_PROVIDER == "ollama":
        return _call_llama_via_ollama(messages, temperature)
    elif settings.LLAMA_PROVIDER == "huggingface":
        return _call_llama_via_huggingface(messages, temperature)
    else:
        raise LLMServiceError(f"Unknown LLAMA_PROVIDER: {settings.LLAMA_PROVIDER}")


def _call_llama_via_ollama(messages: list[dict], temperature: float) -> str:
    """
    Calls a locally running Ollama server (https://ollama.com).
    Start it with:  ollama pull llama3   &&   ollama serve
    """
    url = f"{settings.LLAMA_BASE_URL}/api/chat"
    payload = {
        "model": settings.LLAMA_MODEL,
        "messages": messages,
        "stream": False,
        "options": {"temperature": temperature},
    }
    try:
        resp = requests.post(url, json=payload, timeout=120)
        resp.raise_for_status()
        data = resp.json()
        return data["message"]["content"].strip()
    except Exception as exc:
        raise LLMServiceError(
            f"Llama (Ollama) call failed — is 'ollama serve' running at "
            f"{settings.LLAMA_BASE_URL}? Original error: {exc}"
        ) from exc


def _call_llama_via_huggingface(messages: list[dict], temperature: float) -> str:
    """Calls Llama through the Hugging Face Inference API instead of Ollama."""
    if not settings.HUGGINGFACE_API_KEY:
        raise LLMServiceError(
            "HUGGINGFACE_API_KEY is not set. Add it to backend/.env to use "
            "Llama via Hugging Face."
        )
    url = f"https://api-inference.huggingface.co/models/{settings.LLAMA_MODEL}"
    headers = {"Authorization": f"Bearer {settings.HUGGINGFACE_API_KEY}"}
    prompt = "\n".join(f"{m['role']}: {m['content']}" for m in messages)
    try:
        resp = requests.post(
            url,
            headers=headers,
            json={"inputs": prompt, "parameters": {"temperature": temperature}},
            timeout=120,
        )
        resp.raise_for_status()
        data = resp.json()
        if isinstance(data, list) and data and "generated_text" in data[0]:
            return data[0]["generated_text"].strip()
        raise LLMServiceError(f"Unexpected Hugging Face response: {data}")
    except Exception as exc:
        raise LLMServiceError(f"Llama (Hugging Face) call failed: {exc}") from exc