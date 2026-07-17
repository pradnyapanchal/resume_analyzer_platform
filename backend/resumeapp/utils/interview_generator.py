"""
interview_generator.py
------------------------
Builds prompts that ask the LLM (ChatGPT or Llama, via llm_service) to
generate tailored interview questions based on the resume's content and
(optionally) a target job description.

We ask the model to return structured JSON so the frontend can render
questions grouped by category without additional parsing headaches.
"""
import json
import re
from .llm_service import generate_chat_completion, LLMServiceError

SYSTEM_PROMPT = (
    "You are an expert technical recruiter and interview coach. "
    "Given a candidate's resume text (and optionally a target job description), "
    "generate realistic, specific interview questions. "
    "Respond with ONLY valid JSON, no markdown fences, no commentary, in this exact shape:\n"
    '{"questions": [{"question": "...", "category": "technical|behavioral|general"}]}'
)


def generate_interview_questions(
    resume_text: str,
    job_description: str = "",
    num_questions: int = 8,
    provider: str | None = None,
) -> list[dict]:
    """Returns a list of {"question": str, "category": str} dicts."""
    user_prompt = (
        f"Generate {num_questions} interview questions for this candidate.\n\n"
        f"RESUME:\n{resume_text[:6000]}\n\n"
    )
    if job_description.strip():
        user_prompt += f"TARGET JOB DESCRIPTION:\n{job_description[:3000]}\n\n"
    user_prompt += (
        "Mix of categories: some technical (based on their actual skills/tools "
        "listed), some behavioral (based on their actual experience/projects), "
        "and a couple general/culture-fit ones. Be specific to THIS resume, not generic."
    )

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_prompt},
    ]

    raw_reply = generate_chat_completion(messages, provider=provider, temperature=0.8)
    return _parse_questions_json(raw_reply)


def _parse_questions_json(raw_reply: str) -> list[dict]:
    """
    Robustly parse the LLM's JSON reply. Some models wrap JSON in ```json fences
    even when told not to — strip those before parsing. Falls back to a plain-text
    line-split if JSON parsing fails outright, so the endpoint never crashes.
    """
    cleaned = re.sub(r"^```(json)?|```$", "", raw_reply.strip(), flags=re.MULTILINE).strip()
    try:
        data = json.loads(cleaned)
        questions = data.get("questions", [])
        # normalize/validate shape
        result = []
        for q in questions:
            if isinstance(q, dict) and "question" in q:
                result.append({
                    "question": q["question"].strip(),
                    "category": q.get("category", "general"),
                })
        if result:
            return result
    except (json.JSONDecodeError, AttributeError):
        pass

    # Fallback: split by lines, treat each non-empty line as a general question
    lines = [ln.strip("-*0123456789. ") for ln in cleaned.splitlines() if ln.strip()]
    return [{"question": ln, "category": "general"} for ln in lines if len(ln) > 10]
