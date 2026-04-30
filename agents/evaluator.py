import groq
import json
from pathlib import Path


def load_prompt(name: str) -> str:
    path = Path(__file__).parent.parent / "prompts" / f"{name}.md"
    return path.read_text()


def run_evaluator(
    question: str,
    answer: str,
    role: str,
    focus: str,
    client: groq.Groq,
) -> dict:
    """
    Evaluator agent: silently scores the candidate's answer.
    Returns a dict with scores and notes.
    """
    system_prompt = load_prompt("evaluator")

    user_message = (
        f"Role being interviewed for: {role}\n"
        f"Interview focus: {focus}\n\n"
        f"QUESTION ASKED:\n{question}\n\n"
        f"CANDIDATE'S ANSWER:\n{answer}\n\n"
        f"Evaluate this answer and return only the JSON object."
    )

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        max_tokens=400,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message}
        ],
        response_format={"type": "json_object"},
    )

    raw = response.choices[0].message.content.strip()

    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        # Fallback: return a neutral score so the interview can continue
        return {
            "overall": 3,
            "clarity": 3,
            "depth": 3,
            "relevance": 3,
            "structure": 3,
            "confidence": 3,
            "probe_needed": False,
            "notes": "Evaluation parsing failed — defaulting to neutral score.",
        }
