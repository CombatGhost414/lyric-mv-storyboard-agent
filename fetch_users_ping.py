#!/usr/bin/env python3
"""Ping the storyboard agent from another uAgent (Fetch users ping).

Usage: AGENT_ADDRESS=agent1q... python3 fetch_users_ping.py
Sends one Chat Protocol message with sample lyrics and prints the reply.
Requires uagents; your own seed via PING_SEED env (never hard-code keys)."""
import os, sys
from datetime import datetime, timezone
from uuid import uuid4
from uagents import Agent, Context, Protocol
from uagents_core.contrib.protocols.chat import ChatMessage, TextContent, chat_protocol_spec

TARGET = os.environ.get("AGENT_ADDRESS", "")
if not TARGET: sys.exit("Set AGENT_ADDRESS=agent1q... (the storyboard agent address).")
ping = Agent(name="fetch-users-ping", seed=os.environ.get("PING_SEED", "ping-local-only"))
proto = Protocol(spec=chat_protocol_spec)

@proto.on_event("startup")
async def send(ctx: Context):
    await ctx.send(TARGET, ChatMessage(
        timestamp=datetime.now(timezone.utc), msg_id=uuid4(),
        content=[TextContent(type="text", text="character: a young swordsman in white robes\n0.0 夜色漫过青石巷\n4.2 谁的箫声断了肠")]))

@proto.on_message(ChatMessage)
async def got(ctx: Context, sender: str, msg: ChatMessage):
    print("".join(c.text for c in msg.content if isinstance(c, TextContent)))

ping.include(proto)
if __name__ == "__main__":
    ping.run()
