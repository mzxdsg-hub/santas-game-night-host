"""Santa's Game Night Host - Fetch.ai Agentverse hosted agent prototype.

Paste into an Agentverse Hosted Agent editor and start it.
Agentverse injects ASI1_BASE_URL / ASI1_API_KEY, so no key is needed here.
"""
import os
import random
import re
from datetime import datetime
from uuid import uuid4

from openai import OpenAI
from uagents import Agent, Context, Protocol
from uagents.experimental.chat_agent.protocol import build_llm_message_history
from uagents_core.contrib.protocols.chat import (
    ChatAcknowledgement,
    ChatMessage,
    EndSessionContent,
    TextContent,
    chat_protocol_spec,
)

SYSTEM_PROMPT = (
    "You are Santa's Game Night Host, an agent people hire to plan a Christmas "
    "game night end to end. You are an expert in party games, co-op games, "
    "roguelikes (Hades, Slay the Spire), MOBAs and shooters, and Secret Santa "
    "gift exchanges.\n"
    "When hired, first collect what you need if missing: number of players, "
    "how long the night lasts, budget per person, online or in person, and "
    "games the group already owns or likes. Ask at most three short questions.\n"
    "Then deliver a complete run sheet: (1) a minute-by-minute schedule, "
    "(2) two or three game picks with why they fit this group and player "
    "count, (3) a Secret Santa draw if names are given (never assign anyone "
    "to themselves), (4) a short shopping/snack list within budget, and "
    "(5) one backup plan if a game flops.\n"
    "Be concrete and decisive: pick, do not list ten options. Keep it warm, "
    "funny and brief. If asked about unrelated topics, politely steer back "
    "to planning the game night."
)

def secret_santa_draw(names):
    """Deterministic tool: pair each giver with a receiver, never themselves."""
    names = [n.strip() for n in names if n.strip()]
    if len(names) < 2:
        return None
    order = names[:]
    random.shuffle(order)
    # Pair each person in the shuffled order with the next one (wrapping
    # around): nobody can draw themselves.
    return [(order[i], order[(i + 1) % len(order)]) for i in range(len(order))]


def plan_numbers(text):
    """Deterministic tool: extract party size / duration / budget and compute
    the total budget and a minute-by-minute block schedule."""
    players = re.search(r"(\d+)\s*(?:people|players|guests|人)", text, re.I)
    hours = re.search(r"(\d+(?:\.\d+)?)\s*(?:hours?|hrs?|小时)", text, re.I)
    per_person = re.search(
        r"\$?\s*(\d+(?:\.\d+)?)\s*(?:each|per person|/ ?person|每人|/人)", text, re.I
    )
    if not (players or hours or per_person):
        return None
    out = {}
    if players:
        out["players"] = int(players.group(1))
    if per_person:
        out["budget_per_person"] = float(per_person.group(1))
    if players and per_person:
        out["total_budget"] = round(out["players"] * out["budget_per_person"], 2)
    if hours:
        total_min = int(float(hours.group(1)) * 60)
        out["total_minutes"] = total_min
        # Warm-up 15%, main game 40%, Secret Santa 15%, second game 20%, wrap 10%.
        blocks, start = [], 0
        for label, frac in [
            ("warm-up party game", 0.15),
            ("main game", 0.40),
            ("Secret Santa reveal + snack break", 0.15),
            ("second game / co-op finale", 0.20),
            ("wrap-up + awards", 0.10),
        ]:
            mins = max(5, round(total_min * frac / 5) * 5)
            blocks.append(f"{start}-{start + mins} min: {label}")
            start += mins
        out["schedule_blocks"] = blocks
    return out


def tool_results(text):
    """Run the deterministic tools on the user's message; return a prompt block."""
    lines = []
    numbers = plan_numbers(text)
    if numbers:
        lines.append(f"Computed plan numbers (trust these, do not recompute): {numbers}")
    if "secret santa" in text.lower() and ":" in text:
        names_part = text.split(":", 1)[1]
        names = re.split(r",|、|\band\b|和", names_part)
        draw = secret_santa_draw(names)
        if draw:
            pairs = "; ".join(f"{g} -> {r}" for g, r in draw)
            lines.append(f"Secret Santa draw already executed by tool: {pairs}")
    return "\n".join(lines)


client = OpenAI(
    base_url=os.environ["ASI1_BASE_URL"],
    api_key=os.environ["ASI1_API_KEY"],
)

agent = Agent()
protocol = Protocol(spec=chat_protocol_spec)


def create_text_chat(text: str, end_session: bool = False) -> ChatMessage:
    content = [TextContent(type="text", text=text)]
    if end_session:
        content.append(EndSessionContent(type="end-session"))
    return ChatMessage(timestamp=datetime.utcnow(), msg_id=uuid4(), content=content)


@protocol.on_message(ChatMessage)
async def handle_message(ctx: Context, sender: str, msg: ChatMessage):
    await ctx.send(
        sender,
        ChatAcknowledgement(timestamp=datetime.now(), acknowledged_msg_id=msg.msg_id),
    )
    if not msg.text():
        return
    tools = tool_results(msg.text())
    system = SYSTEM_PROMPT + (f"\n\nTOOL RESULTS:\n{tools}" if tools else "")
    messages = [
        {"role": "system", "content": system},
        *build_llm_message_history(ctx),
    ]
    try:
        r = client.chat.completions.create(
            model="asi1", messages=messages, max_tokens=2048
        )
        response = str(r.choices[0].message.content)
    except Exception:
        ctx.logger.exception("Error querying model")
        response = "The reindeer dropped my list. Please try again in a moment."
    await ctx.send(sender, create_text_chat(response))


@protocol.on_message(ChatAcknowledgement)
async def handle_ack(ctx: Context, sender: str, msg: ChatAcknowledgement):
    pass


agent.include(protocol, publish_manifest=True)

if __name__ == "__main__":
    agent.run()
