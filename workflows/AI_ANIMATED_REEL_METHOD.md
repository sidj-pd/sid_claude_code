# AI Animated Reel — Production Method

Katha Junction's way of making wordless (or light-dialogue) AI-animated comedy reels, from first idea to posted reel. Built on *Eshwar & Beera* Eps 1–4 and the ruined-fort pilot (Dec 2026). Reuse it for any new story or series.

---

## 0. For Claude: how to use this file

Sid will point a new chat at this file. Read all of it before replying, then:

1. Work in the order of the phases below. Don't skip ahead (no prompts before the beats are locked, no pod before the plates are planned).
2. Sid makes every creative decision. Claude proposes, Sid picks.
3. Sid's standing rules (section 9) apply to every output.
4. If the story uses a new series, ask Sid for the character sheets and a one-line style note, and add a series appendix like section 11.

**Roles**
- **Sid:** picks the story beats, approves the plates and clips, uploads the character sheets, the intro card and the music.
- **Claude:** proposes the beats, writes the shot plan and all the prompts, runs the Runpod batch, checks the clips (contact sheets), cuts the episode and posts it.

---

## 1. Phase 1: story, beat by beat

- **Never write a full draft.** Lock one beat at a time.
- For each beat, offer **2–3 options (A/B/C)**, mark one as "my pick", and give the reason in a sentence or two. Production cost is a valid reason: fewer plates, fewer characters to keep track of.
- **Keep characters in character.** In the fort pilot, a "Beera gets scared" beat was rejected because Beera is a smug ram who never gets scared. Check every option against each character's fixed trait.
- **Cut beats that fight the premise.** Sid often merges or drops beats ("we can just skip this beat"). Follow his structure.
- **Give a one-line theme or proverb** if the story has one. The fort pilot is "fortune favours the brave / those who dared, rule". The ending should show it without words.
- **Sound can carry a beat.** An echo, a bell fading into the dark or a screech saves plates.
- When all the beats are locked, give a short numbered recap of the whole story.

**Shape that works (~30–50 s):** the setup and the hero's fear or problem → the confident character acts → the surprise → the confident character wins → a button reaction shot (a sigh, a look, a sneeze).

---

## 2. Phase 2: shot plan

Write it as a table: `# | Shot (wide/close) | Plate | What happens | Length`.

- **Flat theatre-stage staging.** One set, one fixed screen geography. Write it down, e.g. "gate at the centre, Eshwar and Kencha screen-left of it, the parade exits screen right". Every prompt keeps to it.
- **Alternate shots.** Consecutive clips switch between wide and close, or between characters. Never two clips in a row on the same plate.
- **Use as few plates as possible.** Aim for 3–5 plates per episode, and reuse them across non-consecutive shots.
- **First-and-last-frame mode** for any shot where something appears or changes (the crown, a line of sheep, a painted canvas, a camera move). Use a start frame alone for simple action.
- **Clip lengths** are 4, 6, 8, 10 or 15 s only. Closes are usually 4 s, wides 6–8 s.
- **Intro card** (~5 s, the series' existing file) goes at the start.
- Ballpark the total running time in the plan.

---

## 3. Phase 3: plates (one set, one camera)

The continuity method: **every plate comes from the same master wide**, by moving a virtual camera through it, so the set, the props and the light never drift.

### 3.1 Master wide (H3-Image, text + references)
- Attach the character sheets as references (`<Picture 1>` = Eshwar, `<Picture 2>` = Beera, …) and describe the set in words.
- **Don't attach an old plate whose environment you don't want copied.** The model copies the layout and the landscape (an old wide once turned the Deccan grassland into the African savanna).
- Describe the region specifically, e.g. "North Karnataka Deccan plateau: dry red soil, sparse scrub, neem and babool trees, black basalt rocks". Name any unwanted landmarks so they stay out of later prompts (cactus, temple gopuram).

### 3.2 Other angles: a camera move in the video model, then grab the frame
- Run a short **4 s H3 video clip** from the master: a **90° arc, push-in or dolly** to the close or over-the-shoulder angle you need. Locked subjects, minimal motion, the camera's path described explicitly.
- **Don't go past 90° per clip.** 180° orbits fail: the model cuts instead of moving. For a reverse angle, chain two 90° clips.
- Grab the last frame:
  `ffmpeg -sseof -0.2 -i move.mp4 -update 1 -frames:v 1 -q:v 1 grab.png`
- The grab is ~1344×768 and may be soft or motion-blurred, so go on to step 3.3.

### 3.1a Coverage: keep it simple (Ep 5 lesson)
- **One wide plus two side angles**, one on each character's side of the same 180° line. That's all the coverage an episode needs.
- **No elaborate setups:** no 180° reverses, orbits, crane moves or multi-shot generations. Each one cost credits and broke continuity in Ep 5.
- **Story = setup and delivery.** One setup, one payoff, then the button. No extra beats.

### 3.2a Spatial continuity at every cut (check before generating any close)
- **A close must match the character's position and body direction at the end of the shot before it.** Write both down per cut: where he stands relative to the doorway (beside it / in front of it) and which way his body and face point (toward camera-left, toward the door, etc.).
- **The 180° line:** the wide sets which side the camera is on. A close from that same side is always safe.
- **A reverse angle (camera on the far side, e.g. inside the doorway looking out) is only valid when the character is already facing that direction** in the previous shot, as with over-the-shoulder → reverse. Never cut from a wide where he stands beside the doorway facing left to a reverse where he stands square in front of it facing in. (Ep 5: the reverse close after the step-in wide broke this.)
- If the close needs him in a new spot or new facing, the previous shot must show him moving into it.

### 3.2b Read the plate before writing any motion prompt
- List what the first frame shows: where each hand is and what it holds, which way body and face point, the props, who is in frame.
- Write only actions that are physically possible from that exact pose, and spell out the mechanics. Example: both hands on the stick → "keeping his upper hand on the stick, he lets go with his lower hand and reaches it forward". Never write "his free hand" unless the plate shows one.
- Anything vague gets improvised by the model (Ep 5: "free hand reaches forward" on a two-hands-on-stick plate made him drop the stick and lunge with both hands).

### 3.3 Clean up and change state (H3-Image edit)
- Feed the grab plus the character sheets into H3-Image as an edit: "same image, same composition, sharp, clean detail; match the characters to the references." This fixes drift without moving anything.
- **Make state changes as an edit of the master**, not a fresh generation: the crown on Beera, the line of sheep, the canvas painted. The set stays identical.
- **Big changes get a fresh full prompt on the base image**, not repeated edits on the latest result, because quality degrades with each edit. Keep edit prompts minimal and change only what's asked.

Sid approves every plate before any motion clip is generated.

---

## 4. Phase 4: prompt rules

All prompts go in code blocks. Deliver motion prompts **one clip at a time, in story order**. When running the batch on the pod, write them all into the episode file.

### 4.1 Structure (every image, edit and motion prompt starts with `Style:`)
```
Style: <series style line>. 16:9.
Scene: <brief but specific description of this shot's set and camera — never "same as before">
Characters: <only the characters visible in this frame, with key costume/prop details>
Action:
0–2 s: <who does what, with screen direction>
2–4 s: ...
Sound: <ambience and effects; dialogue with the voice description built in, if any>
Camera: locked.   (or the exact move)
Clean image throughout: no dots, blotches or marks on the camera lens or screen.
Clip length: 6 seconds
```

### 4.2 Wording rules
- **Never use "cute".** It makes the textures smooth and round. Ask for "natural, slightly matte textures".
- **Never mention characters who aren't in the frame,** or the model adds them.
- **Give every move a screen direction** (screen left/right, toward the camera). Name hands by their screen side.
- **Turn the whole body, not just the head:** "turns his whole body to face screen right".
- **Weather is constant:** "rain falls steadily and never stops."
- **Keep movement minimal and natural.** No exaggerated acting, no added business, and background characters hold their pose ("Kencha stays sitting still, never breaks pose").
- **No laugh tracks, no typewriter sounds.** Sid adds those in the edit.
- **Non-English dialogue** goes in native script plus a `Pronunciation:` line.
- **Each dialogue line goes in exactly one clip.** Pack several lines by the same character into one clip on that character's plate.
- **Don't ask for watermark removal** in image prompts. It triggers a refusal.

### 4.3 Known failure modes, with fixes
| Problem | Fix |
|---|---|
| "spots" / "darkening spots" put dots on screen | Avoid the word; add the clean-image line |
| Whip zoom between two different framings | Two clips plus a zoom transition in the edit |
| Camera orbit of 180° | At most 90° per clip, or first-and-last-frame mode |
| Tying knots, fine hand work | Jump-cut to a plate where it's already done |
| Complex crowd choreography | Generate the end frame and use first-and-last-frame mode |
| Placing one object in front of another (image) | Write a fresh prompt rather than repeating edits |
| A falling object at the end of an intro | Leave it out (it read as something unpleasant) |
| A flame near a character's head gets blocked | Torch at arm's length, away from the body |
| A headbutt goes the wrong way | The character turns to face the target first; charge, then bounce back |
| A splash comes out as ribbons; drops fall from above | Drops burst toward the camera; keep the best take |
| A hoof or hand enters from the wrong side | It enters from the camera's direction, toward a named spot |
| A character duplicates or vanishes mid-clip | Trim the clip in the edit |

**Regeneration limit:** at most 2 re-runs per clip, then simplify the action or change the approach.

---

## 5. Phase 5: Runpod batch (Claude runs it)

### 5.1 The setup (use exactly this)
| Setting | Value |
|---|---|
| Cloud | **Community only**, never Secure |
| GPU | **1× RTX PRO 6000 Blackwell Workstation Edition, 96 GB** (about $1.69/hr in Dec 2026) |
| Template | `dunz9ocpnc` (ComfyUI, MiniMax H3) |
| CUDA | `minCudaVersion` 13.0 |
| Pods | **One.** Never two pods, never multi-GPU |

**One pod runs both models.** The H3 video model and H3-Image share the Qwen3-VL text encoder, and ComfyUI swaps the diffusion models between workflows. 96 GB holds everything we use:
- **Video:** `minimax_h3_fl2va_pruned_int8_convrot`, ~21 GB, comes with the template. Use `ref2va` for multi-reference shots.
- **Image:** add from `Comfy-Org/MiniMax-H3-Image`: `diffusion_models/minimax_h3_image_pruned_int8_convrot.safetensors` (~21 GB), plus its VAE from the same repo.
- **Shared:** the text encoder and the video and audio VAEs.

**Model settings:** open-weights video is 768p (native 16:9 is 1344×768, 24 fps, up to ~15 s). H3-Image runs at 6 steps, guidance 1. Use the int8 ConvRot builds; never bf16 (40–66 GB per model, which forces a bigger GPU for no visible gain at our size).

### 5.2 Economics: keep spend at the minimum
- **96 GB is the ceiling.** Never pick a GPU with more memory than this (H100, H200, B200 or multi-GPU). Our approach doesn't need it, and they cost several times more an hour.
- **Quote the live hourly price to Sid and wait for his yes** before creating anything billable. If the RTX PRO 6000 isn't available on Community, report that and suggest waiting or another ≤96 GB card with its price. Don't switch on your own.
- **Get everything ready before the pod starts.** The prompt file is written, the character sheets and plates are in hand, the episode file is complete. The pod runs only while it's generating.
- **Batch everything into one session:** plates, then all the motion clips, then the re-runs. No starting the pod for a single clip.
- **Test the first clip before batching.** Run one clip, check it, then queue the rest. A broken workflow found early costs minutes, not an hour.
- **Don't pay for long idle GPU time.** Stopping a pod releases the GPU: GPU billing ends and the models are unloaded from GPU memory. Only the volume disk (`/workspace`) is kept, billed at $0.20/GB/month while stopped (100 GB ≈ $0.03/hr). The container disk is wiped.
  - At pod start, check where the template keeps the models. If they're on the container disk, stopping deletes them and they'd have to be downloaded again.
  - Restarting costs a few minutes of reloading the models. Someone else may also have rented the GPU in the meantime ("zero GPU"), which means migrating the pod or making a new one.
  - **Rule:** keep the pod running for short waits (under ~30 min; 30 min idle ≈ $0.85). Stop it only for longer breaks.
- **Size the disk just enough** for the model files plus ~20 GB headroom. No oversized volumes.
- **Generate at the native 768p,** with no upscaling on the pod. Upscaling, if ever needed, happens off the pod.
- **Limit re-runs:** at most 2 per clip, then simplify the action rather than regenerating again.
- **Clean up immediately.** When the batch is done and the clips are downloaded, **terminate the pod AND delete the volume** the same session. A forgotten volume keeps billing. Confirm with a pod list that nothing is left running.

### 5.3 Run order
Master wide → camera-move clips → grabs → cleanup and state edits → Sid approves the plates (stop the pod only if he'll be away for more than ~30 min) → test clip → all motion clips in one batch → contact sheets → flag the bad clips → re-runs (max 2) → download → **terminate the pod and delete the volume** → list pods to confirm.

### 5.4 Budget and reporting
- **Benchmark:** Ep 4 cost about **$2.40** (~1.4 GPU-hours at $1.69/hr). The target is the same or less per episode.
- **Report after every episode:** GPU hours, total cost, number of clips and re-runs, cost per finished second, and Sid's hands-on time (target under ~1.5 h). Add it to the episode file's run log.
- If an episode is heading over ~$4, pause and tell Sid before continuing.

---

## 6. Phase 6: assembly (Claude cuts it)

- Use ffmpeg. Check every clip with a contact sheet before cutting.
- **No dead air.** Trim each clip to its action.
- Order: intro card, then the shots in plan order. Music and sound effects come from Sid's files.
- **Instagram: post the plain 16:9 original.** It beat the stacked 9:16 with a blurred fill and hook text (5,667 vs 1,369 views; 9.1% vs 42.4% skip rate). The feed crops to 4:5, so keep the action in the centre.
- When testing a small change to the edit, render only the first ~5 s.
- Add the "Powered by MiniMax H3" credit (see section 8).

---

## 7. Phase 7: posting (Claude posts through vidIQ)

The sandbox can't upload local files to vidIQ directly. The route that works:

1. Push the final MP4 to `sidj-pd/sid_claude_code`, branch **`media`**.
2. `vidiq_video_upload` with `https://raw.githubusercontent.com/sidj-pd/sid_claude_code/media/<file>.mp4`.
3. **Instagram:** `vidiq_instagram_publish_reel` as a trial reel, `trialParams {"graduationStrategy":"MANUAL"}`, `isAiGenerated: true`. Poll by containerId. Find the account with `vidiq_social_account_list`.
4. **YouTube Short:** `vidiq_social_post_draft_create` → `vidiq_social_post_publish` → `vidiq_social_post_status` (categoryId 1, public). There's no AI-label field, so put the AI note in the description; Sid ticks "altered or synthetic content" in YouTube Studio.
   - The free plan allows 3 YouTube uploads a day, resetting at midnight Pacific.
5. Captions and descriptions are SEO-optimised and keyword-rich, with no list of previous episodes.
6. Sid shares trial reels to followers himself (usually at 6 pm IST) and adds the location himself.

---

## 8. Licence note (MiniMax H3 open weights)

Locally run H3 is under the MiniMax H3 Community License. Free use applies outside the US, EU, UK and Korea for under $20M yearly revenue, **with a "Powered by MiniMax H3" credit**. Put that credit in every caption or description, or on an end card, for anything made on the pod. Re-check the licence if the terms change.

---

## 9. Sid's standing rules (always apply)

- Work beat by beat. No full drafts.
- Every image, edit and motion prompt starts with `Style:`. Prompts go in code blocks, and every motion prompt states its clip length (4/6/8/10/15 s).
- Long outputs (whole shot plans, prompt sets) go in a markdown file, not pasted inline.
- Spend credits economically: few plates, each line or beat in one clip only.
- Alternate between wide and close, or between characters.
- Minimal, natural movement; nothing beyond what the plate and the beat need.
- Give fresh prompts for big changes; keep edits minimal.
- Confirm before generating anything that depends on something unknown (a meme, a trend, a reference Claude doesn't know).
- Don't ask unnecessary clarifying questions; make reasonable calls and flag them.

---

## 10. Episode file template

Each episode gets one file, `workflows/episodes/<Series>_Ep<N>_<Title>.md`, containing:
1. The locked beats (numbered recap)
2. The staging map (screen geography in one line)
3. The shot plan table
4. Plate prompts: the master wide, the camera-move clips, the cleanup and state edits
5. Motion prompts, one per shot, in order, each with its clip length
6. A run log: pod id, cost, regenerations, flags
7. The cut list and posting copy (Instagram caption, YouTube title and description)

---

## 11. Series appendix: *Eshwar & Beera* (example)

- **Format:** wordless ~30–50 s comedy reels about village life in North Karnataka. 16:9.
- **Style line:** "Pixar-like 3D animation with natural, slightly matte textures, warm soft daylight, flat theatre-stage staging." (Never "cute".)
- **Eshwar:** shepherd boy; red checked head towel, sage-green vest, baggy khaki shorts with a rope belt, tall bamboo stick, barefoot. Easily scared, kind-hearted, always loses.
- **Beera:** ram with spiral horns and a brass bell on a leather collar; always chewing, smug, never scared, wins every episode.
- **Kencha:** small reddish-tan village dog with a white chest and a red string collar; Eshwar's sidekick.
- **The flock:** sheep; one can wander off and drive a plot.
- **Episodes:** Ep 1 rain/umbrella · Ep 2 Hunase (tamarind) · Ep 3 cave paintings · Ep 4 the painting / Starry Night sneeze · Pilot (Dec 2026) the ruined fort.
- **Fort pilot beats:** a sheep wanders into the dark fort gate; Eshwar and Kencha freeze at the threshold → Beera struts in → bats burst out over Eshwar while Beera's bell jingles calmly inside → Beera walks out wearing a rusty crown, the sheep following, and the whole flock falls in line → Beera looks back with a smug look and walks on; Eshwar lowers his stick and sighs. Theme: those who dared, rule.
