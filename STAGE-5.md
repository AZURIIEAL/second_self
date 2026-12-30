# Stage 5: talk to it

Step 1 is built, steps 2 and 3 are not. [PLAN.md](PLAN.md) holds the idea; this is how to get there.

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

### Step 1. A chat you can work in (built)

- Pick a project, start a chat, read the answer as it is written.
- See what Claude is doing, with the changes to each file.
- Stop it (you did that 20 times) and say something while it works.
- Auto mode, which 556 of your messages used, and a card with the question when it does need permission.
- Continue an earlier chat, including those from VS Code.

Answering questions by picking an option belonged to step 2, but came along. So did `/compact` and other slash commands you type out.

**It works when** you get through a normal working day in it. That is still to be seen.

### Step 2. What you would miss

- Paste a picture (13 times).
- See the slash commands while you type: you use `/loop`, `/compact` and `/impeccable`.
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
| Another program or website talks to Claude through the page | Every start gets its own secret key that the page must show |
| Closing the page stops the work | Chats run in the program, not in the page. Open it again and they are still there |
| The same chat is open here and in VS Code | It goes on as a copy here and says so, because two at once would mix up the conversation |
| An update of Claude Code changes how it talks | Only the adapter knows how it talks. `python -m evaluation.talk` holds a few short conversations and shows what broke |
| It never gets as good as the VS Code panel | The panel stays installed. After step 1 you know whether it is worth going on |
