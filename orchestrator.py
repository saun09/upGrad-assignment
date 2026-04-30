import groq
from agents.interviewer import run_interviewer
from agents.evaluator import run_evaluator
from agents.coach import run_coach

# Interview ends after this many full Q&A exchanges
MIN_TURNS = 5
MAX_TURNS = 7

# Signals that the interviewer is wrapping up
WRAP_UP_PHRASES = [
    "wraps up my questions",
    "that concludes",
    "thank you for your time",
    "you'll hear feedback shortly",
    "that's all the questions",
    "we're done for today",
]


def is_wrap_up(text: str) -> bool:
    lowered = text.lower()
    return any(phrase in lowered for phrase in WRAP_UP_PHRASES)


def run_interview(
    role: str,
    background: str,
    focus: str,
    client: groq.Groq,
) -> tuple[str, list[dict], list[dict]]:
    """
    Orchestrates the full interview session.

    Returns:
        - feedback_report (str): Markdown coaching report
        - transcript (list): list of {question, answer} dicts
        - evaluations (list): list of evaluator score dicts
    """
    conversation_history = []  # OpenAI-style message dicts for the interviewer
    transcript = []             # Clean Q&A pairs for the coach
    evaluations = []            # Evaluator JSON objects
    last_evaluation = None
    turn = 0

    print("\n" + "=" * 60)
    print("  MOCK INTERVIEW SESSION STARTING")
    print("=" * 60)
    print(f"  Role: {role}")
    print(f"  Focus: {focus}")
    print(f"  Background: {background or 'Not provided'}")
    print("=" * 60 + "\n")

    while turn < MAX_TURNS:
        # ── Step 1: Interviewer asks a question ─────────────────────────
        question = run_interviewer(
            role=role,
            background=background,
            focus=focus,
            conversation_history=conversation_history,
            last_evaluation=last_evaluation,
            client=client,
        )

        print(f"\n🎙  Interviewer:\n{question}\n")

        # Check if interviewer is wrapping up after MIN_TURNS
        if turn >= MIN_TURNS and is_wrap_up(question):
            print("-" * 60)
            print("Interview complete. Generating your feedback report...")
            print("-" * 60)
            break

        # ── Step 2: Candidate answers ────────────────────────────────────
        answer = input("💬  You: ").strip()

        if not answer:
            answer = "[No response provided]"

        print()  # spacing

        # ── Step 3: Evaluator silently scores the answer ─────────────────
        evaluation = run_evaluator(
            question=question,
            answer=answer,
            role=role,
            focus=focus,
            client=client,
        )
        last_evaluation = evaluation
        evaluations.append(evaluation)

        # ── Step 4: Store for history and coaching ───────────────────────
        transcript.append({"question": question, "answer": answer})

        # Update conversation history for the interviewer's next turn
        conversation_history.append({"role": "assistant", "content": question})
        conversation_history.append({"role": "user", "content": answer})

        # Show live score indicator (optional debug info)
        score = evaluation.get("overall", "?")
        note = evaluation.get("notes", "")
        print(f"  [Score: {score}/5 — {note}]\n")

        turn += 1

        # Force wrap-up if we hit MAX_TURNS
        if turn >= MAX_TURNS:
            print("\n" + "-" * 60)
            print("Interview complete. Generating your feedback report...")
            print("-" * 60)

    # ── Step 5: Coach generates the feedback report ──────────────────────
    feedback_report = run_coach(
        role=role,
        focus=focus,
        transcript=transcript,
        evaluations=evaluations,
        client=client,
    )

    return feedback_report, transcript, evaluations
