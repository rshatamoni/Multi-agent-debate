# Multi-Agent Debate System

A CLI tool that helps you think through hard decisions by making multiple
AI agents **argue with each other** instead of giving you one flattened,
"on one hand, on the other hand" answer.

Most AI tools give you a single, agreeable response. This project surfaces
genuine disagreement — an Optimist, a Skeptic, a Risk Analyst, and a Domain
Expert each take a real position, respond directly to each other across
multiple rounds, and a Judge agent synthesizes the debate into a final
recommendation **without averaging the disagreement away**.

## Why this is different from "just ask ChatGPT"

- **Structured adversarial roles**, not soft prompting — each agent has a
  strict job and must defend it.
- **Agents respond to each other**, not just to you. Round 2+ prompts force
  each agent to explicitly engage with what other agents said in the
  previous round.
- **Disagreement is preserved and explained.** The Judge names *why* agents
  disagree (differing assumptions, risk tolerance, uncertainty) rather than
  producing a mushy middle-ground answer.
- **Confidence scores** from each agent are fed into the Judge's synthesis.

## How it works

```
Your question
      │
      ▼
 Round 1 — each agent gives an opening position
      │
      ▼
 Round 2+ — each agent must rebut/engage with what others said
      │
      ▼
 Judge — summarizes agreement, names unresolved tensions,
         gives a final recommendation + what would change its mind
```

## Setup

```bash
git clone <your-repo-url>
cd multi-agent-debate
pip install -r requirements.txt
cp .env.example .env
# edit .env and add your ANTHROPIC_API_KEY
export $(cat .env | xargs)   # or use a tool like direnv / python-dotenv
```

## Usage

```bash
# Basic — uses default 4 agents, 2 rounds
python -m debate.cli "Should I quit my job to start a company?"

# Pick specific agents
python -m debate.cli "Should we migrate to microservices?" \
    --agents skeptic,risk_analyst,domain_expert

# More rounds of back-and-forth
python -m debate.cli "Should I take this new job offer?" --rounds 3

# Save the full transcript + verdict as JSON
python -m debate.cli "Should I invest in this?" --save
```

### Available agents

| Key              | Role                                                        |
|------------------|--------------------------------------------------------------|
| `optimist`       | Finds genuine upside and opportunity                         |
| `skeptic`        | Finds genuine risk and failure modes                          |
| `risk_analyst`   | Quantifies probability/magnitude of outcomes                  |
| `domain_expert`  | Grounds the debate in real-world facts and precedent          |
| `devils_advocate`| Challenges whatever position is becoming consensus            |

Mix and match with `--agents key1,key2,key3` depending on the decision —
e.g. add `devils_advocate` for a decision where your team already agrees
and you want it stress-tested.

## Example output (abridged)

```
Decision: Should I quit my job to start a company?
Agents: Optimist, Skeptic, Risk Analyst, Domain Expert | Rounds: 2

[Round 1] Optimist
If you've validated demand and have 6+ months runway, the main upside is
compounding learning speed — founders often say their first year taught
them more than 5 years employed. Confidence: 7/10

[Round 1] Skeptic
Without a co-founder or paying customers yet, the real risk isn't failure —
it's a slow bleed of savings while conviction outpaces evidence.
Confidence: 8/10

...

============================================================
JUDGE'S SYNTHESIS
============================================================

**Agreement:** All agents agree runway and existing validation are the
deciding factors, not raw ambition.

**Key Tensions:** Optimist and Skeptic disagree on timing — Optimist treats
delay as the bigger risk (losing momentum), Skeptic treats premature exit as
the bigger risk (untested demand). This traces back to differing assumptions
about how much current traction exists.

**Recommendation:** Don't quit yet — validate with 5 paying customers first...

**Watch Out For:** If runway is under 6 months, this recommendation flips.
```

## Project structure

```
multi-agent-debate/
├── debate/
│   ├── cli.py           # entry point, arg parsing, terminal output
│   ├── config.py        # agent personas, model config, judge prompt
│   ├── agents.py        # Agent class wrapping Anthropic API calls
│   ├── orchestrator.py  # runs debate rounds, builds rebuttal prompts
│   └── judge.py         # synthesizes transcript into final verdict
├── transcripts/          # saved debates (--save flag), gitignored
├── requirements.txt
├── .env.example
└── README.md
```

## Ideas for extending this

- Add a **web UI** to visualize the debate as a branching conversation
- Add a **"real conversation" mode** where a human can jump in mid-debate
- Let agents **update their confidence score** turn-by-turn and plot it
- Add **domain-specific agent packs** (e.g. Legal + Financial + HR for
  business decisions, or Nutritionist + Trainer + Physiotherapist for
  health decisions)
- Support **structured decision types** (e.g. binary yes/no vs. ranking
  multiple options against each other)

## License

MIT — use this however you'd like.
