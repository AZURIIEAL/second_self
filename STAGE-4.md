# Stage 4: help with what you are doing

Built on 30 December 2026. [PLAN.md](PLAN.md) holds the idea.

## What you get

A memory that waits to be asked is only half of what you need. This stage makes it speak up: about what you left open, and about work it did not see in a chat.

```
  your chats ──► questions nobody answered ──┐
                                             ├──►  Left open  ──►  the page, for you
  git ──┬──────► changes nobody committed ───┤                └─►  every agent that starts
        │        tests that still fail ──────┘                     in that project
        │
        └──────► what is really committed, and what you did without an agent
```

## How it knows

| What | How |
| --- | --- |
| **A question nobody answered** | A chat ended with a question, and neither that chat nor that work went on. "Shall I commit?" stops counting once everything is committed |
| **Changes nobody committed** | Git says so. What was lying there before your first chat in that project does not count |
| **Failing tests** | They failed the last time they ran anywhere in that project |
| **What you did yourself** | It happened while no agent was at work there |

You have the last word: **Settled** on the page, or `second-self settled <id>`, takes a question away.

## What it was measured on

- **Unfinished work.** Before, it guessed from the chats alone and marked 41 pieces of work as unfinished. Git showed that 3 really were, and 2 of those were being worked on at that moment.
- **Open questions.** 11 of 52 chats ended with a question. 5 only asked to commit something that was committed since, and 6 are left.
- **Your own commits.** It found 3. At first it also claimed 2 that an agent had made from a neighbouring project, so the rule was made stricter.
- **Speaking up.** In an invented shop with one open question about login safety, agents brought it up in 4 of 4 answers where it mattered, and in 0 of 2 haikus. Asked about another file of the shop, they added it as a last line, 2 of 2 times.

**It works when** eight of ten things it lists are really still open. Only you can judge that.

## What it cannot see

- Changes you make by hand while an agent is at work in the same project count as the agent's.
- A question you answered by doing it yourself, outside a chat, stays until you settle it.
- Whatever leaves no trace in a chat or in git.
