# Second Self

A memory of one developer and their work, for any AI agent to plug into. The agent that keeps it is called Mnemosyne, after the Greek goddess of memory. [PLAN.md](PLAN.md) explains the idea and the stages.

**Now: stage 1, follow the work.** Mnemosyne reads your Claude Code history, sorts it into threads of work, and estimates how close each one is to your mind. Agents cannot connect to it yet; that is stage 2.

## Use it

Needs Python 3.11 or newer, and nothing else.

```bash
python -m second_self sync            # read new history
python -m second_self now             # what am I working on?
python -m second_self threads --all   # everything, with ids
python -m second_self show <thread>   # the messages in one thread
```

When it is wrong, tell it. Corrections are kept and always win.

```bash
python -m second_self merge <thread> <into>      # these are the same work
python -m second_self move <message> <thread>    # this message belongs there (or: new)
python -m second_self rename <thread> "Login"
python -m second_self pin <thread>               # keep it active (undo: unpin)
python -m second_self done <thread>              # finished, let it go
python -m second_self moved <old> <new>          # a project folder was renamed
```

## How it works

| File | What it does |
| --- | --- |
| `history.py` | Turns raw history into what you asked, and what happened because of it |
| `redact.py` | Removes passwords and keys before anything is stored |
| `threads.py` | Decides which piece of work each message belongs to |
| `heat.py` | Learns how you come back to things, and sets the layers from that |
| `store.py` | The local database, `data/second-self.db` |

**Threads.** Session, files, your words and the agent's reply each add to a score. A new thread starts when no existing one is convincing.

**Heat** is the chance that you return within one of your typical working days. It is learned from your past returns and counted in your activity, so there is no fixed number of days. Projects have their own heat, since you return to a project more often than to one exact task.

## Privacy

Everything stays in `data/`, which git ignores. Nothing is sent anywhere. Redaction works by pattern, so a password written in an ordinary sentence can slip through.

## How good is it?

1.0 is a perfect match with hand-marked answers. "Session" is the simple rule that each session is one task.

| Test | Messages | Second Self | Session |
| --- | --- | --- | --- |
| Six projects, each scored while left out of tuning (average) | 389 | 0.69 | 0.63 |
| Three projects never looked at before the final test (average) | 48 | 0.76 | 0.62 |

The answers were marked by Claude from the messages, not by the developer, so they are a good guess at the truth and not the truth itself.

Known limits:

- In the final test, the whole gain came from one project. On the other two it only tied with the simple rule.
- It misses about half of the task switches inside a session, mostly those in short messages.
- It sometimes splits one piece of work into several threads. `merge` fixes that.
- Four weeks of history cannot show yet whether counting activity beats counting days. So far they predict returns about equally well.

## Check it

```bash
python -m unittest discover -s tests
python scripts/measure.py
```
