#!/usr/bin/env python3
"""
Multi-Agent Debate System — CLI

Usage:
    python -m debate.cli "Should I quit my job to start a company?"
    python -m debate.cli "Should we migrate to microservices?" --agents skeptic,risk_analyst,domain_expert
    python -m debate.cli "Should I take this new job offer?" --rounds 3 --save
"""

import argparse
import os
import sys
import json
from datetime import datetime, timezone

import anthropic
from dotenv import load_dotenv
load_dotenv()


from debate.config import AGENT_ROSTER, DEFAULT_ROUNDS
from debate.agents import build_agents
from debate.orchestrator import run_debate
from debate.judge import synthesize

DEFAULT_AGENT_KEYS = ["optimist", "skeptic", "risk_analyst", "domain_expert"]

RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"
COLORS = {
    "optimist": "\033[92m",       # green
    "skeptic": "\033[91m",        # red
    "risk_analyst": "\033[94m",   # blue
    "domain_expert": "\033[93m",  # yellow
    "devils_advocate": "\033[95m" # magenta
}


def color_for(agent_key: str) -> str:
    return COLORS.get(agent_key, "")


def parse_args():
    parser = argparse.ArgumentParser(
        description="Run a multi-agent debate to help think through a decision."
    )
    parser.add_argument("question", type=str, help="The decision/question to debate")
    parser.add_argument(
        "--agents",
        type=str,
        default=",".join(DEFAULT_AGENT_KEYS),
        help=f"Comma-separated agent keys. Available: {', '.join(AGENT_ROSTER.keys())}",
    )
    parser.add_argument(
        "--rounds", type=int, default=DEFAULT_ROUNDS, help="Number of debate rounds"
    )
    parser.add_argument(
        "--save", action="store_true", help="Save transcript + verdict to transcripts/"
    )
    parser.add_argument(
    "--save-markdown", action="store_true", help="Also save a readable Markdown version of the transcript + verdict"
)
    return parser.parse_args()


def main():
    args = parse_args()

    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        print("ERROR: Set ANTHROPIC_API_KEY in your environment (see .env.example).")
        sys.exit(1)

    client = anthropic.Anthropic(api_key=api_key)

    agent_keys = [k.strip() for k in args.agents.split(",") if k.strip()]
    try:
        agents = build_agents(agent_keys, AGENT_ROSTER, client)
    except ValueError as e:
        print(f"ERROR: {e}")
        sys.exit(1)

    print(f"\n{BOLD}Decision:{RESET} {args.question}")
    print(f"{DIM}Agents: {', '.join(a.name for a in agents)} | Rounds: {args.rounds}{RESET}\n")

    def on_turn(round_number, agent, content):
        color = color_for(agent.key)
        print(f"{color}{BOLD}[Round {round_number}] {agent.name}{RESET}")
        print(f"{content}\n")

    transcript = run_debate(args.question, agents, args.rounds, on_turn=on_turn)

    print(f"{BOLD}{'='*60}\nJUDGE'S SYNTHESIS\n{'='*60}{RESET}\n")
    verdict = synthesize(args.question, transcript, client)
    print(verdict)

    if args.save:
        os.makedirs("transcripts", exist_ok=True)
        timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        filename = f"transcripts/debate_{timestamp}.json"
        with open(filename, "w") as f:
            json.dump(
                {
                    "question": args.question,
                    "agents": agent_keys,
                    "rounds": args.rounds,
                    "transcript": transcript,
                    "verdict": verdict,
                },
                f,
                indent=2,
            )
        print(f"\n{DIM}Saved to {filename}{RESET}")

    if args.save_markdown:
        os.makedirs("transcripts", exist_ok=True)
        timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        md_filename = f"transcripts/debate_{timestamp}.md"
        lines = [f"# Debate: {args.question}\n"]
        lines.append(f"**Agents:** {', '.join(agent_keys)}  \n**Rounds:** {args.rounds}\n")
        current_round = None
        for turn in transcript:
            if turn["round"] != current_round:
                current_round = turn["round"]
                lines.append(f"\n## Round {current_round}\n")
            lines.append(f"**{turn['agent']}:**\n\n{turn['content']}\n")
        lines.append("\n## Judge's Synthesis\n")
        lines.append(verdict)
        with open(md_filename, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
        print(f"{DIM}Saved Markdown to {md_filename}{RESET}")
        
if __name__ == "__main__":
    main()
