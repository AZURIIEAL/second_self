# Product

<!-- impeccable:product-schema 1 -->

Written from PLAN.md, README.md, STAGE-5.md and the developer's request. Lines marked *inferred* were not confirmed by the developer.

## Platform

web

## Users

One developer, on a Windows PC, mostly on a large screen with VS Code beside it, sometimes in a narrow window. They run several projects and several AI agents at once, and often work late at night (*inferred* from when their messages were sent).

They come to do three things:

- **Talk to Claude**, in place of the chat panel in VS Code. This becomes the most used surface.
- **Glance**, many times a day: which agent is working, whose turn it is, what was left open.
- **Find back** work from weeks ago, with the reasons behind it.

## Product Purpose

Second Self is a memory of one developer and their work that any AI agent can plug into. It follows the work, remembers it, knows how the developer likes to work, says what was left open, and is the place where they talk to their agents. The part that keeps the memory is called Mnemosyne.

It succeeds when a new session needs no explaining, and when nine out of ten messages in a week are typed here instead of in the editor.

## Positioning

**Attention decides what is close, not the calendar.** Work is warm while the developer is on it, and moves away only because other work got attention. Nothing is ever thrown away, and looking at something again brings it back. Chat apps list conversations by date; this one knows what matters now.

## Operating Context

- Pages: Now (the first), Chat, Memories, About you.
- Agents work for minutes to hours. The developer starts one, looks away, and comes back to see whether it is their turn.
- The conversation contains long Markdown answers, code, diffs, command output, and messages typed quickly with many spelling mistakes. Names of work are often a whole typed sentence.
- About 140 pieces of work in 17 projects today, most of it archived; two to four are warm at a time.
- Agents mostly run in Auto mode, so asking for permission is the exception.

## Capabilities and Constraints

- Local only: the page answers only this machine and loads nothing from the internet.
- Plain HTML, CSS and JavaScript modules, no build step and no dependencies. The Content-Security-Policy is `default-src 'self'`.
- Text from history is shown as text, never as HTML.
- Layers of memory are called Active, Recent and Archive. Work is a "piece of work" or a "memory"; agents are Working or it is Your turn; a question can be Settled.
- One colour means one thing.
- Light and dark, phone width to wide screens.

## Brand Commitments

- Names: Second Self (the product), Mnemosyne (who keeps the memory).
- Voice: plain, short words, no emojis, no filler.

- Look: the developer chose Impeccable's world "Digital design canon, monochrome product marketing". DESIGN.md holds it.

## Evidence on Hand

Real data from the running program. There are no customers, quotes, prices or numbers of users, and none may be implied.

## Product Principles

1. **What matters now comes first.** The rest is one step away, never gone.
2. **Say whose turn it is.** At a glance, from across the desk.
3. **The developer has the last say.** Everything it believes or lists can be corrected, undone or refused.
4. **Show the proof.** A claim about the developer stands on their own words; a claim about the work stands on the conversation.
5. **Never hide what goes to an agent.**

## Accessibility & Inclusion

WCAG 2.2 AA contrast, full keyboard use, visible focus, and `prefers-reduced-motion` are required.
