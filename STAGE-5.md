# Stage 5: talk to it

Nothing here is built yet. [PLAN.md](PLAN.md) holds the idea; this is how to get there.

## What you get

Second Self becomes the place where you talk to Claude, instead of the Claude panel in VS Code. VS Code stays for reading and changing code yourself.

```
   ┌───────────────── Second Self ─────────────────┐
   │  chats        │  the conversation  │  memory  │
   │               │                    │          │
   │ ● second_self │  you: add login    │ working  │        ┌─────────┐
   │ ○ rhea        │  Claude: ...       │ on now   │        │ VS Code │
   │ ○ portfolio   │                    │          │        └────┬────┘
   │               │  [ type here ]     │ decided  │             │
   └───────────────┴─────────┬──────────┴──────────┘             │
                             ▼                                   ▼
                        Claude Code  ───── changes ─────►  your project files
```

The difference from the panel: every chat starts out knowing you and your work, all projects are in one place, and what was decided before is beside the conversation.

## How it works

Second Self does not become an AI. It runs the Claude Code you already have, once per open chat, and passes messages back and forth. It uses the same login and the same plan, with no key and no new dependency.

**Already tried**, on 30 December 2026, with a small script:

| Question | Answer |
| --- | --- |
| Does the answer appear while it is written? | Yes |
| Does Claude wait for permission before it changes a file? | Yes, and our program can answer |
| Can the conversation go on with a second message? | Yes, and it remembered the first |
| Is Second Self connected inside it? | Yes |

## The steps

Your last 677 messages, all typed in VS Code, decide what comes first.

### Step 1. A chat you can work in

- Pick a project, start a chat, read the answer as it is written.
- See what Claude is doing, with the changes to each file.
- Stop it (you did that 20 times) and say something while it works.
- Auto mode, which 556 of your messages used, and a card with the question when it does need permission.
- Continue an earlier chat, including those from VS Code.

**It works when** you get through a normal working day in it.

### Step 2. What you would miss

- Paste a picture (13 times).
- Answer questions by picking an option (17 times).
- Slash commands: you use `/loop`, `/compact` and `/impeccable`.
- Choose the model.
- Open a file in VS Code by clicking it.

**It works when** nine out of ten of your messages in a week are typed here. Claude Code notes where each message was typed, so this can be counted.

### Step 3. Memory beside the chat

- Shows the work this chat belongs to, and what was decided in it.
- Finds related old work while you type, so you can add it with one click.
- Shows what the agent was told about you, so nothing happens behind your back.
- Suggests the next step, starting with what [stage 4](STAGE-4.md) found open.
- Warns you when a new idea goes against an earlier decision.

**It works when** you explain things again less often than before. How to count that is still open.

## How it fits the code

A new area, `conversation/`, with the same layers as the others. Its port `Assistant` is what you talk to, and Claude Code is the first one behind it. Another AI later means a new adapter, not a new app. The page gets a **Chat** view, which becomes the first one.

## What could go wrong

| Risk | What guards against it |
| --- | --- |
| Another program or website talks to Claude through the page | Today the page can only change memories. With a chat it can change your files, so every start gets its own secret key that the page must show |
| Closing the page stops the work | Chats run in the program, not in the page. Open it again and they are still there |
| The same chat is open here and in VS Code | It warns you, because two at once would mix up the conversation |
| An update of Claude Code changes how it talks | Only the adapter knows. A test holds a short conversation and shows at once what broke |
| It never gets as good as the VS Code panel | The panel stays installed. After step 1 you know whether it is worth going on |

## For you to decide

**The privacy rule has to change.** It says "the product sends nothing anywhere". With a chat, what you type goes to Claude through Claude Code, just as it does in VS Code. The new rule would be: *it sends nothing by itself; only what you say in a chat goes to Claude, through your own Claude Code.*
