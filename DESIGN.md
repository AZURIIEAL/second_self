---
name: Second Self
description: The memory of one developer, drawn in one neutral scale with a single lime ring.
colors:
  ink: "#111111"
  past: "#4f4f4f"
  muted: "#656565"
  field: "#8a8a8a"
  line-strong: "#cfcfcf"
  line: "#e6e6e6"
  hover: "#ececec"
  quiet: "#f2f2f2"
  edge: "#f0f0f0"
  sheet: "#fafafa"
  live: "#a6c23f"
  bad: "#b3261e"
  added: "#435511"
  added-wash: "#edf2dc"
  taken: "#8c271f"
  taken-wash: "#f8e8e6"
typography:
  display:
    fontFamily: "Figtree, Segoe UI Variable Text, Segoe UI, system-ui, sans-serif"
    fontSize: "38px"
    fontWeight: 600
    lineHeight: 1.2
    letterSpacing: "-0.032em"
  headline:
    fontFamily: "Figtree, Segoe UI Variable Text, Segoe UI, system-ui, sans-serif"
    fontSize: "30px"
    fontWeight: 600
    lineHeight: 1.2
    letterSpacing: "-0.032em"
  headline-small:
    fontFamily: "Figtree, Segoe UI Variable Text, Segoe UI, system-ui, sans-serif"
    fontSize: "24px"
    fontWeight: 600
    lineHeight: 1.2
    letterSpacing: "-0.032em"
  title-large:
    fontFamily: "Figtree, Segoe UI Variable Text, Segoe UI, system-ui, sans-serif"
    fontSize: "20px"
    fontWeight: 600
    lineHeight: 1.3
    letterSpacing: "-0.022em"
  title:
    fontFamily: "Figtree, Segoe UI Variable Text, Segoe UI, system-ui, sans-serif"
    fontSize: "18px"
    fontWeight: 600
    lineHeight: 1.2
    letterSpacing: "-0.02em"
  title-small:
    fontFamily: "Figtree, Segoe UI Variable Text, Segoe UI, system-ui, sans-serif"
    fontSize: "17px"
    fontWeight: 600
    lineHeight: 1.35
    letterSpacing: "-0.015em"
  body:
    fontFamily: "Figtree, Segoe UI Variable Text, Segoe UI, system-ui, sans-serif"
    fontSize: "15px"
    fontWeight: 400
    lineHeight: 1.55
  answer:
    fontFamily: "Figtree, Segoe UI Variable Text, Segoe UI, system-ui, sans-serif"
    fontSize: "15.5px"
    fontWeight: 400
    lineHeight: 1.62
  control:
    fontFamily: "Figtree, Segoe UI Variable Text, Segoe UI, system-ui, sans-serif"
    fontSize: "14px"
    fontWeight: 500
    lineHeight: 1.3
  detail:
    fontFamily: "Figtree, Segoe UI Variable Text, Segoe UI, system-ui, sans-serif"
    fontSize: "13px"
    fontWeight: 400
    lineHeight: 1.55
  caption:
    fontFamily: "Figtree, Segoe UI Variable Text, Segoe UI, system-ui, sans-serif"
    fontSize: "11.5px"
    fontWeight: 400
    lineHeight: 1.2
  code:
    fontFamily: "Cascadia Code, Cascadia Mono, Consolas, monospace"
    fontSize: "13px"
    fontWeight: 400
    lineHeight: 1.5
rounded:
  inner: "5px"
  control: "8px"
  block: "10px"
  said: "12px"
  sheet: "14px"
spacing:
  tight: "8px"
  row: "14px"
  inset: "24px"
  section: "38px"
components:
  button-main:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.sheet}"
    typography: "{typography.control}"
    rounded: "{rounded.control}"
    padding: "5px 14px"
    height: "34px"
  button:
    backgroundColor: "transparent"
    textColor: "{colors.ink}"
    typography: "{typography.control}"
    rounded: "{rounded.control}"
    padding: "5px 14px"
    height: "34px"
  button-disabled:
    backgroundColor: "{colors.hover}"
    textColor: "{colors.muted}"
    rounded: "{rounded.control}"
  field:
    backgroundColor: "{colors.sheet}"
    textColor: "{colors.ink}"
    rounded: "{rounded.control}"
    padding: "6px 11px"
    height: "36px"
  row:
    backgroundColor: "transparent"
    textColor: "{colors.ink}"
    rounded: "{rounded.control}"
    padding: "8px 10px"
  row-current:
    backgroundColor: "{colors.hover}"
    textColor: "{colors.ink}"
    rounded: "{rounded.control}"
  said:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.sheet}"
    rounded: "{rounded.said}"
    padding: "10px 16px"
  composer:
    backgroundColor: "{colors.sheet}"
    textColor: "{colors.ink}"
    rounded: "{rounded.said}"
    padding: "7px 7px 7px 10px"
---

# Design System: Second Self

## Overview

**Creative North Star: "Attention, in grey"**

Work you are on is black, and it greys as you move away from it. The neutral scale is not a mood here, it is the memory itself: in a list, on the map and in the weight of a name you see how close something is before you read its date.

On top of that scale sits one mark, an open lime ring, and it stands for an agent. Where it turns, an agent is at work. The rest is quiet on purpose: a softly lit ground, one framed sheet, hairlines, and solid black for the thing that is yours to do.

The developer chose the look themselves: Impeccable's world "Digital design canon, monochrome product marketing". From it come the greys, the lime, the tight geometric letters, the hairlines and the framed sheet. What belongs to marketing stayed out: no slogans, no numbers for show, no logos of customers, no tilted screens.

**Key Characteristics:**

- One neutral scale from #fafafa to #111111, and every step has a job.
- One accent, used as a ring and never as text.
- States differ in shape and in word, not only in colour.
- One sheet split by hairlines. No cards inside cards.
- Nothing moves when a page opens. Only what is happening moves.

## Colors

Greys without any warm or cool tint, one lime, and red for trouble. Only the islands on the map have a colour each, pale on the ground and a little fuller on the tab with the name. What stands on one takes a trace of it. The front matter holds the colours by day. By night every token has its own value, chosen on the same scale and not inverted: `static/tokens.css` gives both with `light-dark()`.

| Token | Day | Night | What it is for |
| --- | --- | --- | --- |
| `--ink` | #111111 | #f2f2f2 | text, and work you are on |
| `--past` | #4f4f4f | #bdbdbd | names of work in the archive and of earlier chats |
| `--muted` | #656565 | #a6a6a6 | details, dates, hints |
| `--far` | #8a8a8a | #707070 | dots of work far away |
| `--field` | #8a8a8a | #757575 | the edge of something you can type in |
| `--line-2` / `--line` | #cfcfcf / #e6e6e6 | #474747 / #2e2e2e | edges of buttons / hairlines |
| `--hover` / `--quiet` | #ececec / #f2f2f2 | #2a2a2a / #222222 | current or pointed at / code and tables |
| `--sheet` / `--edge` | #fafafa / #f0f0f0 | #181818 / #0c0c0c | the sheet / the ground at its edges |
| `--solid` / `--on-solid` | #111111 / #fafafa | #fafafa / #111111 | what to do next |
| `--said` / `--on-said` | #111111 / #fafafa | #dedede / #111111 | what you said |
| `--live` | #a6c23f | #a6c23f | the ring |
| `--bad` | #b3261e | #f2938c | what failed, or is about to be taken away |
| `--added` / `--taken` | #435511 / #8c271f | #c3d98c / #f0a8a1 | the two sides of a diff |

### Primary

- **Ink** (#111111): text, active work, and everything that is yours: your words, the main button, Send.

### Secondary

- **Live lime** (#a6c23f): the ring of an agent. On a white button by night it is darker (`--live-on-solid`, #6a8020), so that it stays visible.

### Named Rules

**The Distance Rule.** How dark something is says how close it is. Never make a name grey for decoration, and never make old work black to fill a page.

**The Ring Rule.** Lime means an agent. It turns where one is at work, and stands still on a button that starts one. It is never a text colour, a background or a decoration.

**The Ground Rule.** A pale colour says where one project ends and the next begins, and nothing else. Only islands on the map have one, with what belongs to them: the coast, the tab with the name, and a trace of it in dots and lines. A dot stays exactly as light or dark as its grey would be, so the Distance Rule holds. Names of work stay ink or grey. The colour is never as strong as a mark, and never red or lime.

**The Solid Rule.** Solid black is yours to do or yours to say. One main button in each area.

## Typography

**Text:** Figtree, served from `static/figtree.woff2` (Open Font License, `figtree-OFL.txt`), then Segoe UI. **Code:** Cascadia Code, then Consolas.

Figtree is a tight geometric sans. It stands in for Satoshi, which the world names but whose licence does not clearly allow it in a repository.

### Hierarchy

- **Display** (600, 38px, -0.032em): only "New chat" on an empty chat. 24px on a phone.
- **Headline** (600, 30px, -0.032em): the name of a page. 24px on a phone and above a list.
- **Title** (600, 20, 18 and 17px, -0.02em): the name of one memory, a section, a chat.
- **Answer** (400, 15.5px, 1.62): what an agent said, at most 72 characters wide.
- **Body** (400, 15px, 1.55): the rest.
- **Control** (500, 14px): buttons, lists to pick from, steps.
- **Detail** (400, 13px): project, date, count.
- **Caption** (400, 11.5px): only the page names under their icons.
- On the map: 14px at 650 on a tab for projects, 14px for active work and for what is around you, 12.5px for the rest, 16px for the work in the middle, and 11.5px for the file on a line.
- **Code** (400, 13px): without joined signs, so that `!=` stays two signs.

### Named Rules

**The Three Weights Rule.** 600 for headings and what is active, 500 for what you can press and what is recent, 400 for everything else.

## Layout

- The names of the pages stand on the bare ground (208px). Beside them is the sheet, with 14px of ground around it.
- Chat and Memories are one sheet, split by a hairline: a list (296px, 344px) and what was said, in one centred column of 764px.
- Now and About you lie on the ground itself. Now begins with a band of agents between two lines, each at least 300px wide. Below it is one sheet with the map, as high as the window allows, and beside it a list of 336px. About you puts the claim on the left and your own words, the proof, on the right.
- Steps in width: when Now is narrower than 960px, the list goes under the map; under 1180px the pages become a rail of 84px with their names under the icons; under 820px that rail is a bar at the bottom (58px) and one thing fills the screen.
- On the map the islands move closer together before any letter gets smaller. Under 620px dots have no names until you point at them, and the map gets higher.

## Elevation & Depth

Almost flat. Light comes from above: by day the sheet throws a soft shadow, by night its upper edge catches the light.

### Shadow Vocabulary

- **Sheet** (`--shadow`): `0 1px 2px rgb(17 17 17 / 6%), 0 6px 16px -3px rgb(17 17 17 / 13%)` by day, `inset 0 1px rgb(255 255 255 / 7%)` by night.
- **Lift** (`--lift`): `0 12px 32px -12px`, for what floats for a moment: an open list, the tip on the map, a short note.

## Shapes

Gently rounded, and rounder the bigger it is: what lies inside a control 5px, controls 8px, blocks of code 10px, your words and the box to type in 12px, the sheet 14px. Lines are 1px. Icons are drawn with a 1.6px line and round ends on a grid of 24, and the icon of the current page is filled.

## Components

### Buttons

- **Main** (`.main`): solid, one in each area. New chat and Continue in a chat carry the ring, because they start an agent.
- **Other**: an outline that turns to ink when you point at it.
- **Takes something away** (`.danger`): looks like any other, and turns red when you point at it.
- **Disabled**: a grey plate with grey text, still readable.

### The marks of an agent (`states.js`)

- **Working**: a dark disc with a turning lime ring.
- **Your turn**: an open ring in ink.
- **Needs you**: a solid disc with an exclamation mark, and the words in bold.

They are the same in the list of chats, above the box you type in, in the band of agents and on the map. The word always stands beside the mark. On the map the legend gives it.

### A chat (`.chats > .finder + .chat`)

- Your words: `.you`, a solid plate on the right.
- An answer: `.agent-said`, plain text without a frame. It never moves while it is written.
- A step: `li.step`, on a thin thread. It says what was done, then how it went if that needs saying ("at work", "did not work", "stopped"), and unfolds to a diff or the output.
- A request: `.request`, the only box with an ink edge, because it waits for you. A command in it is always shown whole.
- The box to type in: `.composer`, always at the bottom. Its Send button turns solid once there is something to send.

### Rows (`.row`)

A mark or a dot, a name, and one line of details. `active`, `recent`, `archive` and `earlier` set weight and tone.

### Fields

A darker edge than any button, so you see where you can type. Focus makes the edge 2px of ink. The lists to pick from, the radios and the checkboxes are drawn in the same line as the icons.

### Locks

Whether others may ask about a project. The same lock is beside the name of a project on the map and in a row under Team. An open one is a line, a closed one is filled, and the word stands beside it ("Open", "Only you") or in the tip. On the map an open lock shows while you point at the project, and always where there is no pointer. A closed one always shows.

### The switch (`.switch`)

For something that is on or off for the whole group, and there is only one: "Others can read my chats". The word (On, Off) and the side the knob is on say how it stands, and solid ink fills it when it is on. Under it stands what that means right now, with numbers.

### The work of somebody else (`.person`)

The same map, lists and chats as your own, so there is nothing new to learn. What tells them apart: a way back to Team above the name, the name as the title, two tabs (Map, Chats), and nothing that changes anything. No locks are drawn there. Where there is nothing to see, one framed sheet says why and what would change it.

### The log (`.log`)

One line for each thing that happened, the latest at the top, under the name of its day. A question has its mark, who asked about what, the question in ink, and how it ended in a word. It unfolds in place to the answer. What needs you has the solid disc with an exclamation mark, as everywhere. What you type in a line stays there while the page keeps reading.

A visit is one line too, with an eye: who looked, and unfolded, the chats they opened.

A person who is online has a filled dot in ink, and one who is not has an empty ring. It is no agent, so it is never lime.

### The map

Every project is an island: a flat patch in a pale colour of its own, with a soft coast around it and its name on a tab above it. Every piece of work is a dot. It is bigger the more was said, and greys with distance. A lime ring is an agent at work, an ink ring is an agent that waits for you.

- **The colour** of an island is one of eight hues (`grounds.js`), all equally light: `oklch(96.3% .018 …)` by day and `oklch(24.5% .022 …)` by night, a little stronger while you point at its name. The coast is one thin line, `oklch(89% .04 …)` and `oklch(35% .04 …)`, and it is round, never a polygon (`coast.js`). A new project gets the hue least like those around it, and then keeps it: the browser remembers it. With more than eight projects a hue comes back further away, so the name always says which project it is.
- **The tab** has the hue of its island, fuller: `oklch(90.5% .045 …)` by day and `oklch(34% .05 …)` by night. It is what makes the name of a project stand out from the names of work, which are as big. Pressing it brings you closer. The lock stands beside it, and once you are close, the way to the memories of that project does too. When the coast is out of sight, the tab stays at the edge of the map.
- **Coming closer** (`camera.js`): click an island, turn the wheel, use two fingers, the buttons in the corner, or `+`, `-` and `0`. What you point at stays under the pointer. The distances grow and the dots only a little, so there is room for names: from 1.5 times on, old work tells its name too. Drag to move. Escape, or the third button, shows all of it again. The wheel still scrolls the page when you see all of the map and turn it down.
- **A line** means that two pieces of work used the same files. It is dotted where it goes from one project to another, runs under the islands there, and turns to ink for what you point at or stand in front of. From afar only the strongest are drawn, just enough to see what hangs together (`backbone.js`). From twice as close on all are there, the weaker ones paler.
- **In front of something**: the work or the file you clicked goes to the middle, and what belongs to it stands around it, the closest at the top. The dots walk there (380ms), so that you do not lose sight of them. Back, All work and Escape lead out again.
- **Names** are written where they cover nothing. What is near comes first, and the rest shows its name when you point at it. Only work with an agent always has its name.
- **Beside it** is a list that scrolls by itself: what needs you, or what is known about the work you clicked. Everything on the map can be reached there or by the search, without a pointer.
- **It keeps still**: an island stays where it was, also tomorrow. The browser remembers the places for each size of window (`anchors.js`). They only change when everything could be much further apart otherwise.

## Do's and Don'ts

### Do:

- **Do** say every state in a word as well as a mark.
- **Do** keep text at 4.5:1 and marks at 3:1 or better, by day and by night.
- **Do** let long text wrap, or show that it goes on.
- **Do** keep movement to 150ms for a touch, and to the ring and the dots that walk for the rest. With reduced motion nothing turns.

### Don't:

- **Don't** use lime for text, for a logo or for decoration.
- **Do** keep the logo as it is, orange dots included. The developer asked for it. It is the only orange on the page.
- **Don't** add a second accent. Red is for trouble, olive and brick are for diffs, and the pale colours stay on the islands.
- **Don't** put a card in a card. Use a hairline.
- **Don't** animate anything in when a page opens or while an answer is written.
- **Don't** put slogans, invented numbers or praise on the page.
