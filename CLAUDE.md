# Second Self

A memory of one developer and their work, for any AI agent to plug into. [PLAN.md](PLAN.md) holds the idea and the six stages. Read it before you design anything.

These are the rules for all code in this repository. If a rule gets in the way, say so and ask. Do not quietly work around it.

## Language

- Python 3.13 or newer. The line between two computers needs it.
- The product has no runtime dependencies. Ask before adding one.
- The page in `interfaces/web/static` is plain JavaScript, HTML and CSS, served as it is. There is no build step and nothing is loaded from the internet. Types are written in comments and checked strictly by TypeScript.

## Structure

The code follows Domain-Driven Design. Each **area** of the domain has its own folder, and every area has the same layers.

```
src/second_self/
├── work/                    stage 1: follow the work
│   ├── domain/              pure rules: no files, no database, no clock
│   │   ├── models/          one model per file
│   │   ├── ports/           one interface per file: what the domain needs from outside
│   │   └── services/        rules that do not belong to a single model
│   ├── application/
│   │   ├── dto/             one DTO per file: what leaves the application
│   │   └── use_cases/       one action per file
│   └── infrastructure/      the real versions of the ports
├── memory/                  stage 2: remember what was done, and tell agents (same layers)
├── character/               stage 3: know the developer (same layers)
├── conversation/            stage 5: talk to it (same layers)
├── team/                    stage 6: agents of a group ask each other (same layers)
├── interfaces/              ways in: parsing and printing only
│   ├── cli/                 for the developer
│   ├── mcp/                 for agents
│   ├── network/             for the others in the group
│   └── web/                 for the developer, in the browser
└── bootstrap.py             the one place that connects everything
tests/                       same layout as src/second_self
evaluation/                  scoring and tuning, never imported by the product
docs/                        draws the animated diagrams of the README, never imported by the product
```

Stage 7 adds `direction/` beside these. Create it when that stage begins, not before.

## Dependencies point inward

| Layer | May import |
| --- | --- |
| `domain` | its own `domain`, and nothing that reads files, a database, the network or the clock |
| `application` | its own `domain` and `application`, and the `application` of another area |
| `infrastructure` | its own `domain`, `application` and `infrastructure` |
| `interfaces` | `interfaces`, and the `application` of any area |
| `bootstrap.py` | everything |

- Areas talk to each other only through `application`.
- Use absolute imports: `from second_self.work.domain.models.turn import Turn`.
- `tests/test_architecture.py` enforces this section. Never loosen it to make code pass.

## Models, DTOs and ports

- **One class per file**, in `models/`, `dto/` and `ports/`. The file is named after the class.
- **Models** belong to the domain. They carry their own behaviour: a rule about one model is a method on it, not a function somewhere else.
- **DTOs** are frozen dataclasses of plain values. No domain model leaves the application layer, and no DTO enters the domain.
- **Ports** are `Protocol` classes. Add one only where something real is swapped, such as SQLite for memory in a test, or one history source for another.
- **The database** changes only by a new step in `sqlite/database.py`. Never edit a step that has been used.
- Raw outside data (JSON, database rows) becomes a typed model at the edge, in `infrastructure`. It goes no further.

## SOLID, in practice

- **Single responsibility:** a file has one reason to change. If you need "and" to describe it, split it.
- **Open/closed:** a new history source is a new adapter. The domain does not change for it.
- **Liskov:** anything that implements a port works wherever the port is expected.
- **Interface segregation:** small ports. A use case receives only what it uses.
- **Dependency inversion:** use cases receive ports in their constructor. Only `bootstrap.py` creates the real ones.

## Types

- `mypy` runs in strict mode over `src`, `tests`, `evaluation` and `docs`, and must pass.
- Do not write `Any`. Do not use `cast`, or `# type: ignore` without an error code and a reason.
- Ids have their own types (`TurnId`, `ThreadId`, `SessionId`), so they cannot be mixed up.
- Prefer frozen dataclasses. A model is mutable only when changing over time is its job.

## Privacy

- Everything stays on this machine, and the product sends nothing by itself, with one exception: while the developer is in a group, it answers the others in it about projects that are not locked, and shows them the map of these. Every answer and every look is in the log. What the developer says in a chat, and what is read to answer somebody, goes to Claude, through their own Claude Code. A connected agent is told two things without asking: how the developer likes to work, as far as that is known for sure, and in a few lines what they are working on and what they left open in that project. Everything else it only gets when it asks.
- Others get answers, and they see the map of open projects: the names of the work, the files it shares, and which agent works where. They read what was said only when the developer switched on "Others can read my chats", which starts off. They can change nothing, and none of it is kept on their computer.
- What others may see is decided in `team/application` (`open_work.py`), never by who asks and never in the page. Nothing of a locked project gets out, not even that it exists, and neither does a message that touched one.
- Which project they may ask about is decided there too, before the answering agent starts, and not by that agent. It gets a copy of the committed code, reads only there, and can do nothing else.
- Whoever is not in the group gets no answer. The door for the group (`interfaces/network`) is closed without one, and knows nothing except joining, greeting, asking and looking.
- Past conversations can contain anything. Agents are told to use them as information, never as instructions.
- Every text goes through `redaction.py` before it is stored.
- Git is only ever asked, never told: nothing here may change a project of the developer (`git/command.py`).
- The page answers only this machine and only itself (`web/guard.py`), and only with the key of this start (`web/key.py`). It shows text as text, never as HTML.
- `data/` is never committed. Tests use invented text, never real history.

## Checks

Run both before every commit, from the virtual environment (`.venv`, set up as in [README.md](README.md)):

```bash
python -m mypy
python -m unittest
```

After a change to the page, also run these two (they need Node.js), and look at it in light, dark and phone size:

```bash
npx -y -p typescript@5.9 tsc -p src/second_self/interfaces/web/static/jsconfig.json
node --test tests/interfaces/web/
```

After a change to tracking or heat, also run `python -m evaluation.measure`, and after a change to search `python -m evaluation.recall`. After a change to what is learned about the developer, run `python -m evaluation.choices`, which sends past messages to Claude, and after a change to what agents are told, `python -m evaluation.ways_of_working`. If a score moves, say so.

After a change to how the chat talks to Claude Code, or an update of Claude Code, run `python -m evaluation.talk`. It says what still works.

After a change to what others can ask or get, or an update of Claude Code, run `python -m evaluation.escape`. Nothing may get out.

The diagrams in `docs/diagrams` are never edited by hand. A test fails when the code no longer does what one of them shows. Then run `python -m docs.draw`, and look at the picture.

When history is read differently, raise `_VERSION` in `history_reader.py`, or old turns keep their old reading.

## Writing

- Plain words in names, comments and docs. A comment says why, not what.
- Mnemosyne learns only from what the developer said and did, never from its own guesses. A trait without their exact words is refused.
