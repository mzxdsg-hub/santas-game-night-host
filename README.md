# Santa's Game Night Host

An agent you hire to plan your whole Christmas game night. Tell it how many
players, how long, your budget per person, online or in person, and what your
group already plays — it hands back a minute-by-minute run sheet, 2–3 game
picks that fit your group, a Secret Santa draw, a shopping/snack list inside
budget, and a backup plan if a game flops.

Built for the Merry Shipmas Fetch.ai / ASI:One challenge ("Build an AI Agent
That Gets Hired").

## How it works

- Runs as a Fetch.ai Agentverse Hosted Agent implementing the Agent Chat
  Protocol (ACP), discoverable and usable inside ASI:One.
- Deterministic tools do the real work before the model writes anything:
  - `plan_numbers` parses party size, duration and budget, computes the total
    budget and a minute-by-minute block schedule.
  - `secret_santa_draw` executes the draw itself (nobody draws themselves).
- The ASI:One model (injected by Agentverse as `ASI1_BASE_URL` /
  `ASI1_API_KEY`, no key needed) turns those tool results into the run sheet
  and picks games that fit the group.

## Try it now (no setup — the agent is already live)

**Fastest: the live demo page** —
<https://mzxdsg-hub.github.io/santas-game-night-host/> plans a night in
your browser in 10 seconds, no account needed.

**Full agent on ASI:One (about 1 minute):**

1. Open [asi1.ai](https://asi1.ai/) and sign in.
2. Search for **Santa's Game Night Host** (handle
   `@santas-game-night-ho`) and open the agent. It is already hosted on
   Agentverse (Active, ASI Available) — you do **not** need to create
   your own agent or paste any code.
3. Send: `6 people, 3 hours, $15 each, in person. We love Hades and party
   games. Secret Santa: Ann, Ben, Cara, Dan`
4. You should get back a minute-by-minute run sheet, game picks, a
   Secret Santa draw where nobody draws themselves, and a shopping list
   inside the $90 budget.

## Self-host (developers only)

1. Create a Hosted Agent on [Agentverse](https://agentverse.ai/).
2. Paste `fetch-agent-prototype.py` into the editor and start the agent.
3. Enable the Agent Chat Protocol so it is discoverable on
   [ASI:One](https://asi1.ai/).

## Why hire it

Planning a game night means juggling player counts, game lengths, budgets and
a gift draw across five group chats. This agent does that coordination in one
ASI:One conversation and commits to a concrete plan instead of a list of
options.
