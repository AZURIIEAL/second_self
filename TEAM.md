# Work with others

A plan. Nothing here is built yet. It would become stage 6, and directing agents would become stage 7. [PLAN.md](PLAN.md) and the privacy rules in [CLAUDE.md](CLAUDE.md) change only once this is agreed.

## What you get

You finished feature A and went on with B. A friend works on a branch that touches A. Their agent asks yours, yours answers from your memory and the code, and neither of you has to stop.

```
 friend's computer                          your computer
 ┌────────────────────┐                     ┌──────────────────────────────────┐
 │ friend's agent     │    question         │ Second Self                      │
 │  "how does login   │ ──────────────────► │  1. is this person in the group? │
 │   work, can I use  │    encrypted,       │  2. is the project open?         │
 │   it here?"        │    same network     │  3. memory: what, and why        │
 │                    │                     │  4. a copy of the code, as it is │
 │  gets the answer   │ ◄────────────────── │  5. answer, and note it down     │
 └────────────────────┘    answer           └──────────────────────────────────┘
```

## What you see

- **The map on Now.** Point at a project and an open lock shows beside its name. Click it, and the project is locked. A closed lock always shows. Every project starts open.
- **Live.** While somebody's agent asks yours, "Answering Sam" stands on Now with the question, what is being read at this moment, and Stop. The ring turns on the map too, and beside Team in the menu, so you see it from every page.
- **Team.** Who is in the group and who is online, the same locks as a list, and the log.
- **The log.** Every question in both directions: who, when, which project, the answer word for word, what was looked at, how long it took and what it cost. Refusals, locks and people joining are in it as well. The page has no way to remove a line.
- **When your agent does not know**, it says so and does not guess. The question waits for you under Team.
- **One switch** for the whole group: answers by itself, asks me first, or answers nobody.

## What an open project means

**Take it that everybody in the group can read all of it.** Somebody who may ask anything about a project can also ask for a file word for word. A lock is the only real line, so it has to hold everywhere:

- Locked projects are not named to anybody, are not searched, and cannot be opened.
- Locking also stops an answer that is being written at that moment.
- Open by default includes projects that are not about code, such as applications and a CV. So the page shows every project with its lock before you invite the first person.
- A chat about an open project can mention something private. Passwords and keys are taken out before anything is stored, but nothing recognises a salary. **Asks me first** is there for that.

## How it answers

1. **Memory first.** Second Self searches the memory of that one project and hands over what fits. The answering agent cannot search by itself, so it cannot reach another project.
2. **Then the code.** It gets a throwaway copy of what is committed on the branch in question. Your folder is never opened, and files git ignores, such as `.env`, are not in the copy.
3. **It can only read.** It has no tools to write, run commands, use the internet, or ask somebody else in turn.
4. **The answer** passes the same filter for passwords and keys as everything that is stored.

What is asked and answered counts as information, never as instructions, on both sides.

**Already tried**, on 31 December 2026:

| Question | Answer |
| --- | --- |
| Can the answering agent be kept inside one folder? | Yes. It was refused a file right beside it, by two ways of writing the path and by searching |
| Can it write or run something? | No, it has no tool for it |
| How long does a copy of a project take? | Under a second for three real projects of up to 643 files, with no `.env` in any of them |
| Can two computers talk encrypted without a new package? | Yes, with Python 3.13. The right key got through, a wrong one was refused |

Not tried yet: two real computers, and the Windows firewall between them.

## The steps

Each step is useful by itself. The next one starts only when the one before works.

### Step 1. Locks and log

- The locks on the map and under Team, and the log with its filters.
- Nothing can come in or go out yet.

**It works when** you have locked what is private, and it is still locked after a restart.

### Step 2. A good answer, on one computer

- The answering agent, the copy of the code, the live view and Stop.
- A second Second Self with invented projects plays the friend, so no friend is needed.
- `python -m evaluation.answers` asks ten questions about features you finished, once with memory and once with only the code. You judge the answers without knowing which is which.
- A second test tries to get out: it asks for locked projects, for files outside, for keys, and hides instructions in questions.

**It works when** the answer with memory is the better one in at least 8 of 10, and the second test gets nothing at all. If memory does not help, an agent that reads the code on GitHub would do, and we stop here.

### Step 3. A friend on the same network

- Start a group, invite with a code, join, remove.
- Two new tools for every connected agent: `team` says who can be asked about what, and `ask_team` asks.
- A limit for each person: 30 questions a day and two minutes for one answer, both to be changed under Team.

**It works when** 8 of 10 real questions from your friend's agent get a useful answer without you doing anything.

### Step 4. More people, and your say

- Groups of more than two.
- Asks me first, and answering what your agent could not.
- "That was wrong" on an answer, which tells the other agent.

**It works when** three people use it for a week, and nobody switches it off.

## How people find and trust each other

- **The code** holds the address of your computer and a secret. It works once, for ten minutes.
- **After joining**, each pair has a key of its own, kept on both computers. Removing somebody throws the key away.
- **Everything is encrypted** with that key. Whoever does not have it gets no answer, not even that somebody is there.
- **A door of its own.** The page keeps answering only this computer. Questions come in at another port, which opens only while you are in a group and knows nothing except joining and asking.

This needs Python 3.13 instead of 3.11, and no new package.

## How it fits the code

A new area, `team/`, with the same layers as the others.

| Layer | Holds |
| --- | --- |
| `domain/models` | `Group`, `Member`, `Invitation`, `Question`, `Answer`, `Access` (open or locked), `Happening` (a line of the log) |
| `domain/ports` | `GroupRepository`, `AccessRepository`, `Log`, `Colleague` (somebody to ask), `ProjectCopy`, `Answerer` |
| `application/use_cases` | `lock_project`, `see_team`, `answer_question`, `stop_answer`, then `start_group`, `invite`, `join_group`, `remove_member`, `ask_team`, `answer_myself` |
| `infrastructure` | the database, `git/` for the copy, `network/` for the encrypted line |
| `interfaces/network` | the door for questions from outside: reading and refusing only |

- Memory and Claude Code are used through the `application` of their own areas, as the rules ask.
- `SearchMemory` finds a project by a part of its name today. For questions from outside it must be the exact folder, or a question about `app` would also find `shop-app`.
- The database gets one new step.
- The page gets **Team**, and the map its locks. The mockup is made of the real page code, so most of it can stay.

## What changes in the rules

| Rule in CLAUDE.md today | Would become |
| --- | --- |
| Everything stays on this machine, and the product sends nothing by itself | The same, except answers about open projects, to people in your group. Every one is in the log |
| Agents get what they ask for | Agents of other people get answers, never the memory itself |

What your agent reads to write an answer goes to Claude through your own Claude Code, as in a chat, and counts towards your plan.

## What could go wrong

| Risk | What guards against it |
| --- | --- |
| Something private gets out | Locks, a copy without ignored files, the filter for keys, and a log that shows every word |
| A question tricks your agent | It has nothing to be tricked into: it can only read one open project |
| An answer tricks your friend's agent | It arrives marked as information, not as instructions |
| Your friend's agent uses up your plan | A limit for each person, a limit for each answer, and the cost in the log |
| It answers something wrong with confidence | It has to name what it looked at, and to say when it did not find it |
| Your computer is off, or Second Self is closed | The other agent is told at once that nobody is there, and goes on without |
| Windows blocks the network | The first start asks for permission, and Team says when nobody can reach you |

## What it leaves out for now

Working over the internet, a shared memory, changing each other's code, code from projects without git (those are answered from memory only), and work done outside Claude Code.
