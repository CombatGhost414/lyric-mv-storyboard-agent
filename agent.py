#!/usr/bin/env python3
"""Fetch.ai / ASI:One adapter for the Lyric MV Storyboard agent.

Structure follows the Merry Shipmas fetch-agent starter
(https://github.com/nerdconf/shipmas-starter/tree/main/fetch-agent):
immediate Chat Protocol ack, <15s reply deadline with fallback,
AGENT_SEED from .env (never hard-coded).

Offline test (no uagents needed):
    python3 agent.py --local-test "0.0 夜色漫过青石巷\\n4.2 谁的箫声断了肠"
Run agent (needs: pip install -r requirements.txt, .env with AGENT_SEED):
    python3 agent.py
"""
import os, sys, time
from storyboard import generate, format_reply

ACK = "收到，正在为你生成逐镜分镜表…"
DEADLINE_S = 15

def handle_text(text: str) -> str:
    """Pure handler: chat text -> storyboard reply. Testable offline."""
    character, preset, lines = "", "武侠", []
    for ln in (text or "").splitlines():
        low = ln.strip().lower()
        if low.startswith("character:"): character = ln.split(":", 1)[1].strip()
        elif low.startswith("角色:") or low.startswith("角色："): character = ln.split(":", 1)[-1].split("：", 1)[-1].strip()
        elif low.startswith("style:") or low.startswith("风格"):
            preset = ln.replace("：", ":").split(":", 1)[-1].strip() or preset
        else: lines.append(ln)
    start = time.time()
    try:
        rows, note = generate("\n".join(lines), character, preset)
        reply = format_reply(rows, note)
    except Exception:  # alternate result on failure
        rows, _ = generate("", character, preset)
        reply = "生成出错，已改用示例歌词给出备选分镜：\n" + format_reply(rows)
    if time.time() - start > DEADLINE_S:
        reply = "生成超时，先给你前 4 镜：\n" + "\n".join(reply.splitlines()[:9])
    return reply

def run_agent():
    from uagents import Agent, Context, Model  # imported lazily; offline tests don't need it
    from uagents_core.contrib.protocols.chat import (
        ChatAcknowledgement, ChatMessage, TextContent, chat_protocol_spec)
    from uagents import Protocol
    seed = os.environ.get("AGENT_SEED")
    if not seed:
        sys.exit("Set AGENT_SEED in .env first (see .env.example). Never commit it.")
    agent = Agent(name="lyric-mv-storyboard", seed=seed,
                  mailbox=os.environ.get("AGENT_MAILBOX", "true") == "true")
    proto = Protocol(spec=chat_protocol_spec)

    @proto.on_message(ChatMessage)
    async def on_chat(ctx: Context, sender: str, msg: ChatMessage):
        await ctx.send(sender, ChatAcknowledgement(
            timestamp=msg.timestamp, acknowledged_msg_id=msg.msg_id))
        text = "".join(c.text for c in msg.content if isinstance(c, TextContent))
        reply = handle_text(text)
        await ctx.send(sender, ChatMessage(content=[TextContent(type="text", text=reply)]))

    agent.include(proto, publish_manifest=True)
    print("Agent address:", agent.address)
    agent.run()

if __name__ == "__main__":
    if "--local-test" in sys.argv:
        print(ACK)
        print(handle_text(sys.argv[sys.argv.index("--local-test") + 1].replace("\\n", "\n")))
    else:
        run_agent()
