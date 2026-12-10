# Cutting an episode from the Flow clips

The creator sends the clips (any order, any file names). Claude cuts the episode with laughs and sends two versions: with laughs and NO_LAUGHS (same timing).

## Steps
1. Copy the clips to `edit/src` as r01..rNN; extract 16 kHz mono WAVs.
2. Identify each clip: free-decode with pocketsphinx, match to the script lines, and make a table Clip | Line | File. Say which clips are missing.
3. Force-align each clip to its lines (tools/edit/align_clips.py: `Decoder(samprate=16000, bestpath=False)`, `set_align_text`, `seg()`), plus an RMS envelope per 100 ms to catch a line cut off before its last word (Flow runs out of time when a clip is over its word budget).
4. Report truncated or repeated lines (e.g. "We left at twelve" said twice) and offer: regenerate, or cut around it (end on the last clean word).
5. Cut (tools/edit/cut_episode_example.py): one segment per line group, trimmed to the speech with ~0.1 s handles. **No dead air. No held/frozen frames mid-episode** (they read as the video hanging); laughs simply roll over the start of the next line. The only freeze is the final frame, with the end laugh into applause.
6. Normalise: scale 1080x1920, 24 fps, per-clip gain to about −20 dB mean; concat.
7. Laughs (audio/laughs): small (04 2.3 s, 02 3.0 s) after jokes, big (01/07 5.4 s) after the beat's top joke, end (03/10 laugh-into-applause) on the freeze. Mix with adelay/afade/amix and an alimiter.
8. Before rendering a full version for a small change (logo, overlay), render only the first ~5 s.
9. Send both files with a short list of what was cut and why.

## Lessons
- Flow sometimes repeats or truncates a line: always check with alignment, not by length.
- If a key clip is blocked by policy (Ep 17 Clip 13, the money exchange), cut the episode without it and drop any line that only makes sense with it ("Money I can attach" went with it).
