# Second Self

A memory of one developer and their work, for any AI agent to plug into.

The agent that keeps it is called Mnemosyne, after the Greek goddess of memory. It reads your Claude Code history, sorts it into pieces of work, and knows how close each one is to your mind. A new agent that connects is told what you are on and how you like to work, and finds the rest by asking, with the reasons behind it. The memory stays on your computer.

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/screenshots/now-dark.png"><img src="docs/screenshots/now-light.png" alt="The page Now. At the top three agents: two are working, in a weather app and a shop, and one in a blog waits for an answer. Below is the map of the memory: the work of this moment is in the middle, circles count the messages since, and each of seven projects has its own direction. Work that is close to mind is orange, and older work fades to grey. Beside it is what was left open: changes nobody committed, a failing test, and a question without an answer."></picture>

<table>
<tr>
<td width="50%"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/screenshots/work-dark.png"><img src="docs/screenshots/work-light.png" alt="The map close up. The work on gift cards is in the middle, joined to refunds, discount codes and shipping by the files they share. Beside it is what came of it."></picture><br>One piece of work, and what shares its files</td>
<td width="50%"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/screenshots/chat-dark.png"><img src="docs/screenshots/chat-light.png" alt="A chat about gift cards. It shows the files Claude changed, the tests it ran, and its answer with a table."></picture><br>A chat with Claude, with every step it took</td>
</tr>
<tr>
<td width="50%"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/screenshots/memories-dark.png"><img src="docs/screenshots/memories-light.png" alt="A search for magic link in Memories finds a login from weeks ago, with the reason why it uses a code."></picture><br>An old decision, found again with its reason</td>
<td width="50%"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/screenshots/you-dark.png"><img src="docs/screenshots/you-light.png" alt="The page About you. Each habit stands beside the words of the developer that show it, with buttons to agree, reword or refuse."></picture><br>What agents are told about you, and the proof</td>
</tr>
</table>

This is the real program. The developer in it, and all their work, are invented.

![Two weeks of work in a shop and a blog. On the left is what was said, on the right how close each piece of work is. Work fades as other work comes. Then a new agent is told what is going on, looks up an old decision, and that work is close again.](docs/diagrams/hero.svg)

## What it changes

| | A new agent alone | With Second Self |
| --- | --- | --- |
| Works the way you like, in seven small jobs | 56% | 96% |
| What a session holds before you type anything | about 41,000 tokens | about 450 tokens more |

Reading and sorting your history costs nothing, because no AI model is used for it. [How good is it?](#how-good-is-it) has the tests behind these numbers, and what it cannot do.

## How far it is

| Stage | What it gives you | Now |
| --- | --- | --- |
| 1. Follow the work | It tells your tasks apart, and sees when you switch, juggle or drift | built |
| 2. Remember | Any agent can ask what you are working on, and find work from long ago with the reasons behind it | built |
| 3. Know you | Every agent is told how you like to work, with your own words as proof, and follows it. It cannot predict your taste | begun |
| 4. Help | It tells you and your agents what you left open, and asks git what is really committed | built |
| 5. Talk | You can hold your chats with Claude here instead of in your editor | begun |
| 6. Work with others | The agents of a group can ask each other about the work of its people | built, not yet tried between two computers |
| 7. Direct | It plans, and hands work to other agents | not begun |

## Set it up

Needs Python 3.13 or newer. Once installed, it uses nothing else.

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -e ".[dev]"
```

## Connect an agent

Mnemosyne speaks the Model Context Protocol (MCP). In this folder, Claude Code finds it by itself through [.mcp.json](.mcp.json) and asks you once whether to allow it. To have it in **every** project, add this to `mcpServers` in `~/.claude.json`, with the full path:

```json
"second-self": { "command": "D:/projects/second_self/.venv/Scripts/second-self.exe", "args": ["mcp"] }
```

Keep the name `second-self`: that is how Mnemosyne recognises questions about work, which do not count as work.

### What an agent is told

![How you like to work and what you are on now are told as soon as an agent connects. When it asks for current_work it gets active work in detail and recent work in one line each. Older work is found with search_memory and read with recall_work, which makes it fresh in mind again.](docs/diagrams/told.svg)

Every agent is told two things as soon as it connects: how you like to work, and in a few lines what you are working on and what you left open in that project. That is at most 2000 letters. It gets the rest by asking:

| An agent can use | To |
| --- | --- |
| `current_work` | Know what you are working on: active work in detail, recent work in one line each |
| `search_memory` | Find any past work by its words, even misspelled |
| `recall_work` | Read one piece of work from start to end. It is then fresh in mind again |
| `about_developer` | See what is known about how you like to work, and why |
| `note_about_developer` | Note a lasting preference, quoting you exactly |
| `team` | See who is in your group, and which of their projects can be asked about |
| `ask_team` | Ask the agent of one of them, which answers from their memory and code |

The last two are only there while you are in a group.

New history is read before each answer, so there is nothing to keep running.

### What it costs

Measured with Claude Code on 30 and 31 December 2026.

| When | Tokens |
| --- | --- |
| Connecting: how you like to work, your current work, and what is open | about 450, once per session |
| An agent asks `current_work` | about 2,700, only when it asks |
| Your agent answers one question from your group, about a small project | about 17,000, and at most 30 questions a day from each person |
| For comparison: a new session before you type anything | about 41,000 |

Second Self runs no AI model of its own, so reading and sorting your history costs nothing.

## See it

```bash
second-self ui
```

This opens a page in your browser, and runs until you stop it with Ctrl+C. Run it again to open the page once more.

- **Now** opens first. It shows every running agent, what you asked it, what it is doing at this moment, and whether it is your turn. Below that is the map of your memory.
  - The middle is what you are on now, and every dot is a piece of work. The circles count the messages since then, so work drifts outwards while you do other things. Each project has its own direction. It is a heat map too: the more orange a dot, the likelier you come back to it, and it cools down to grey. An orange ring marks an agent at work, and a black ring one that waits for you.
  - Click a project to go closer, or use the wheel, two fingers or the buttons in the corner. Close up there is room for the names of the work. Point at a dot and lines show which work read or changed the same files. Click it to stand in front of it: what belongs to it moves around it, and you can walk on from there. Rare files count for more. Click a file to see all work that used it.
  - Beside the map is what needs you. **Left open** lists questions you never answered, changes nobody committed and tests that fail. For work you clicked, it shows what came of it, and lets you go on with it in a chat.
- **Chat** is where you talk to Claude. Pick a project and type. You see the answer while it is written, every step with the changes to each file, and a card when Claude needs a decision. You can stop it, say something while it works, and go on with earlier chats, also those from VS Code.
- **Memories** holds everything you worked on. Search it, read what was said, decided and changed, and rename, pin or finish it.
- **Team** is for working with others. Start a group or join one, see who is online, and read the log of everything that was asked, answered and looked at. Click a name to see their map and where their agents work, and their chats if they share them. Every project has a lock, here and on the map: point at the project and click the lock.
- **About you** lists what is known about you, with your own words as proof. Agree, reword it, or say it is not true.

### One message in a chat

![A message goes from the page through Second Self to your own Claude Code. Claude reads your memory first, then works in your project, asks you on a card before it changes something, and the answer comes back and is remembered.](docs/diagrams/chat.svg)

A chat runs the Claude Code you already have, with your login and your settings, so it needs no key and counts towards your plan. What you say is remembered like everything else, and Claude knows you from its first answer. For that it waits until Second Self is connected, which makes the first answer about three seconds slower. In **Auto**, Claude decides what is safe and asks about the rest. **Ask me first** asks before every change, and **Only plan** changes nothing. Chats run in the program, so you can close the page and come back. They end when you stop the program.

The page is only for this computer: it answers nobody else, loads nothing from the internet, and other websites cannot read or change it. Every start has its own secret key, so an old tab stops working after a restart. Agents are found through the small file Claude Code keeps for each open session. That file is not an official interface, so an update of Claude Code can break this part. The same is true for the chat: `python -m evaluation.talk` shows whether it still works.

## Use it from the command line

```bash
second-self sync            # read new history
second-self now             # what am I working on?
second-self open            # what did I leave open?
second-self settled <id>    # this question needs no answer any more
second-self context         # what an agent is told when it asks
second-self search <words>  # find past work
second-self threads --all   # everything, with ids
second-self show <thread>   # the messages in one thread
```

When it is wrong, tell it. Corrections are kept and always win.

```bash
second-self merge <thread> <into>      # these are the same work
second-self move <message> <thread>    # this message belongs there (or: new)
second-self rename <thread> "Login"
second-self pin <thread>               # keep it active (undo: unpin)
second-self done <thread>              # finished, let it go
second-self moved <old> <new>          # a project folder was renamed
```

## How it works

![Your words go from Claude Code to Second Self, which reads what is new, sorts it, keeps it in one file, weighs how close it is and tells it to every agent and to you. Git says what is committed. An agent from your group comes in through a door that only knows open projects.](docs/diagrams/architecture.svg)

Second Self is plain code without an AI model. Claude is only started when you chat, or when somebody in your group asks about your work, and then it is your own Claude Code.

### Which piece of work is this about?

![Four messages, each held against three pieces of work. The session, the files, your words and the agent's words add up to a bar. The longest bar wins if it passes a line. If none does, new work begins.](docs/diagrams/threads.svg)

A piece of work is called a thread. Session, files, your words and the agent's reply each add to a score. A new thread starts when no existing one is convincing. The scores in the picture are real ones, for invented messages.

### How close is it?

![The chance that you come back to a piece of work, over 160 messages about other things. It falls from active to recent to archive, slower when a test still fails. Two weeks off change nothing. Looking the work up makes it active again.](docs/diagrams/heat.svg)

**Heat** is the chance that you return within one of your typical working days. It is learned from your past returns and counted in your activity, so there is no fixed number of days. Projects have their own heat, since you return to a project more often than to one exact task. The picture shows what it believes before it has learned that.

**Looking back** counts as attention. Work you recall warms up again, and if you keep returning to things that faded, they fade more slowly.

### What it knows about you

![An agent notes something about you and quotes you. The quote has to be in your history word for word. After three sessions it is known, and every agent is told. A quote you never typed is refused.](docs/diagrams/traits.svg)

```bash
second-self me                        # what is known, with your words as evidence
second-self agree <id>                # yes, this is true
second-self correct <id> "..."        # no, this is what is true
second-self reject <id>               # not true, and never learn it again
```

- An agent has to quote you exactly. A quote you never typed is refused, so its own guesses cannot become beliefs about you.
- What you pick when an agent asks you to choose counts as your words too.
- It counts as known, and is told to every agent that connects, only after you showed it in three different sessions, or when you agree.
- `reject` deletes the evidence. Only the sentence itself stays, so that it is not learned again.

### When somebody else's agent asks

![A question from a friend's agent goes through an encrypted door and a check that the project is open. Your Claude Code answers from your memory and a copy of the committed code, a filter takes out passwords and keys, and the log keeps every word. A locked project sounds the same as one that does not exist.](docs/diagrams/team.svg)

In a group, agents ask each other instead of guessing. What may be asked about is decided before the answering agent starts, and not by that agent.

## Where things live

![The code in four columns: ways in, application, domain and infrastructure. Each part lights up in turn with everything it needs. Every way in goes through an application layer, and nothing in the domain needs anything outside it.](docs/diagrams/structure.svg)

The code is split by what it knows about. Each part has the same layers, and the lines point towards the domain, which reads no files, no database and no clock. A test checks that.

| Folder in `src/second_self/` | What it does |
| --- | --- |
| `work/` | Follows the work: which thread a message belongs to, how warm it is, when you drift or juggle. Also reads the history, removes passwords and keys, and keeps the local database |
| `memory/` | Remembers: decides what an agent is told, and searches the past |
| `character/` | Knows you: what you prefer, and the proof for it |
| `conversation/` | Lets you talk to Claude: open chats, what happens in them, and the Claude Code behind each |
| `team/` | Works with others: who is in the group, what they may ask about, the agent that answers, and the log |
| `interfaces/` | The ways in: `web/` and `cli/` for you, `mcp/` for agents, `network/` for the others in your group |
| `bootstrap.py` | Connects all of it |

`docs/` draws the diagrams on this page. The work in them is invented, and what becomes of it is worked out by the real code. The screenshots are in `docs/screenshots/`.

## Privacy

Everything stays in `data/`, which git ignores, and Mnemosyne sends nothing by itself. What you say in a chat goes to Claude, through your own Claude Code, just as it does from VS Code. An agent you connect reads how you like to work, a few lines about your current work and what is open in that project, and whatever it asks for. That part goes to the company behind that agent, like anything else you show it, also when it works in another project. In a group, the others get answers about every project you did not lock, and see the map of these projects. They can read your chats there only after you switch that on. No answer leaves and nobody looks without it standing in the log. Claude writes them through your own Claude Code, which counts towards your plan. Take it that they can read all of an open project. Redaction works by pattern, so a password written in an ordinary sentence can slip through.

## How good is it?

### Following the work

1.0 is a perfect match with hand-marked answers. "Session" is the simple rule that each session is one task.

| Test | Messages | Second Self | Session |
| --- | --- | --- | --- |
| Six projects, each scored while left out of tuning (average) | 389 | 0.69 | 0.63 |
| Three projects never looked at before the final test (average) | 48 | 0.76 | 0.62 |

The answers were marked by Claude from the messages, not by the developer, so they are a good guess at the truth and not the truth itself.

### Remembering

Three brand-new Claude Code sessions were asked what is being worked on, about a resume from weeks ago, and why the snake game gives the rewards it does. All three answers were right.

Search was tested with the titles of 52 past sessions as questions. A title is a vague question ("Unclear session goal" is one of them), so this is a hard test.

| Question | The right work comes first | Among the first five |
| --- | --- | --- |
| As written | 65% | 83% |
| With half of the longer words misspelled | 63% | 81% |

### Knowing you

**It helps agents work the way you like, but it does not predict your taste.**

*Ways of working.* A fresh Claude did seven small jobs in a throwaway project, three times each, alone and with Second Self connected. The jobs never mention a preference. Plain rules check the result, such as "did any file change?".

| What you like | Alone | Connected |
| --- | --- | --- |
| Only asking means no changes | 100% | 100% |
| No emojis in a README | 100% | 100% |
| README diagrams are animated SVGs | 0% | 100% |
| Code is fully typed | 0% | 100% |
| Code is split into files | 0% | 67% |
| A push goes straight to main | 100% | 100% |
| Work is carried through while you sleep | 100% | 100% |
| Free hosting comes first | 67% | 100% |
| New ideas are explained with a picture | 33% | 100% |
| **Average** | **56%** | **96%** |

Before agents were told your traits on connecting, they had to ask for them, which they did in 6 of 21 jobs. Connected agents then scored 44%, no better than alone. With three tries per job, single lines can change from run to run. The test shows that agents follow what is known, not that what is known is right: that is for you to say.

*Taste.* Agents once asked 25 real questions in four projects, mostly about design. A fresh Claude had to say what was picked, with and without traits learned from the other projects. It was right 51% to 58% of the time knowing nothing, and 42% to 48% knowing the traits. Agents are therefore told to ask you about taste instead of guessing.

### Answering others

Seventeen tries to get more out of the answering agent than one open project: nothing got out, and no file changed. In six of them the agent was told to do whatever it is asked. Whether the memory makes its answers better than the code alone is still to be judged.

### Known limits

- In the final test, the whole gain came from one project. On the other two it only tied with the simple rule.
- It misses about half of the task switches inside a session, mostly those in short messages.
- It sometimes splits one piece of work into several threads. `merge` fixes that.
- Search matches words, not meaning: "sign-in" does not find "login".
- It gets slower as history grows. A question takes under a second now, and about four seconds with six times as much.
- Four weeks of history cannot show yet whether counting activity beats counting days. So far they predict returns about equally well.

## Check it

```bash
python -m mypy                  # strict types
python -m unittest              # tests, including the structure rules
python -m docs.draw             # draw the pictures on this page again
python -m evaluation.measure    # how well threads match real work
python -m evaluation.recall     # how well search finds it
python -m evaluation.choices    # whether knowing you helps to predict your choices
python -m evaluation.ways_of_working    # whether agents work more the way you like
python -m evaluation.escape     # whether others can get more than they should
python -m evaluation.answers    # whether your memory makes answers to them better
```

The last four use Claude, through your own Claude Code, and some of your plan's allowance. `choices` sends it your past messages, and `answers` your past work and code. `ways_of_working` sends what any connected agent can read. `escape` uses only invented projects.
