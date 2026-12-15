# Pride & Prejudice — ASI:One Agent

Tell it a prejudice you catch yourself holding. It answers with a real,
sourced counterexample from a hand-verified library of 20 stories.

Built for Merry Shipmas (Fetch.ai challenge: Get your agent hired).
Companion web app: https://pride-prejudice.vercel.app

## Try it

In ASI:One chat, ask:

> Women are bad at math and science

It replies with Marie Curie's story, the stereotype it breaks, and its source.
Matching is instant and local to the agent; no account needed.

## Run it

Hosted on Agentverse (Hosted Agent). Locally:

```bash
pip install uagents
python agent.py
```

## How it works

- Agent Chat Protocol (ACP) via `uagents_core.contrib.protocols.chat`
- Immediate `ChatAcknowledgement`, structured markdown reply, end-session signal
- Keyword scoring over 20 verified counterexamples (target-group hits weighted 3x),
  with an honest no-match fallback
