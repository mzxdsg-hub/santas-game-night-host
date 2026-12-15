# Santa's Game Night Host

**You bring the friends. I'll run the night.**

- ▶️ **Live demo (no setup):** <https://mzxdsg-hub.github.io/santas-game-night-host/>
- 🤖 **Hire the agent on ASI:One:** search **Santa's Game Night Host**
  (handle `@santas-game-night-ho`) at [asi1.ai](https://asi1.ai/) — it is
  already hosted on Agentverse (Active, ASI Available). No need to create
  your own agent or paste any code.

An AI host you hire to run your whole Christmas game night — not just plan
it. Describe your group in one sentence and it commits to the schedule,
the games, the budget and the Secret Santa draw — then **remembers the
party across the conversation and replans live** when reality happens:
people drop out, time runs short, the console disappears, a game falls
flat.

Built for the Merry Shipmas Fetch.ai / ASI:One challenge
("Build an AI Agent That Gets Hired").

## Try it now

**Fastest: the live demo** —
<https://mzxdsg-hub.github.io/santas-game-night-host/> — describe your
night, hit **Plan my night**, then **Start hosting**. No account needed.

**Full agent on ASI:One (about 1 minute):**

1. Open [asi1.ai](https://asi1.ai/) and sign in.
2. Search for **Santa's Game Night Host** (`@santas-game-night-ho`) and
   open the agent.
3. Send the five messages in the walkthrough below, one at a time, and
   watch the state carry over.

## The demo scenario: a party that changes mid-conversation

```text
1. 8 players, 3 hours, $15 each, two beginners, we love co-op games,
   Secret Santa: Ann, Ben, Cara, Dan
   → 8 players · 180 min · $120 total · draw created

2. Two people dropped out, only 1 hour 30 minutes left,
   we don't like competitive games
   → 6 players · 90 min · $90 · games re-filtered, draw kept as-is

3. We have no console — everyone only has a smartphone
   → same 6 / 90 min / $90 / tastes, picks re-filtered to phone-playable
     games only ("TV + phones" titles are excluded, "TV or phone app" stay)

4. Swap the main game, don't start over
   → plan, budget, tastes and draw all preserved

5. Start over — 4 players, 2 hours, $10 each
   → 4 players · 120 min · $40 · old roster, tastes and constraints cleared
```

## Multi-turn state & dynamic replanning

This is a stateful task agent, not a one-shot text generator. Per sender,
it keeps a session state (in memory, expiring after 6 hours of inactivity)
and merges every message into it:

- **Inheritance** — later messages only state what changed ("only
  smartphones now"); players, time, budget, tastes, beginners and the
  Secret Santa roster carry over.
- **Change math, in priority order** — an explicit current count
  ("we're now 6 players") beats an explicit remaining count ("we have
  6 players left"), which beats a dropout count ("2 players left the
  party" → subtract from the stored count). Time and budget rescale
  exactly ($15 × 8 = $120 → $15 × 6 = $90).
- **Constraint removal** — "no gift exchange", "we have a console again"
  and "no beginners" each drop just that one constraint; the party stays.
- **Reset** — "start over" / "new party" / 重新开始 clears the whole
  state before applying the new party. Guarded against false positives:
  "suggest a new party game" and "don't start over" do **not** reset.
- **Stable draw** — changing time, headcount or devices never silently
  reshuffles an existing Secret Santa draw; it is flagged for the host
  instead.

## How it works: model vs. deterministic tools

The LLM understands, recommends and explains; deterministic Python tools
do the computing, so numbers never depend on the model free-styling:

- **Tools:** natural-language parsing (English + basic 中文), session-state
  merging, game-library scoring with hard filters (player count, online,
  phone-only equipment, $0 budget), exact schedule/budget arithmetic, the
  no-self-draw Secret Santa, and emergency replanning.
- **Model:** conversation, judgement calls, and presenting tool results
  as a run sheet you can actually follow.

The agent runs as a Fetch.ai Agentverse Hosted Agent implementing the
Agent Chat Protocol (ACP), discoverable and usable inside ASI:One.
Agentverse injects the model credentials (`ASI1_BASE_URL` /
`ASI1_API_KEY`), so no key is needed.

The web demo is a companion front-end running a similar deterministic
implementation client-side in your browser (45-game library, interactive
timeline, live hosting mode, private pass-the-phone reveal, share links,
calendar export). The two implementations share the design and parsing
rules but are not identical code — the agent's library has 35 games and
its state lives in the conversation.

## What the web demo adds

- **One-sentence intake** with scenario presets (family / friends /
  office / online) and a visible decision trace.
- **Interactive run sheet** — clock-time timeline summing exactly to your
  night, per-block game cards with "why this fits" and Swap.
- **Exact budget** — snacks/drinks/prize/reserve bars, editable shopping
  checklist, over-budget warning; $0 potluck mode works.
- **Private Secret Santa** — pass-the-phone reveal, no public pair list.
- **Live hosting mode** — countdown, scoreboard, and emergency buttons
  (people dropped / time short / game boring) with before/after replan
  and undo.
- **Share it** — read-only share link (plan encoded in the URL, draw not
  reshuffled for guests), calendar `.ics`, invitation card.

## Self-host (developers only)

1. Create a Hosted Agent on [Agentverse](https://agentverse.ai/).
2. Paste `fetch-agent-prototype.py` into the editor and start the agent.
3. Enable the Agent Chat Protocol so it is discoverable on
   [ASI:One](https://asi1.ai/).

## Why hire it

Planning a game night means juggling player counts, game lengths, budgets
and a gift draw across five group chats — and re-juggling when someone
cancels at 6:45. This agent takes that job and keeps it all night: one
sentence in, a night that runs itself out. You bring the friends. It
runs the night.
