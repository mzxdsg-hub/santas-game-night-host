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

## Run / test

1. Create a Hosted Agent on [Agentverse](https://agentverse.ai/).
2. Paste `fetch-agent-prototype.py` into the editor and start the agent.
3. Enable the Agent Chat Protocol so it is discoverable on
   [ASI:One](https://asi1.ai/).
4. Try: `6 people, 3 hours, $15 each, in person. We love Hades and party
   games. Secret Santa: Ann, Ben, Cara, Dan`

## Why hire it

Planning a game night means juggling player counts, game lengths, budgets and
a gift draw across five group chats. This agent does that coordination in one
ASI:One conversation and commits to a concrete plan instead of a list of
options.
