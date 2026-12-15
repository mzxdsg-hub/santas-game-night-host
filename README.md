# Santa's Game Night Host

**You bring the friends. I'll run the night.**

An AI host you hire to run your whole Christmas game night — not just plan
it. Describe your group in one sentence ("6 friends, starts 7pm, 3 hours,
$15 each, in person, we love co-op and party games, two beginners, Secret
Santa: Ann, Ben, Cara, Dan") and it commits to the schedule, the games, the
budget and the draw — then hosts live and replans when reality happens:
two people drop out, time runs short, a game falls flat.

Built for the Merry Shipmas Fetch.ai / ASI:One challenge
("Build an AI Agent That Gets Hired").

## What it does

- **One-sentence intake** — natural language (English + basic 中文) parsed
  into players, duration, budget, start time, online/in-person, beginners,
  tastes and Secret Santa names. Scenario presets: family, friends, office,
  online.
- **Real game library** — 40 games (party / board / video / co-op) scored
  deterministically by player count, slot length, tastes, beginners and
  online play, each pick with a "why this fits" explanation and a Swap
  button for the next-best option.
- **Interactive run sheet** — timeline with clock times, blocks that sum
  exactly to your night, per-block game cards you can swap without
  regenerating everything.
- **Exact budget** — snacks/drinks/prize/reserve bars summing to the cent,
  editable shopping checklist with over-budget warning. $0 works too
  (potluck mode). Gift budget stays personal, separate from party budget.
- **Private Secret Santa** — no public pair list: each person taps Reveal,
  confirms it's them, and sees only their receiver. Reshuffle anytime.
- **Live hosting mode** — round display, countdown timer (pause/resume),
  two-team scoreboard, and emergency buttons: *2 people dropped* /
  *Only 90 min left* / *Game is boring* deterministically replan the
  remaining night — completed blocks kept, games re-filtered for the new
  group size, remaining time rescaled exactly, Secret Santa impact flagged.
- **Share it** — copy a share link (plan encoded in the URL), download a
  calendar `.ics`, or copy a ready-to-send invitation card.

## How it works

The model understands, recommends and explains; deterministic tools do the
computing — game-library scoring, exact schedule/budget math, the draw, and
emergency replanning. The web demo runs the same tools client-side in your
browser; the full conversational agent runs as a Fetch.ai Agentverse Hosted
Agent implementing the Agent Chat Protocol (ACP), discoverable and usable
inside ASI:One. Agentverse injects the model credentials
(`ASI1_BASE_URL` / `ASI1_API_KEY`), so no key is needed.

## Try it now (no setup — the agent is already live)

**Fastest: the live demo** —
<https://mzxdsg-hub.github.io/santas-game-night-host/> — describe your
night, hit **Plan my night**, then **Start hosting**. No account needed.

**Full agent on ASI:One (about 1 minute):**

1. Open [asi1.ai](https://asi1.ai/) and sign in.
2. Search for **Santa's Game Night Host** (handle
   `@santas-game-night-ho`) and open the agent. It is already hosted on
   Agentverse (Active, ASI Available) — you do **not** need to create
   your own agent or paste any code.
3. Send: `6 friends, starts 7pm, 3 hours, $15 each, in person, we love
   co-op and party games, two beginners, Secret Santa: Ann, Ben, Cara, Dan`
4. Mid-night, try: `Help — 2 people dropped and we only have 90 minutes
   left` and watch it replan the rest of the night.

## Self-host (developers only)

1. Create a Hosted Agent on [Agentverse](https://agentverse.ai/).
2. Paste `fetch-agent-prototype.py` into the editor and start the agent.
3. Enable the Agent Chat Protocol so it is discoverable on
   [ASI:One](https://asi1.ai/).

## Why hire it

Planning a game night means juggling player counts, game lengths, budgets
and a gift draw across five group chats — and re-juggling when someone
cancels at 6:45. This agent takes that job: one sentence in, a night that
runs itself out. You bring the friends. It runs the night.
