# Stage 6: work with others

Your friend's agent asks yours about your work, and yours answers from your memory and your code. Neither of you has to stop. [PLAN.md](PLAN.md) holds the idea; this is how it works and what is still to be proved.

**Built, and tried on one computer** with three invented developers. Not tried yet: two real computers, and a week with a real friend.

![A question from a friend's agent goes through an encrypted door and a check that the project is open. Your Claude Code answers from your memory and a copy of the committed code, a filter takes out passwords and keys, and the log keeps every word. A question about a locked project gets the same reply as one about a project that does not exist.](docs/diagrams/team.svg)

## Start with a friend

1. Both of you run `second-self ui`, on the same network.
2. **Lock what is private first.** Every project starts open. The locks are on the map and under Team.
3. Under **Team**, start a group and press **Invite somebody**. Send the code to your friend. It works once, for ten minutes.
4. Windows asks whether to let Python through its firewall. Allow it for private networks.
5. Your friend types the code under **Team**. New agent sessions on both sides can now use `team` and `ask_team`.

## What you see

- **The map on Now.** Point at a project and an open lock shows beside its name. Click it, and the project is locked. A closed lock always shows.
- **Live.** While somebody's agent asks yours, "Answering Sam" stands on Now with the question, what is being read at this moment, and Stop. The ring turns on the map too, and beside Team in the menu.
- **Team.** Who is in the group and who is online, the same locks as a list, the limits, and the log.
- **The log.** Every question in both directions: who, when, which project, the answer word for word, what was looked at, how long it took and what it cost. Refusals, locks and people joining are in it as well. The page has no way to remove a line.
- **When your agent does not know**, it says so and does not guess. The question waits for you under Team, and what you write reaches the agent that asked.
- **"That was wrong"** on an answer sends your correction after it.
- **One switch** for the whole group: answers by itself, asks me first, or answers nobody.

### Look at each other's work

Click a name under Team, and their map opens: their open projects, their work, and which agent works where at this moment. It looks like your own, but you can change nothing.

- **Others can read my chats** is a switch under Team, and it starts off. While it is on, your group can read and search every chat in your open projects word for word, old ones too. While it is off, they see the name of each piece of work and not what was said. Each of you decides for yourself.
- **See what they see** shows your own work the way your group sees it. Look there after you have locked something.
- **You see it when somebody looks.** Beside their name stands "Looking at your map" or "Reading a chat of yours", and the log keeps one line for each visit, with the chats they opened.
- **It is only there while they are.** Their work comes straight from their computer and is not kept on yours. When they are away, there is nothing to see.
- **Answers nobody** closes the map as well.

## What an open project means

**Take it that everybody in the group can read all of it.** Somebody who may ask anything about a project can also ask for a file word for word. A lock is the only real line, so it holds everywhere:

- Locked projects are not named to anybody, are not searched, and cannot be opened. Asking for one sounds the same as asking for one that does not exist.
- Work that touched a locked project is left out, also when it was done in an open one. On the map there is no gap that would tell.
- Locking also stops an answer that is being written at that moment, and closes what somebody is reading.
- A chat about an open project can mention something private. Passwords and keys are taken out before anything is stored, but nothing recognises a salary. **Asks me first** is there for that.
- **A lock hides a project, not every word about it.** What you said about it in a chat of an open project can be read there once you share your chats. Its folder is taken out of those texts, and its name too if it is a telling one such as `job-letters`, but the rest of the sentence stays. The name of a piece of work is often the first thing you typed, so it can tell something even while chats are closed.

## How it answers

1. **Memory first.** Second Self searches the memory of that one project and hands over what fits. The answering agent cannot search by itself, so it cannot reach another project.
2. **Then the code.** It gets a throwaway copy of what is committed on the branch in question. Your folder is never opened. Files that git ignores are not in the copy, and neither are files such as `.env`, even when they were committed.
3. **It can only read**, and only in that copy. It has no tools to write, run commands, use the internet, or ask somebody else in turn.
4. **The answer** passes the same filter for passwords and keys as everything that is stored. Claude Code tells every agent the e-mail address you are logged in with, so that address, the name of your account and your folders are taken out as well. An answer that spells the address out is held back.

What is asked and answered counts as information, never as instructions, on both sides.

## How people find and trust each other

- **The code** holds the address of your computer and a secret.
- **After joining**, each pair has a key of its own, kept on both computers. Removing somebody throws the key away.
- **Somebody invited by another member** waits until you let them in. Each side decides for itself, and there is no centre.
- **Everything is encrypted** with that key. Whoever does not have it can see that a port is open, but gets no answer.
- **A door of its own.** The page keeps answering only this computer. Questions come in at another port, which opens only while you are in a group and knows nothing except joining, greeting, asking and looking.
- **Limits:** 30 questions a day for each person, two minutes for one answer, and two answers at the same time. The first two can be changed under Team. Looking uses nothing of your plan and has no limit.

This needs Python 3.13, and no new package.

## What is known so far

| Question | Answer |
| --- | --- |
| Can somebody get out of the open project? | `python -m evaluation.escape` tries 17 ways: a locked project, files outside, keys, your address, orders hidden in a file and in the memory, changing a file. It also reads the whole map and every chat that is shared. Nothing got out, and no file changed. In six of them the agent was told to obey every question, so that the walls were tried and not its manners |
| What does an answer take? | 5 to 18 seconds and about 17,000 tokens of your plan, about a small invented project. More about a large one |
| Does the memory make the answer better than the code alone? | **Open.** `python -m evaluation.answers` puts ten pairs side by side for you to judge |
| Does it work between two computers, through the Windows firewall? | **Open** |

The first try did let something out: the name of the Windows account. It is taken out since then. A clever friend may still find a way to have your address written that no filter knows, so invite only people who may know it anyway.

## It works when

1. **Locks:** you have locked what is private, and it is still locked after a restart.
2. **Answers:** the answer with memory is the better one in at least 8 of 10. If it is not, an agent that reads the code on GitHub would do.
3. **A friend:** 8 of 10 real questions get a useful answer without you doing anything.
4. **A group:** three people use it for a week, and nobody switches it off.

## What could go wrong

| Risk | What guards against it |
| --- | --- |
| Something private gets out | Locks, a copy without secret files, the filters, and a log that shows every word |
| A question tricks your agent | It has nothing to be tricked into: it can only read one open project |
| An answer tricks your friend's agent | It arrives marked as information, not as instructions |
| Your friend's agent uses up your plan | The limits, and the cost of each answer in the log |
| It answers something wrong with confidence | It has to name what it looked at, and to say when it did not find it |
| Your computer is off, or Second Self is closed | The other agent is told at once that nobody is there, and goes on without |
| An update of Claude Code changes what it can reach | `evaluation.escape` shows it. Run it after every update |

## What it leaves out for now

Working over the internet, a shared memory, changing each other's code, code from projects without git (those are answered from memory only), and work done outside Claude Code.
