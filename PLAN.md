# Second Self: the plan

## The idea

Second Self is a memory of one developer and their work, which any AI agent can plug into.

The agent that keeps this memory is called **Mnemosyne**, after the Greek goddess of memory. At first it only remembers. In time it directs other agents too.

A new agent that connects to it already knows who it is working with, what is being built right now, what was decided and why. It does not need to be told again.

It is also the place where the developer talks to their agents. The editor stays for the code; the conversation happens here, next to the memory.

## Why build it

**Every new agent starts from zero.** Each session begins with the same explaining: what the project is, what was tried, what was decided, how the developer likes things done. The knowledge exists, but it is stuck in old chats that no agent reads.

**Giving an agent everything is not the answer.** Old, unrelated work gets in the way of the task at hand. People do not think about every project they have ever done while fixing today's bug. They hold what matters now, and remember the rest when something brings it back.

**Agents do not learn the person.** A developer makes hundreds of small choices that show how they think. Today those choices are lost when the session ends, so the same corrections are made again and again.

Second Self is meant to fix all three: carry the context, keep it relevant, and learn the person behind it.

## What it should feel like

**Starting fresh.** You open a new session and ask "what am I working on?" The answer is right, without any explaining.

**Moving on.** You build a feature for a few days, test it, and start another one. The new feature gets the attention. The old one steps back without being lost.

**Juggling.** You work on two or three things at once. Mnemosyne keeps them all close, and does not mix them up.

**Remembering.** Weeks later you ask how that first feature worked. Mnemosyne finds it, including why it was done that way, and it is fresh again.

**One place to talk.** You open Second Self, not a chat panel in the editor. Every project and every conversation is there, and each one starts out knowing you.

**Being reminded.** You left a question unanswered two weeks ago. When you come back to that project, it is brought up without you asking.

**Being known.** You face a choice, and the agent already knows what you would probably pick. It also tells you when it thinks a different option is better.

## How the memory behaves

Work moves through layers, the way human memory does.

| Layer | What is in it | What a new agent sees |
| --- | --- | --- |
| **You** | Character, taste, how you decide | Always |
| **Active** | What you are working on now, which may be several things | The detail |
| **Recent** | What you have stepped away from | One line each |
| **Archive** | Everything older | Nothing, until it is searched for |

These rules hold everywhere:

1. **Attention decides, not the calendar.** Work fades because you moved on to something else, not because days passed. A holiday makes nothing fade.
2. **Unfinished work holds on.** Something left broken or half done stays closer than something completed.
3. **Several things can be active.** Multitasking is normal, not a mistake to correct.
4. **A detour is not a departure.** A quick fix elsewhere does not push the main work away.
5. **Nothing is thrown away.** Memories move further off. They can always come back.
6. **When unsure, keep it, or ask.** Mnemosyne does not pretend to know that something is finished.
7. **It adjusts to the person.** If you keep reaching for things that faded, it fades them more slowly.

## Knowing the developer

A **decision** belongs to the work it was made for: "we used Postgres for login." It fades with that work and can be found again.

**Character** belongs to the person: "prefers proven tools over new ones." It never fades with a project, but it has to be earned. One remark made in a hurry is not a trait. It needs to show up several times, and you can always see it, correct it or delete it.

Mnemosyne learns only from what you said and did. It never learns from its own guesses, or its mistakes would grow into beliefs about you.

## Becoming the architect

The long-term goal is for Mnemosyne to direct other agents the way you would.

A good architect is not an echo. For a real choice it gives two answers, kept apart: **what you would probably pick**, and **what it recommends**. It also speaks up when a new idea conflicts with an earlier decision. To learn judgment and not just habit, it remembers how decisions turned out.

It earns independence one kind of decision at a time:

1. **Watch.** It guesses quietly while you decide.
2. **Suggest.** It recommends, and you approve.
3. **Act.** It decides and keeps a record, once its guesses have proved right often enough.

Deleting, spending, publishing and contacting people always need your approval.

## The stages

Each stage is useful by itself, and each one has to work before the next begins.

| Stage | What it gives you | It works when |
| --- | --- | --- |
| **1. Follow the work** | Mnemosyne can tell your tasks apart, and see when you switch, juggle or drift | Replaying your past sessions, its picture of what you were doing matches what really happened |
| **2. Remember** | Layers, search, and a way for agents to connect | A brand-new session correctly answers "what am I working on?", and finds something from weeks ago |
| **3. Know you** | Your preferences and decisions, with the evidence for each | Agents that know you work the way you like far more often than agents that do not |
| **4. Help** | It tells you, and the agent you start, what you left open. It also sees work done outside a chat | Eight of ten things it lists are really still open |
| **5. Talk** | A chat of its own, with your memory beside it, that replaces the one in your editor | Nine out of ten of your messages in a week are typed here |
| **6. Work with others** | People in one group whose agents ask each other, with a lock on every project and a log of every word | Eight of ten questions from a friend's agent get a useful answer without you doing anything |
| **7. Direct** | An architect that plans and hands work to other agents | You approve its suggestions without changes most of the time |

Stage 3 was first meant to predict your choices. It does that no better than an agent that knows nothing about you when it comes to taste, so taste is always asked, never guessed. What it does do is make agents work your way.

More about the later stages is in [STAGE-4.md](STAGE-4.md), [STAGE-5.md](STAGE-5.md), [TEAM.md](TEAM.md) and [STAGE-7.md](STAGE-7.md).

Stage 1 comes first because everything rests on it. If a message is filed under the wrong task, the wrong things are remembered, faded and learned.

## What Second Self is not

- **Not a chat log.** Saving everything is easy. Knowing what matters now is the point.
- **Not a copy of you.** It learns how you choose. It does not replace your judgment.
- **Not a yes-man.** Agreeing with you is not the goal.
- **Not a place your data leaks from.** Memories stay on your own machine, and passwords and keys are never stored. What others get are answers about projects you left open to them, and you can read every one.

## What could go wrong

| Risk | What guards against it |
| --- | --- |
| It mixes up two tasks | Stage 1 is tested on real history before anything is built on it |
| It forgets something you still need | Nothing is deleted, and needing it again slows future fading |
| It learns something false about you | Repeated evidence is required, and you can edit everything it believes |
| It grows too big to finish | Each stage stands alone. Stopping after stage 2 still leaves something useful |

## Still to decide

- Is Second Self only for you, or something other developers could run for themselves?
- Should it cover only coding, or also the thinking and planning you do elsewhere?
- When it is unsure whether you finished something, should it ask right away or wait for a quiet moment?
