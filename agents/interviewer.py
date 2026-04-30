import groq
import json
from pathlib import Path


def load_prompt(name: str) -> str:
    path = Path(__file__).parent.parent / "prompts" / f"{name}.md"
    return path.read_text()


def run_interviewer(
    role: str,
    background: str,
    focus: str,
    conversation_history: list[dict],
    last_evaluation: dict | None,
    client: groq.Groq,
) -> str:
    """
    Interviewer agent: asks questions and adapts based on evaluator feedback.
    Returns the interviewer's next message as a string.
    """
    system_prompt = load_prompt("interviewer")

    # Build context block injected as the first user message
    context = {
        "role": role,
        "background": background if background else "Not provided",
        "focus": focus,
        "last_evaluation": last_evaluation,
    }

    context_message = {
        "role": "user",
        "content": (
            f"[SYSTEM CONTEXT — not visible to candidate]\n"
            f"Candidate profile: {json.dumps(context, indent=2)}\n\n"
            f"Now conduct the interview. Use the conversation history below and "
            f"the last_evaluation score to decide your next move.\n"
            f"If last_evaluation is null, ask your first question now."
        ),
    }

    # Build the messages list: context first, then real conversation
    messages = [
        {"role": "system", "content": system_prompt},
        context_message,
    ] + conversation_history

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        max_tokens=512,
        messages=messages,
    )

    return response.choices[0].message.content.strip()
