# Instagram stories

## How we make them
- Ask for or offer text options first when the creator hasn't given the line (they often want to pick or reword). When they give the line, build it straight away.
- Background: a frame of the episode's wide (Ramanna + customer), not a close-up, unless asked. Grab it from the opening wide clip:
  `ffmpeg -ss 0.2 -i wide_clip.mp4 -vf scale=1080:1920:flags=lanczos -frames:v 1 base.png`
  (pick a frame where both faces are visible and natural). Ready bases: stories/base_*.png.
- Render with `tools/story/kj_story.py spec.json` (house style; examples in tools/story/examples/). Typed note on the blank letter sheet: tools/story/typed_note_on_paper_example.py (Special Elite, perspective-warped onto the paper).
- Look at the result before sending (downscale and Read it); fix overlaps and edges, then send with SendUserFile.

## Layout rules
- 1080x1920. Teal banner at y≈215 (below Instagram's profile bar, above the RAMANNA board). Headline block over the table, roughly y 1080–1650. Nothing important below y≈1700 (reply bar).
- Never cover the RAMANNA signboard or a face. Leave a clear gap for the link sticker (usually between the banner/board and a head).
- Emojis don't render in Alfa Slab: draw a heart shape, or put the emoji in the sticker/caption.
- Colour can carry a joke: "MONDAY BLUES?" in pill blue next to a red line set up the blue/red pill ending.

## Story types that worked
| When | Story | Example |
|---|---|---|
| 1–2 days before | Poll on the first gag (no spoiler) | "HOTEL BATHROBE: COMPLIMENTARY?" Obviously 😇 / Return it, uncle 🙄 |
| Before | Question sticker | "What's the most Indian thing your family did on a foreign trip? 👀" |
| Before / release morning | "Tag the uncle" still | "EVERY FAMILY HAS ONE. TAG YOURS. 👇" |
| Release | Launch story + link sticker | "EPISODE 17 · OUT NOW" / "Is the hotel bathrobe complimentary? Uncle thinks so." |
| Release | Poll results + your cheeky line | "47% of you need to return the bathrobe. And your inner uncle." |
| Bonus | Blue Monday line + hook | "MONDAY BLUES? HERE'S A BONUS EPISODE." / "How to fill the company survey without getting fired" |
| Milestone (sincere, not cheeky) | 500K / 1M | "Thank you. Ramanna will keep typing the complaints nobody listens to." / "1 million views for a crocodile who lost his lake. Bangalore's lakes still need more than views. 💚" |
| Later the same day | Ending tease as a poll (only after the first wave watched) | Matrix image: "Which pill are you taking?" |

- Never spoil the ending (the apology flip, the pill, Japan) in pre-release or launch stories.
- Numbers: the creator prefers "500K", "1M" (not "5 lakh").
- Instagram's "Share results" button only exists for 24 h after a poll is posted; after that, rebuild the results as an Instagram-style poll card (`"poll"` in the spec).

## Link sticker labels
Short, warm, one line: "Meet the uncle 🧳", "Meet the crocodile 🐊", "Watch Ep 16 🐊". Avoid "Watch now" on sincere stories.

## Story text for sharing a poll result
Give 3 options with a pick, playing on the winning side (e.g. "53% said return it. Uncle has filed a complaint. 🧳").
