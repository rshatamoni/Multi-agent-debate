"""
Orchestrator: runs the multi-round debate, building each agent's prompt
so it must engage with what OTHER agents said in the previous round
(rather than just repeating its own opening position).
"""

from debate.agents import Agent


def format_round_summary(agents: list[Agent], round_number: int) -> str:
    """Render every agent's statement from a given round as readable text."""
    lines = []
    for agent in agents:
        turn = next((t for t in agent.history if t.round_number == round_number), None)
        if turn:
            lines.append(f"### {agent.name}\n{turn.content}\n")
    return "\n".join(lines)


def run_debate(question: str, agents: list[Agent], rounds: int, on_turn=None) -> list[dict]:
    """
    Runs `rounds` rounds of debate. Returns the full transcript as a list of
    dicts: [{"round": int, "agent": str, "content": str}, ...]

    on_turn: optional callback(round_number, agent, content) for live printing.
    """
    transcript = []

    for round_number in range(1, rounds + 1):
        if round_number == 1:
            base_prompt = (
                f"The decision being debated is:\n\n\"{question}\"\n\n"
                "Give your opening position as described in your role."
            )
        else:
            previous_summary = format_round_summary(agents, round_number - 1)
            base_prompt = (
                f"The decision being debated is:\n\n\"{question}\"\n\n"
                f"Here is what every agent said in the previous round:\n\n"
                f"{previous_summary}\n\n"
                "Respond to this round: explicitly address at least one point "
                "another agent raised (agree, rebut, or refine your position). "
                "Do not simply restate your opening position unchanged."
            )

        for agent in agents:
            content = agent.respond(round_number, base_prompt)
            transcript.append(
                {"round": round_number, "agent": agent.name, "content": content}
            )
            if on_turn:
                on_turn(round_number, agent, content)

    return transcript
