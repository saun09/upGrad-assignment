#!/usr/bin/env python3
"""
AI Mock Interview Coach — CLI Entry Point
"""

import os
import sys
import groq
from dotenv import load_dotenv
from datetime import datetime
from orchestrator import run_interview

# Load environment variables from .env if present
load_dotenv()

FOCUS_OPTIONS = {
    "1": "behavioral",
    "2": "technical",
    "3": "case",
    "4": "mixed",
}


def get_input(prompt: str, required: bool = True) -> str:
    while True:
        value = input(prompt).strip()
        if value or not required:
            return value
        print("  ⚠️  This field is required. Please enter a value.\n")


def print_banner():
    print("\n" + "=" * 60)
    print("       🤖  AI MOCK INTERVIEW COACH")
    print("=" * 60)
    print("  Practice interviews powered by multi-agent AI.")
    print("  Get scored on clarity, depth, structure & more.")
    print("=" * 60 + "\n")


def get_candidate_info() -> tuple[str, str, str]:
    print("Let's set up your interview session.\n")

    role = get_input("🎯  Target role (e.g. 'Product Manager', 'Frontend Engineer'): ")

    print("\n📋  Background (optional — paste a 2-3 line resume snippet, or press Enter to skip):")
    background = get_input("    ", required=False)

    print("\n🔍  Focus area:")
    for key, val in FOCUS_OPTIONS.items():
        print(f"    [{key}] {val.capitalize()}")
    while True:
        choice = input("\n    Enter 1–4: ").strip()
        if choice in FOCUS_OPTIONS:
            focus = FOCUS_OPTIONS[choice]
            break
        print("    ⚠️  Please enter a number between 1 and 4.")

    return role, background, focus


def save_report(report: str, role: str) -> str:
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_role = role.lower().replace(" ", "_")[:30]
    filename = f"feedback_{safe_role}_{timestamp}.md"
    with open(filename, "w") as f:
        f.write(report)
    return filename


def main():
    print_banner()

    # Check for API key
    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        print("❌  Error: GROQ_API_KEY environment variable not set.")
        print("   Set it with: export GROQ_API_KEY=your_key_here")
        sys.exit(1)

    client = groq.Groq(api_key=api_key)

    # Collect candidate info
    role, background, focus = get_candidate_info()

    print(f"\n✅  Great! Starting a {focus} interview for {role}.")
    print("    Answer each question as you would in a real interview.")
    print("    The interviewer will adapt based on your responses.\n")
    input("    Press Enter when you're ready to begin...")

    # Run the interview
    try:
        report, transcript, evaluations = run_interview(
            role=role,
            background=background,
            focus=focus,
            client=client,
        )
    except KeyboardInterrupt:
        print("\n\n⚠️  Interview interrupted. Exiting.")
        sys.exit(0)

    # Print the feedback report
    print("\n\n" + "=" * 60)
    print("  📋  FEEDBACK REPORT")
    print("=" * 60 + "\n")
    print(report)

    # Save to file
    print("\n" + "=" * 60)
    saved = save_report(report, role)
    print(f"✅  Report saved to: {saved}")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    main()
