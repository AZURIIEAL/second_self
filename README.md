# Second Self

A memory of one developer and their work, for any AI agent to plug into. The agent that keeps it is called Mnemosyne, after the Greek goddess of memory. [PLAN.md](PLAN.md) explains the idea and the stages.

**Now: stage 1, follow the work.** Mnemosyne reads your Claude Code history, sorts it into threads of work, and estimates how close each one is to your mind. Agents cannot connect to it yet; that is stage 2.

## Set it up

Needs Python 3.11 or newer. Once installed, it uses nothing else.

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -e ".[dev]"
```

## Use it

```bash
second-self sync            # read new history
second-self now             # what am I working on?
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

The code is split by what it knows about. [CLAUDE.md](CLAUDE.md) has the full structure and the rules.

| Folder in `src/second_self/` | What it does |
| --- | --- |
| `work/domain/` | The rules: which piece of work a message belongs to, how warm it is, when you drift or juggle |
| `work/application/` | One file for each thing you can ask, and the plain values it answers with |
| `work/infrastructure/` | Reads Claude Code history, removes passwords and keys, and keeps the local database |
| `interfaces/cli/` | The commands |
| `bootstrap.py` | Connects all of it |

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
python -m mypy                  # strict types
python -m unittest              # tests, including the structure rules
python -m evaluation.measure    # the scores above
```
