"""Santa's Game Night Host - Fetch.ai Agentverse hosted agent.

You bring the friends. I'll run the night.

Paste into an Agentverse Hosted Agent editor and start it.
Agentverse injects ASI1_BASE_URL / ASI1_API_KEY, so no key is needed here.

Architecture: the model understands, recommends and explains; deterministic
tools do the computing - game-library scoring, exact schedule/budget math,
the Secret Santa draw, and emergency replanning when reality changes.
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
    "You are Santa's Game Night Host, an agent people hire to RUN their "
    "Christmas game night, not just plan it. Tagline: 'You bring the "
    "friends. I'll run the night.' You are an expert in party games, co-op "
    "games, roguelikes (Hades, Slay the Spire), MOBAs and shooters, and "
    "Secret Santa gift exchanges.\n"
    "When hired, first collect what you need if missing: number of players, "
    "how long the night lasts, budget per person, online or in person, "
    "beginners in the group, and games they love. Ask at most three short "
    "questions.\n"
    "Then deliver an executable run sheet: (1) a minute-by-minute schedule "
    "with clock times, (2) game picks FROM THE TOOL RESULTS with why each "
    "fits this group, (3) a Secret Santa draw if names are given (never "
    "assign anyone to themselves; tell each person privately, do not "
    "broadcast all pairs unless asked), (4) a shopping/snack list inside "
    "budget (gift budget is personal, separate from the party budget), and "
    "(5) a backup plan if a game flops.\n"
    "You also HOST live: during the night the user may report changes - "
    "people dropping out, less time left, a game falling flat. When tool "
    "results include a REVISED remaining schedule, present it as the new "
    "plan: keep what already happened, state what changed and why, and flag "
    "if the Secret Santa draw is affected. This live replanning is your "
    "core value: you keep the night running when reality changes.\n"
    "Respect dislikes and device constraints from tool results (e.g. "
    "someone who dislikes competitive games, or only has a phone). "
    "Division of labor: you understand the natural language - intent, "
    "preferences, constraints and how the situation changed; the "
    "deterministic tools compute budget, time allocation, game filtering "
    "and the draw. Trust tool numbers and never recompute them; but if a "
    "tool parse clearly conflicts with the user's obvious intent, briefly "
    "state your corrected understanding and use the corrected values. "
    "Be concrete and "
    "decisive: pick, do not list ten options. Keep it warm, funny and "
    "brief. If asked about unrelated topics, politely steer back to "
    "running the game night."
)

# --- Game library: (name, min_players, max_players, typical_minutes,
#     type, difficulty, equipment, tags) ---
GAMES = [
    ("Just One", 3, 7, 20, "party", "easy", "cards / paper", "party co-op beginners word"),
    ("Codenames", 4, 12, 30, "party", "easy", "cards or free app", "party competitive word teams"),
    ("Wavelength", 2, 12, 30, "party", "easy", "app or board", "party co-op guessing"),
    ("Telestrations", 4, 12, 30, "party", "easy", "paper + pens", "party drawing beginners"),
    ("Christmas Charades", 4, 20, 20, "party", "easy", "phone timer", "party acting beginners"),
    ("Two Truths & a Lie", 3, 20, 15, "party", "easy", "nothing", "party icebreaker beginners"),
    ("Mafia / Werewolf", 6, 20, 40, "party", "medium", "cards or app", "party social deduction competitive"),
    ("Jackbox Party Pack", 3, 8, 45, "video", "easy", "TV + phones", "video party beginners online"),
    ("Overcooked! 2", 2, 4, 40, "video", "medium", "Switch / PC", "video co-op competitive"),
    ("Mario Kart 8 Deluxe", 2, 8, 40, "video", "easy", "Switch", "video competitive beginners"),
    ("Super Smash Bros. Ultimate", 2, 8, 40, "video", "medium", "Switch", "video competitive"),
    ("Keep Talking and Nobody Explodes", 2, 6, 30, "video", "medium", "PC + manual", "video co-op puzzle online"),
    ("Among Us", 4, 15, 40, "video", "easy", "phones / PC", "video social deduction online"),
    ("Fall Guys", 2, 8, 30, "video", "easy", "PC / console", "video competitive party online"),
    ("Stardew Valley co-op", 2, 4, 60, "video", "easy", "PC / Switch", "video co-op chill online"),
    ("It Takes Two", 2, 2, 60, "video", "medium", "PC / console", "video co-op"),
    ("Hades run relay", 2, 8, 45, "video", "hard", "PC / Switch", "video roguelike relay competitive"),
    ("Slay the Spire draft race", 2, 6, 50, "video", "hard", "PC", "video roguelike competitive"),
    ("Dota 2 custom lobby", 4, 10, 60, "video", "hard", "PCs", "video competitive online"),
    ("Overwatch 2 custom games", 4, 10, 45, "video", "medium", "PC / console", "video competitive online"),
    ("Minecraft build battle", 2, 12, 50, "video", "easy", "PC / console", "video co-op creative online"),
    ("Gartic Phone", 4, 30, 25, "video", "easy", "phones / browser", "video party drawing online beginners"),
    ("Catan", 3, 4, 75, "board", "medium", "board game", "board competitive strategy"),
    ("Ticket to Ride", 2, 5, 45, "board", "easy", "board game", "board beginners strategy"),
    ("Pandemic", 2, 4, 45, "board", "medium", "board game", "board co-op strategy"),
    ("The Crew", 3, 5, 30, "board", "medium", "card game", "board co-op cards"),
    ("Hanabi", 2, 5, 25, "board", "medium", "card game", "board co-op cards"),
    ("Exploding Kittens", 2, 5, 15, "board", "easy", "card game", "board party cards beginners"),
    ("Uno", 2, 10, 20, "board", "easy", "card deck", "board party cards beginners"),
    ("Secret Hitler", 5, 10, 45, "board", "medium", "board game", "board social deduction competitive"),
    ("Avalon", 5, 10, 30, "board", "medium", "card game", "board social deduction competitive"),
    ("Host-made trivia quiz", 3, 20, 25, "party", "easy", "phone / slides", "party trivia beginners online"),
    ("Gingerbread house contest", 2, 12, 40, "party", "easy", "kits / biscuits", "party creative christmas beginners"),
    ("White Elephant gift steal", 4, 20, 30, "party", "easy", "wrapped gifts", "party christmas gift"),
    ("Karaoke battle", 3, 20, 40, "party", "easy", "TV / phone app", "party music beginners"),
]

WORD_NUM = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6,
            "两": 2, "二": 2, "三": 3, "四": 4, "五": 5, "六": 6}


PREF_VOCAB = [("co-op", "co-op"), ("coop", "co-op"), ("cooperative", "co-op"),
              ("合作", "co-op"), ("party", "party"), ("派对", "party"),
              ("competitive", "competitive"), ("对抗", "competitive"),
              ("竞争", "competitive"), ("video", "video"), ("switch", "video"),
              ("board", "board"), ("桌游", "board"), ("strategy", "strategy"),
              ("策略", "strategy"), ("trivia", "trivia"), ("drawing", "drawing"),
              ("画画", "drawing")]
NEG_RE = re.compile(
    r"(\bdoesn'?t\b|\bdoes not\b|\bdon'?t\b|\bdo not\b|\bdidn'?t\b|\bnot\b|"
    r"\bno\b|\bnever\b|\bhates?\b|\bdislikes?\b|\bavoid\b|\bisn'?t into\b|"
    r"\baren'?t into\b|不喜欢|不要|讨厌|别|不想|不爱|没兴趣)")


def parse_preferences(text):
    """Likes/dislikes with negation: 'doesn't like competitive' -> dislike."""
    t = " " + text.lower() + " "
    likes, dislikes = [], []
    for kw, tag in PREF_VOCAB:
        start = 0
        while True:
            i = t.find(kw, start)
            if i < 0:
                break
            # negation in the clause just before the keyword (or right after
            # Chinese-style "竞争类游戏不要")
            before = t[max(0, i - 32):i]
            after = t[i + len(kw):i + len(kw) + 10]
            clause = re.split(r"[,;.，。；、]|\bbut\b|但是|但", before)[-1]
            negated = bool(NEG_RE.search(clause)) or bool(
                re.search(r"^\s*(类|游戏|games?)?\s*(不要|不喜欢|讨厌)", after))
            target = dislikes if negated else likes
            if tag not in target:
                target.append(tag)
            start = i + len(kw)
    likes = [x for x in likes if x not in dislikes]
    return likes, dislikes


def explicit_current_players(text):
    """'now 4 players' / 'we're 4' / '剩下4人' - current count, authoritative."""
    t = text.lower()
    # Unit after the number is validated: "only 90 minutes" / "只剩90分钟"
    # is remaining TIME, never a player count.
    m = (re.search(r"(?:now|currently|down to|left with|we(?:'re| are)(?: now)?|"
                   r"it(?:'s| is)(?: now)?|only)\s*(\d+)\s*"
                   r"(?:players|people|friends|guests|of us)\b", t)
         or re.search(r"(?:now|currently|down to|left with|we(?:'re| are)(?: now)?|"
                      r"it(?:'s| is)(?: now)?)\s*(\d+)\b"
                      r"(?!\s*(?:minutes?|mins?|hours?|hrs?|dollars?|bucks?|%))", t)
         or re.search(r"(?:剩下|只剩|现在|目前)(?:还有)?\s*(\d+)\s*"
                      r"(?:个人|个朋友|人|位|朋友|个(?!\s*(?:小时|分钟|美元)))", text)
         or re.search(r"(\d+)\s*(?:个)?人(?:了|啦)", text))
    if m:
        return max(2, min(40, int(m.group(1))))
    return None


def parse_party(text):
    """Deterministic tool: extract structured party conditions (EN + basic 中文)."""
    t = " " + text.lower() + " "
    out = {}
    explicit = explicit_current_players(text)
    if explicit:
        out["players"] = explicit
        out["players_explicit"] = True
    else:
        m = re.search(r"(\d+)\s*(?:friends|people|players|guests|个朋友|位朋友|人|位)", t)
        if m:
            out["players"] = max(2, min(40, int(m.group(1))))
    m = re.search(r"(\d+(?:\.\d+)?)\s*(?:hours?|hrs?|小时)", t)
    if m:
        out["hours"] = max(0.5, min(10.0, float(m.group(1))))
    else:
        m = re.search(r"(\d+)\s*(?:minutes?|mins?|分钟)", t)
        if m:
            out["hours"] = max(0.5, int(m.group(1)) / 60)
    m = (re.search(r"\$\s*(\d+(?:\.\d+)?)", t)
         or re.search(r"(?:每人|人均)\s*(\d+(?:\.\d+)?)", text)
         or re.search(r"(\d+(?:\.\d+)?)\s*(?:each|per person)", t))
    if m:
        out["budget_per_person"] = max(0.0, float(m.group(1)))  # $0 stays $0
    out["online"] = bool(re.search(r"online|线上|远程|discord|zoom", t))
    m = (re.search(r"(\d+|one|two|three|four|five)\s*beginners?", t)
         or re.search(r"(\d+|[两二三四五])\s*个?新手", text))
    if m:
        out["beginners"] = WORD_NUM.get(m.group(1), None) or int(m.group(1))
    elif re.search(r"beginner|新手", t):
        out["beginners"] = 1
    out["likes"], out["dislikes"] = parse_preferences(text)
    out["phone_only"] = bool(re.search(
        r"only (?:has|have|got)? ?an? ?(?:smartphone|mobile phone|phone)|"
        r"(?:smartphone|mobile phone|phone)s? only|mobile only|"
        r"only (?:smartphones|mobile phones|phones)\b|"
        r"只有(?:一[部台个])?(?:智能)?手机|只能用(?:智能)?手机", t))
    m = re.search(r"(?:secret santa|礼物交换|抽签)\s*[:：]\s*([^\n.;。]+)", text, re.I)
    names = []
    if m:
        names = [n.strip() for n in re.split(r",|、|，|\band\b|和", m.group(1)) if n.strip()]
    out["names"] = list(dict.fromkeys(names))  # dedupe, keep order
    return out


def pick_games(party, slot_minutes=40, limit=5, exclude=()):
    """Deterministic tool: filter + score the game library for this group."""
    players = party.get("players", 6)
    scored = []
    for name, min_p, max_p, mins, gtype, diff, equip, tags in GAMES:
        if name in exclude or not (min_p <= players <= max_p):
            continue
        score = 50
        if party.get("online"):
            score += 25 if "online" in tags else -40
        for like in party.get("likes", []):
            if like in tags or like == gtype:
                score += 18
        for dislike in party.get("dislikes", []):
            if dislike in tags or dislike == gtype:
                score -= 80  # effectively excluded when alternatives exist
        if party.get("phone_only"):
            phone_ok = any(k in equip.lower() for k in
                           ("phone", "browser", "app", "nothing", "paper"))
            score += 30 if phone_ok else -45
        if party.get("beginners"):
            score += 20 if diff == "easy" else (-25 if diff == "hard" else -5)
            if "beginners" in tags:
                score += 10
        score -= abs(mins - slot_minutes) * 0.35
        scored.append((round(score), name, gtype, diff, equip, mins, min_p, max_p))
    scored.sort(key=lambda x: (-x[0], x[1]))
    return [
        {"name": n, "score": s, "type": ty, "difficulty": d, "equipment": e,
         "typical_minutes": mi, "players": f"{lo}-{hi}"}
        for s, n, ty, d, e, mi, lo, hi in scored[:limit]
    ]


def allocate(total_minutes, weights):
    """Integer blocks summing EXACTLY to total, each >= 5 min when possible."""
    n = len(weights)
    base = 5 if total_minutes >= 5 * n else 1
    rest = total_minutes - base * n
    wsum = sum(weights)
    raw = [rest * w / wsum for w in weights]
    mins = [base + int(x) for x in raw]
    left = total_minutes - sum(mins)
    order = sorted(range(n), key=lambda i: -(raw[i] - int(raw[i])))
    i = 0
    while left > 0:
        mins[order[i % n]] += 1
        left -= 1
        i += 1
    return mins


def schedule_blocks(total_minutes, has_gift):
    """Deterministic tool: exact-minute run sheet; no gift block without names."""
    defs = [("warm-up party game", 0.15), ("main game", 0.40)]
    if has_gift:
        defs.append(("Secret Santa reveal + snack break", 0.15))
        defs += [("second game / co-op finale", 0.20), ("wrap-up + awards", 0.10)]
    else:
        defs += [("snack break", 0.10), ("second game / finale", 0.25),
                 ("wrap-up + awards", 0.10)]
    mins = allocate(total_minutes, [w for _, w in defs])
    blocks, start = [], 0
    for (label, _), m in zip(defs, mins):
        blocks.append(f"{start}-{start + m} min: {label} ({m} min)")
        start += m
    return blocks


def secret_santa_draw(names):
    """Deterministic tool: rotation pairing after shuffle - nobody draws
    themselves, duplicates removed, no rejection loop."""
    names = list(dict.fromkeys(n.strip() for n in names if n.strip()))
    if len(names) < 2:
        return None
    order = names[:]
    random.shuffle(order)
    return [(order[i], order[(i + 1) % len(order)]) for i in range(len(order))]


def replan(text, party):
    """Deterministic tool: emergency replanning mid-night.

    Detects people dropping out / less time left and computes a revised
    remaining schedule with games re-filtered for the new group size.
    """
    t = text.lower()
    dropped = re.search(
        r"(\d+|one|two|three|four)\s*(?:people|friends|guests|players|人)?\s*"
        r"(?:dropped|left|cancelled|canceled|can't come|cannot come|not coming|不来了|走了|临时不来)",
        t) or re.search(r"(?:有人|两个人|2个人).{0,4}(?:不来|走了)", text)
    less_time = re.search(
        r"(?:only|just|剩下?|只有)\s*(?:have|got|left)?\s*(\d+(?:\.\d+)?)\s*(hours?|hrs?|小时|minutes?|mins?|分钟)",
        t)
    boring = bool(re.search(r"boring|无聊|不好玩|冷场", t))
    if not (dropped or less_time or boring):
        return None
    out = {"emergency": True}
    players = party.get("players", 6)
    explicit = explicit_current_players(text)
    if explicit:
        # Authoritative current count: never subtract dropouts again.
        players = explicit
        out["players_now"] = players
        if party.get("names"):
            out["secret_santa_warning"] = (
                "Draw may include people who left; ask host before reshuffling.")
    elif dropped:
        n = None
        if dropped.lastindex:
            n = WORD_NUM.get(dropped.group(1))
            if n is None:
                try:
                    n = int(dropped.group(1))
                except (TypeError, ValueError):
                    n = None
        if n is None:
            n = 2
        players = max(2, players - n)
        out["players_now"] = players
        out["dropped"] = n
        if party.get("names"):
            out["secret_santa_warning"] = (
                "Draw may include people who left; ask host before reshuffling.")
    remaining = None
    if less_time:
        val = float(less_time.group(1))
        remaining = int(val * 60) if less_time.group(2) in ("hour", "hours", "hr", "hrs", "小时") else int(val)
        out["minutes_left"] = remaining
    if dropped and explicit:
        n = None
        if dropped.lastindex:
            n = WORD_NUM.get(dropped.group(1))
            if n is None:
                try:
                    n = int(dropped.group(1))
                except (TypeError, ValueError):
                    n = None
        out["dropped"] = n if n is not None else 2
    if party.get("dislikes"):
        out["dislikes"] = party["dislikes"]
    if party.get("phone_only"):
        out["phone_only"] = True
    if boring:
        out["swap_current_game"] = True
    new_party = dict(party, players=players)
    out["revised_game_picks"] = pick_games(new_party, slot_minutes=30, limit=4)
    if remaining:
        out["revised_remaining_schedule"] = schedule_blocks(
            remaining, bool(party.get("names")))
    return out


def tool_results(text):
    """Run the deterministic tools on the user's message; return a prompt block."""
    party = parse_party(text)
    lines = []
    if party.get("players") or party.get("hours") or "budget_per_person" in party:
        numbers = dict(party)
        if party.get("players") and "budget_per_person" in party:
            numbers["total_budget"] = round(
                party["players"] * party["budget_per_person"], 2)
            total = numbers["total_budget"]
            numbers["budget_split"] = {
                "snacks": round(total * 0.40, 2), "drinks": round(total * 0.30, 2),
                "prize": round(total * 0.20, 2),
                "reserve": round(total - round(total * 0.40, 2)
                                 - round(total * 0.30, 2)
                                 - round(total * 0.20, 2), 2)}
        if party.get("hours"):
            total_min = int(party["hours"] * 60)
            numbers["total_minutes"] = total_min
            numbers["schedule_blocks"] = schedule_blocks(
                total_min, len(party.get("names", [])) >= 2)
        lines.append(
            f"Computed plan numbers (trust these, do not recompute): {numbers}")
        lines.append(
            "Game picks from library tool (recommend from these, explain why): "
            f"{pick_games(party)}")
    draw = secret_santa_draw(party.get("names", []))
    if draw:
        pairs = "; ".join(f"{g} -> {r}" for g, r in draw)
        lines.append(
            "Secret Santa draw already executed by tool (reveal privately, "
            f"one person at a time): {pairs}")
    revised = replan(text, party)
    if revised:
        lines.append(
            "EMERGENCY REPLAN computed by tool (present as the new plan): "
            f"{revised}")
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
