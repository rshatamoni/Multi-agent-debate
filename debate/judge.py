"""
Judge: takes the full debate transcript and produces a final synthesis
that preserves disagreement rather than averaging it away.
"""

import anthropic

from debate.config import DEFAULT_MODEL, JUDGE_SYSTEM_PROMPT


def render_transcript(question: str, transcript: list[dict]) -> str:
    lines = [f'Decision being debated: "{question}"\n']
    current_round = None
    for turn in transcript:
        if turn["round"] != current_round:
            current_round = turn["round"]
            lines.append(f"\n--- Round {current_round} ---")
        lines.append(f"\n{turn['agent']}:\n{turn['content']}")
    return "\n".join(lines)


def synthesize(question: str, transcript: list[dict], client: anthropic.Anthropic) -> str:
    transcript_text = render_transcript(question, transcript)
    response = client.messages.create(
        model=DEFAULT_MODEL,
        max_tokens=900,
        system=JUDGE_SYSTEM_PROMPT,
        messages=[
            {
                "role": "user",
                "content": (
                    f"{transcript_text}\n\n"
                    "Synthesize this debate now, following your instructions."
                ),
            }
        ],
    )
    return "".join(block.text for block in response.content if block.type == "text")
