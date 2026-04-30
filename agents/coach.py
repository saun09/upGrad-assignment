import groq
import json
from pathlib import Path


def load_prompt(name: str) -> str:
    path = Path(__file__).parent.parent / "prompts" / f"{name}.md"
    return path.read_text()


def run_coach(
    role: str,
    focus: str,
    transcript: list[dict],
    evaluations: list[dict],
    client: groq.Groq,
) -> str:
    """
    Coach agent: reviews the full interview and produces a structured feedback report.
    Returns a Markdown string.
    """
    system_prompt = load_prompt("coach")

    # Format transcript for readability
    formatted_transcript = ""
    for i, entry in enumerate(transcript, 1):
        formatted_transcript += f"\n--- Exchange {i} ---\n"
        formatted_transcript += f"INTERVIEWER: {entry['question']}\n"
        formatted_transcript += f"CANDIDATE: {entry['answer']}\n"

    user_message = (
        f"Role: {role}\n"
        f"Focus: {focus}\n\n"
        f"FULL TRANSCRIPT:\n{formatted_transcript}\n\n"
        f"EVALUATOR SCORES (in order):\n{json.dumps(evaluations, indent=2)}\n\n"
        f"Now write the complete coaching feedback report in Markdown."
    )

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        max_tokens=1500,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message}
        ],
    )

    return response.choices[0].message.content.strip()
