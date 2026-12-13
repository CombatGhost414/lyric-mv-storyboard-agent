#!/usr/bin/env python3
"""Print agent address + Agentverse profile URL from AGENT_SEED in .env.
Requires uagents installed. Readiness card only; registers nothing."""
import os, sys
seed = os.environ.get("AGENT_SEED") or ""
if not seed and os.path.exists(".env"):
    for ln in open(".env"):
        if ln.startswith("AGENT_SEED="): seed = ln.split("=",1)[1].strip()
if not seed: sys.exit("AGENT_SEED not set. Copy .env.example to .env and generate a seed.")
from uagents import Agent
a = Agent(name="lyric-mv-storyboard", seed=seed)
print("Agent address:", a.address)
print("Profile URL:  https://agentverse.ai/agents/details/%s/profile" % a.address)
print("Next: python3 agent.py -> open Agent Inspector URL -> Connect -> Mailbox (Chat Protocol on).")
