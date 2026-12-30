# Stage 4: the plan

Nothing here is built yet. [PLAN.md](PLAN.md) holds the idea; this is how to get there.

## What you get

You say what you want. Mnemosyne comes back with a short plan: the pieces, their order, and every real choice with two answers, **what you would probably pick** and **what it recommends**. You approve it, change it or turn it down. Then agents do the pieces, and you watch them on the page.

```
 you: "add login"
        │
        ▼
 ┌─────────────┐   looks up: what was decided before,
 │    PLAN     │   how you like to work, what is unfinished
 └──────┬──────┘
        ▼
   you approve  ◄── nothing starts before this
        │
   ┌────┴─────┬───────────┐
   ▼          ▼           ▼
 agent 1    agent 2     agent 3     each in its own copy of the project
   └────┬─────┴───────────┘
        ▼
   you review  ◄── nothing is merged before this
        │
        ▼
  how it turned out is remembered, so the next plan is better
```

## Who does the thinking

Second Self contains no AI model and should stay that way. The agent you are talking to writes the plan. Second Self gives it what it needs, checks the plan, keeps it, and remembers your answer. This needs no new dependency and no second bill.

## The steps

Each step is useful by itself. The next one starts only when the one before works.

### Step 0. Find out whether memory makes better plans

In stage 3 we built first and measured later, and the first version turned out not to help. This time the test comes first.

- Take 10 real goals from your own projects.
- A fresh Claude plans each one twice: once with Second Self, once without.
- You see both without knowing which is which, and pick the one you would approve.

**Go on if** you pick the plan with memory at least 8 out of 10 times. By pure luck that happens about 1 time in 18. Otherwise the way plans are made has to change first.

### Step 1. Plan and approve

- An agent can hand in a plan. Second Self refuses one with missing parts: each piece needs a goal, the files it touches, and how to tell it is done.
- It lists earlier decisions that seem related, so the agent has to say where the plan goes against one.
- A new **Plans** view on the page shows each plan. Approve, change or turn down, with a reason if you like.
- Questions of taste are always asked, never guessed. Stage 3 showed that it cannot predict those.

**It works when** you approve 17 of 20 plans without changes. Today, when an agent marks one option as recommended, you take it 12 out of 15 times (80%). A whole plan is harder to get right than one option, but less than that would be no progress.

### Step 2. Hand out the work

- **Start** on an approved plan opens one Claude Code agent per piece. Each works in its own copy of the project (a git worktree), so they cannot overwrite each other.
- Each agent is told its piece, the decisions that matter for it, how you like to work, and when to stop.
- Pieces that touch the same files run one after another. At most two agents run at once, unless you allow more.
- Agents keep the normal permission questions. One that needs an answer waits, and the **Now** view says so.
- Every piece ends as a branch for you to review.

**It works when** 8 of 10 pieces are merged with no more than small corrections.

### Step 3. Earn independence

- Second Self remembers how things turned out: kept, reworked or undone.
- It keeps score for each kind of decision, such as "how to split code" or "which library".
- When 9 of its last 10 guesses of one kind were right, it asks whether it may decide that kind alone. You can take that back at any time.

**Never alone:** deleting, spending, publishing, contacting people, and taste.

## How it fits the code

A new area, `direction/`, with the same layers as the others.

| Layer | Holds |
| --- | --- |
| `domain/models` | `Plan`, `Piece`, `Fork` (a choice with both answers), `Outcome` |
| `domain/ports` | `PlanRepository`, and from step 2 `AgentStarter` |
| `application/use_cases` | `propose_plan`, `answer_plan`, `see_plans`, later `start_piece`, `note_outcome` |
| `infrastructure` | the database (one new step), and Claude Code as the first `AgentStarter` |

## What could go wrong

| Risk | What guards against it |
| --- | --- |
| An agent approves its own plan | Agents get no tool for approving, only you can, on the page. An agent allowed to run any command could still get around that, so every approval is listed with its time |
| It uses up your Claude plan | Nothing starts by itself, few agents run at once, and the page shows what is about to start |
| Text from an old chat steers a new agent | Memory is passed on as information, never as instructions, as it is today |
| A copy of a project is taken for a new project | Today it is: a worktree of Rhea counts as its own project. Step 2 begins by fixing that |
| Claude Code changes how agents are started | Only one file, the `AgentStarter`, knows how |

## What it leaves out

Starting agents other than Claude Code, merging or pushing by itself, and a chat window of its own.

## For you to decide

1. **May Second Self start Claude agents?** Needed from step 2. Today's rule says "the product sends nothing anywhere", and an agent it starts does send your code to Claude, just as when you start one yourself. *Recommended: yes, but only when you press Start.*
2. **Does stage 3 count as done?** Its test in PLAN.md is predicting your choices, which it fails for taste. What it does well is making agents work your way, 96% against 48%. *Recommended: yes, and write in PLAN.md that taste is always asked.*
