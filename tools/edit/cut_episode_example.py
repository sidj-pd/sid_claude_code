"""Cut the Unruly Tourist episode (without Clip 13 / Clip 14): interleave per the edit order,
trim to speech, short holds for laughs, freeze on the last line, lay the studio-audience tracks."""
import os, re, subprocess, sys

D = sys.argv[1]            # tourist/edit
LAUGH = sys.argv[2]        # laughs folder
SRC = f"{D}/src"
FREEZE = 4.5
# (file, t0, t1, hold_after, laugh_kind, laugh_at_in_clip)
SEGS = [
    ("r13", 0.55, 7.45, 0.0, None, None),     # R: So you want me to write... / T: They insulted my family.
    ("r03", 0.95, 1.95, 0.0, None, None),     # R: What did they do?
    ("r08", 0.30, 3.55, 0.0, "small", 2.99),  # T: At checkout, they asked me to return this.
    ("r03", 2.85, 5.20, 0.0, None, None),     # R: Only the bathrobe? Anything else?
    ("r08", 3.55, 8.10, 0.0, "small", 8.08),  # T: The breakfast, sir... We left at twelve.
    ("r03", 5.85, 7.65, 0.0, None, None),     # R: Five hours for breakfast?
    ("r10", 1.05, 4.75, 0.0, "small", 4.06),  # T: ...made it into brunch.
    ("r03", 8.30, 9.95, 0.0, None, None),     # R: At least the room was comfortable?
    ("r10", 5.15, 9.20, 0.0, None, None),     # T: Very small kettle...
    ("r07", 0.15, 2.00, 0.0, None, None),     # R: You cooked rice in the kettle?
    ("r04", 0.40, 1.90, 0.0, "small", 1.15),  # T: And dal.
    ("r07", 8.10, 9.70, 0.0, None, None),     # R: What else did they object to?
    ("r06", 0.85, 8.95, 0.0, "big", 8.90),    # T: airport... One bedsheet. Fourteen people.
    ("r12", 0.40, 2.00, 0.0, None, None),     # R: How was the Vietnamese food?
    ("r05", 0.60, 5.97, 0.0, "big", 5.69),    # T: ...one suitcase of chutneys and pickles.
    ("r12", 3.45, 4.75, 0.0, None, None),     # R: And sightseeing?
    ("r14", 1.00, 8.60, 0.0, "big", 8.28),    # T: ...We don't do queue. We do crowd.
    ("r09", 1.10, 7.94, 0.0, None, None),     # R reads: header (letter wide)
    ("r02", 1.15, 9.98, 0.0, "big", 9.90),    # R reads: body... And how to use a kettle.
    ("r11", 1.20, 3.93, 0.0, None, None),     # T: Next December, we are going to Japan.
    ("r15", 1.20, 5.97, FREEZE, "end", 5.70), # R: To, The People of Japan. Subject: Advance apology. (freeze)
]

def dur(f):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]).decode())

def mean_db(f):
    e = subprocess.run(["ffmpeg", "-hide_banner", "-i", f, "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.search(r"mean_volume: (-?[0-9.]+)", e).group(1))

gain = {c: -20.0 - mean_db(f"{SRC}/{c}.mp4") for c in {s[0] for s in SEGS}}
os.makedirs(f"{D}/seg", exist_ok=True)
files, laughs, t = [], [], 0.0
for i, (c, t0, t1, hold, lg, lt) in enumerate(SEGS):
    vf = ["scale=1080:1920:flags=lanczos", "fps=24", "setsar=1"]
    af = [f"volume={gain[c]:.2f}dB", "aresample=48000", "afade=t=in:d=0.02", f"afade=t=out:st={max(0, t1 - t0 - 0.04):.3f}:d=0.04"]
    extra = []
    if hold > 0:
        vf.append(f"tpad=stop_mode=clone:stop_duration={hold}")
        af.append(f"apad=pad_dur={hold}")
        extra = ["-t", f"{t1 - t0 + hold:.3f}"]
    out = f"{D}/seg/s{i:02d}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t0:.3f}", "-to", f"{t1:.3f}", "-i", f"{SRC}/{c}.mp4",
                    "-vf", ",".join(vf), "-af", ",".join(af), *extra,
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", out], check=True)
    if lg:
        laughs.append((lg, t + (lt - t0) + 0.06))
    files.append(out); t += dur(out)

open(f"{D}/seg/list.txt", "w").write("".join(f"file '{os.path.abspath(f)}'\n" for f in files))
nolaugh = f"{D}/Unruly_Tourist_edit_NO_LAUGHS.mp4"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{D}/seg/list.txt",
                "-c", "copy", "-movflags", "+faststart", nolaugh], check=True)

# rotate through the library so repeats don't sound identical
plan = {"small": [("04_laugh_2.3s.mp3", 0.0, 2.3, 0.55), ("02_laugh_3.0s.mp3", 0.0, 2.6, 0.55), ("04_laugh_2.3s.mp3", 0.2, 2.1, 0.5)],
        "big": [("07_laugh_5.4s.mp3", 0.0, 3.4, 0.6), ("01_laugh_5.4s.mp3", 0.0, 3.4, 0.6), ("07_laugh_5.4s.mp3", 1.0, 3.4, 0.6), ("01_laugh_5.4s.mp3", 0.8, 3.4, 0.65)],
        "end": [("10_laugh-into-applause_7.5s.mp3", 0.0, 7.5, 0.7)]}
idx = {k: 0 for k in plan}
inputs, filt = [], []
for k, (kind, at) in enumerate(laughs):
    f, ss, L, vol = plan[kind][idx[kind] % len(plan[kind])]; idx[kind] += 1
    inputs += ["-i", f"{LAUGH}/{f}"]
    ms = int(at * 1000)
    filt.append(f"[{k+1}:a]atrim={ss}:{ss+L},asetpts=PTS-STARTPTS,afade=t=in:d=0.06,afade=t=out:st={L-1.0:.2f}:d=1.0,"
                f"volume={vol},aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms}[l{k}]")
filt.append("[0:a]" + "".join(f"[l{k}]" for k in range(len(laughs))) +
            f"amix=inputs={len(laughs)+1}:normalize=0:duration=first,alimiter=limit=0.95[a]")
final = f"{D}/Unruly_Tourist_edit.mp4"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", nolaugh, *inputs, "-filter_complex", ";".join(filt),
                "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
                final], check=True)
print("laughs", [(k, round(a, 2)) for k, a in laughs])
print("duration", round(dur(final), 2))
