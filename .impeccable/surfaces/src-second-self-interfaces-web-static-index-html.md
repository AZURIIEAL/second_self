---
version: 1
slug: "src-second-self-interfaces-web-static-index-html"
primary_target: "src/second_self/interfaces/web/static/index.html"
related_targets: ["src/second_self/interfaces/web/static/style.css","src/second_self/interfaces/web/static/chat.css"]
---

# Second Self, the whole page

**Scope:** all four pages: Chat (the first and most used), Now, Memories, About you. Look, layout and labels of the page only; no change to what the program does.
**Mode:** Operate. **Audience:** one developer, many short looks a day, a large screen with VS Code beside it, sometimes a narrow window, by day and late at night.
**Job:** talk to Claude; see at a glance which agent works and whose turn it is; find old work back.
**Constraints:** plain HTML, CSS and JavaScript, nothing from the internet, text shown as text. No slogans, invented numbers, logos or product shots. Lime is a mark, never text. States never rest on colour alone. Light and dark, phone to wide.
**Chosen by the developer:** "let impeccable buidl digital-design-canon-monochrome-product-marketing-hero.webp"
**Not used:** Satoshi, because its licence does not clearly allow it in a repository. Figtree (Open Font License) stands in for it.

## Direction contract

- **THESIS:** One neutral scale carries the memory itself: work you are on is black, and it greys as you move away. Refuses the chat tool that is grey for no reason and puts blue on everything.
- **OWN-WORLD:** Seven greys from #FAFAFA to #111111 on a softly lit ground, hairlines, one framed sheet with a soft shadow, a tight geometric sans in few weights, solid near-black for what is yours to do. One accent, an open lime ring, and it only ever means an agent is at work.
- **STORY:** You arrive, see the rings and know who works and who waits for you, answer, and go back to your code. Anything older is one search away.
- **FIRST VIEWPORT:** Chat. Page names on the bare ground at the left, 208px. Beside them one framed sheet to the edges of the window, split by a hairline: the chats (296px) under a black "New chat" button with the lime ring, and the conversation in one centred column. Your words are solid near-black plates, Claude's are plain text, steps hang on a thin thread. The box to type in stays at the bottom, its Send button is the only black in reach.
- **FORM:** World digital-design-canon-monochrome-product-marketing, dealt as challenger 4 and chosen by the developer over the assigned direction. seed:8f5437c980c69d25
- **FINISH:** "unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance"

**Signature:** the ring. The same mark in the list of chats, on a running step, above the box while Claude works, in the band of agents on Now, and on the map. It turns slowly while the agent works.
**Motion:** state only. The ring turns, dots on the map drift outwards, hover and focus take 150 ms. Nothing enters on load, and an answer that is being written never animates.
