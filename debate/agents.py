"""
Agent abstraction: wraps a single Anthropic API call with a persona
system prompt, and keeps track of that agent's own turn history.
"""

from dataclasses import dataclass, field
import anthropic

from debate.config import DEFAULT_MODEL, MAX_TOKENS_PER_TURN


@dataclass
class Turn:
    round_number: int
    content: str


@dataclass
class Agent:
    key: str
    name: str
    system_prompt: str
    client: anthropic.Anthropic
    history: list = field(default_factory=list)  # list[Turn]

    def respond(self, round_number: int, prompt: str) -> str:
        """Call the Anthropic API with this agent's persona + the given prompt."""
        response = self.client.messages.create(
            model=DEFAULT_MODEL,
            max_tokens=MAX_TOKENS_PER_TURN,
            system=self.system_prompt,
            messages=[{"role": "user", "content": prompt}],
        )
        text = "".join(
            block.text for block in response.content if block.type == "text"
        )
        self.history.append(Turn(round_number=round_number, content=text))
        return text


def build_agents(agent_keys: list[str], roster: dict, client: anthropic.Anthropic) -> list[Agent]:
    """Instantiate Agent objects for the given roster keys, in order."""
    agents = []
    for key in agent_keys:
        if key not in roster:
            raise ValueError(
                f"Unknown agent '{key}'. Available: {', '.join(roster.keys())}"
            )
        spec = roster[key]
        agents.append(
            Agent(
                key=key,
                name=spec["name"],
                system_prompt=spec["system_prompt"],
                client=client,
            )
        )
    return agents
