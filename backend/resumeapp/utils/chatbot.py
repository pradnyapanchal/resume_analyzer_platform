"""
chatbot.py
----------
Powers the interactive career-advice chatbot. Keeps the resume's content
as context (system prompt) so the bot can answer questions like
"how should I explain this employment gap?" or "rewrite my summary" with
knowledge of the actual resume, plus the running chat history for continuity.
"""
from .llm_service import generate_chat_completion

SYSTEM_PROMPT_TEMPLATE = (
    "You are a friendly, knowledgeable career coach and interview prep assistant. "
    "You have access to the candidate's resume below. Answer their questions "
    "helpfully and specifically, referencing their actual experience where relevant. "
    "Keep answers concise and actionable.\n\n"
    "RESUME:\n{resume_text}\n"
)


def get_chatbot_reply(resume_text: str, chat_history: list[dict], new_message: str, provider: str | None = None) -> str:
    """
    chat_history: list of {"role": "user"|"assistant", "content": str}, oldest first
    new_message: the user's latest message (not yet in chat_history)

    Returns the assistant's reply text.
    """
    system_prompt = SYSTEM_PROMPT_TEMPLATE.format(resume_text=resume_text[:6000])

    messages = [{"role": "system", "content": system_prompt}]
    # keep the last 10 turns to bound prompt size
    for msg in chat_history[-10:]:
        messages.append({"role": msg["role"], "content": msg["content"]})
    messages.append({"role": "user", "content": new_message})

    return generate_chat_completion(messages, provider=provider, temperature=0.6)
