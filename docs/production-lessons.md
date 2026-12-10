# Production lessons (Dec 2026)

These sit on top of the rules in the katha-junction-production skill.

## Google Flow agent (current workflow)
- Once the plates are locked, the creator attaches all of them to the Flow agent and generates every clip at once, so all clip prompts go together in ONE markdown file (Unruly_Tourist_all_prompts.md is the model).
- The file opens with an agent instruction: the plates in order as Image 1..N, which character is alone in which image, both characters described by their look ("Ramanna, the man in the pale yellow shirt on the right"; "the tourist in the white bathrobe on the left"), and "no line ever moves to the other man".
- Every clip names its start image and who is alone in it. Every line carries its speaker's FULL voice description (never "same voice as before" after another speaker spoke: it drifted Ramanna into the employee's voice).
- The agent confused the two men in the survey episode when this wasn't explicit; the tourist file fixed it.

## Camera move (wide → customer close-up)
- 6 s, structure in the skill. The older "tracks right and moves forward" came out as a zoom. Never make a new angle with an image model (Gemini rebuilt the set: wrong table, typewriter gone, Lay's packets).

## Word budget and truncation
- ~2.5 words/s; end every clip's last line at least 1 s before the end ("finishing by the Nth second"). Ep 17 Clips 7 and 14 were cut off mid-line.

## Typing clips
- Speaking while typing produced gibberish. Pattern that works: types with mouth closed → hands pause → says one word → types again. Three short answers per 6 s clip.
- The plate's Ramanna answers look bland as comments; have him look at the typewriter and type the polite words.

## Policy blocks
- Flow blocked every wording of the Ep 17 money-for-the-bathrobe exchange. Test one change at a time (wording, then plate) directly in Flow, not via the agent. If it won't pass, cut around it.
- Morpheus: Claude won't write prompts that recreate a known film character's costume or speech; the creator generated that shot themselves.

## Voices (locked)
- Ramanna (stall): "natural, conversational, Bangalore Kannadiga-English accent"; letter: "formal, official, slightly pompous reading voice". Full locked profile (use when the voice drifts): "A medium-high, slightly nasal male voice, a middle-aged government-clerk type. Natural and conversational, with dry wit and a hint of sarcasm, real human expression and natural rhythm, never robotic. Clearly Indian English with a distinct Bangalore (Kannadiga) accent." Never "flat"/"deadpan"; add "No deep, booming or dramatic movie-villain voice".
- Crocodile: "slow, low, slightly gravelly middle-aged male voice, patient and worn out, like an old Bangalore resident who has spent years queuing at government offices, Indian English accent".
- IT employee: "irritated, clipped male voice in his early thirties, slightly nasal, fast and exasperated, like a Bangalore software engineer at the end of a fourteen-hour day, clearly Indian English accent with Indian pronunciation, not American or British".
- Tourist uncle: "loud, cheerful, booming middle-aged male voice, fast and over-confident, proud of everything he says, like a jolly businessman uncle at a family wedding, Indian English accent" (no regional lilt).
- Godfather-style line: describe the delivery ("slow, raspy, mumbling, half-whispered old mafia-don voice"), never name the actor.

## Runpod (MiniMax H3)
- Only when the creator asks. Community Cloud pod; quote the hourly price first; download all outputs into chat; terminate the pod AND its volume after. Scripts in tools/runpod-h3/, voice references in audio/voice/.
- H3 works for Ramanna desk shots with his voice reference (4:3, 1024x768); it failed for new customer voices (robotic) and for the survey episode (garbled). Runpod public endpoints have no Omni; Veo 3.1 Fast exists there but the creator dislikes it.
