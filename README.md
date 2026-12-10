# Katha Junction kit: Typist Ramanna

Everything a fresh Claude chat needs to produce, post and promote a Typist Ramanna episode without the old chat history. Branch `katha-junction-kit` of `sidj-pd/sid_claude_code` (videos for posting live on the separate `media` branch).

## Start of every new chat
```
git clone --branch katha-junction-kit --single-branch --depth 1 https://github.com/sidj-pd/sid_claude_code.git kj-kit
```
To push changes back (new stories, scripts, post kits), attach the repo with push access first (add_repo owner `sidj-pd`, repo `sid_claude_code`, access `push`), then commit to this branch.
Read the `katha-junction-production` skill, then the doc for the task:

| Task | Read |
|---|---|
| Write an episode (beat by beat) | docs/episodes-and-ideas.md (pipeline, what works) |
| Plates, shot plan, Flow prompts | the skill + docs/production-lessons.md + episodes/ep17-unruly-tourist/ as the model |
| Cut the episode from Flow clips | docs/edit.md, tools/edit/, audio/laughs/ |
| Title, description, caption, tags, pinned comment, replies | docs/post-kit.md |
| Upload and schedule (GitHub → vidIQ → YouTube + Instagram with AI label) | docs/posting.md |
| Stories (teaser poll, launch, results, milestones) | docs/stories.md, tools/story/ |

## Layout
- `fonts/` Alfa Slab One (house headline font), Special Elite (typed letters), Oswald SemiBold + Inter (Instagram-style poll card), Noto Color Emoji.
- `plates/` Ramanna empty wide (the base plate for every new customer), Ramanna close-up facing left, Ramanna letter close-ups.
- `title-cards/` title-only images (edit the latest one's text for a new episode) and the Typist Ramanna logo.
- `thumbnails/` recent thumbnails.
- `stories/` base frames and sample stories (`samples/`).
- `audio/laughs/` the 12 studio-audience tracks; `audio/voice/` Ramanna (and employee) voice references for Runpod H3.
- `tools/story/kj_story.py` story renderer (JSON spec, examples included). `tools/edit/` clip alignment and cut scripts (Ep 17 versions as working examples). `tools/runpod-h3/` ComfyUI MiniMax H3 scripts.
- `episodes/` locked scripts, production plans, all-clip prompt files, post kits and reply banks for Ep 16, the Bonus survey episode and Ep 17.
- `docs/` how-tos above.

Requires: python3 with Pillow (+ numpy for the paper warp), ffmpeg, pocketsphinx (`pip install pocketsphinx --break-system-packages`) for the edit tools.
