"""Cut the survey episode from the H3 clips: align each clip to its lines, interleave per the edit order,
freeze on the last wide, add the tag, and lay the studio-audience tracks."""
import json, os, subprocess, wave
from pocketsphinx import Decoder

OUT = "out"
LAUGH = "../laughs"
LINES = {
 "c01": ["so you want me to fill a company survey", "yes sir if i write it i will get fired you write you are polite"],
 "c02": ["how is the work environment", "vibrant", "collaborative", "cool", "do you feel motivated", "highly motivated"],
 "c03": ["toxic", "open office two hundred people one washroom", "ac is so cold i wear a sweater in may", "motivated to resign"],
 "c04": ["does your manager support you", "don't say snake last time one came here with a defamation case", "flexible", "always available"],
 "c05": ["my manager is a snake", "he calls at ten at night just two minutes then one hour"],
 "c06": ["rate your work life balance from one to ten", "ten work is life", "would you recommend this company to a friend", "yes already referred"],
 "c07": ["last holiday i took my laptop to goa", "i referred one friend he stopped talking to me"],
 "c08": ["where do you see yourself in five years", "in this company same position", "any other feedback", "none"],
 "c09": ["in a different company", "where do i start sir"],
 "c10": ["how much sir", "nothing you've paid enough already"],
 "tag": ["send this to your manager anonymously"],
}
# edit order: (clip, line index); laugh after the line: None / 'small' / 'big'
ORDER = [("c01",0,None),("c01",1,None),
 ("c02",0,None),("c03",0,None),("c02",1,"small"),("c03",1,None),("c02",2,"small"),("c03",2,None),("c02",3,"big"),("c02",4,None),
 ("c03",3,None),("c02",5,"big"),
 ("c04",0,None),("c05",0,None),("c04",1,"big"),("c04",2,"small"),("c05",1,None),("c04",3,None),
 ("c06",0,None),("c07",0,None),("c06",1,"big"),("c06",2,None),("c07",1,None),("c06",3,"small"),
 ("c08",0,None),("c09",0,None),("c08",1,"big"),("c08",2,None),("c09",1,None),("c08",3,"small"),
 ("c10",0,None),("c10",1,"applause"),("tag",0,None)]

def dur(f):
    return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f]).decode())

def align(clip):
    f = f"{OUT}/{clip}_v1.mp4"; w = f"{OUT}/{clip}.wav"
    subprocess.run(["ffmpeg","-v","error","-y","-i",f,"-vn","-ac","1","-ar","16000",w], check=True)
    with wave.open(w, "rb") as wv: data = wv.readframes(wv.getnframes())
    words = " ".join(LINES[clip]).split()
    d = Decoder(samprate=16000, bestpath=False)
    d.set_align_text(" ".join(words))
    d.start_utt(); d.process_raw(data, full_utt=True); d.end_utt()
    al = [(x.word.lower().split("(")[0], x.start_frame/100, (x.end_frame+1)/100) for x in d.seg() if x.word not in ("<sil>","<s>","</s>","[NOISE]")]
    try:
        d.set_alignment(); d.start_utt(); d.process_raw(data, full_utt=True); d.end_utt()
        al = [(x.name.lower().split("(")[0], x.start/100, (x.start+x.duration)/100) for x in d.get_alignment() if x.name not in ("<sil>","<s>","</s>","[NOISE]")]
    except RuntimeError:
        print("word-level alignment only for", clip, len(al), "of", len(words), "words")
    spans, k = [], 0
    for line in LINES[clip]:
        n = len(line.split()); seg = al[k:k+n]; k += n
        spans.append((seg[0][1], seg[-1][2]) if seg else None)
    return spans, dur(f)

spans = {}
for c in LINES:
    if os.path.exists(f"{OUT}/{c}_v1.mp4"):
        try:
            spans[c] = align(c)
        except Exception:
            # alignment failed: use the speech chunks found by silence detection
            OVR = {"c06": [(0.0, 3.03), (4.24, 4.52), (5.18, 7.64), (8.54, 10.1)],
                   "c08": [(0.38, 2.38), (3.25, 4.58), (5.52, 6.43), (7.51, 7.95)]}
            print("silence-based spans for", c)
            spans[c] = (OVR[c], dur(f"{OUT}/{c}_v1.mp4"))
json.dump({k:v for k,v in spans.items()}, open(f"{OUT}/alignment.json","w"), indent=1)

# build ranges, merging consecutive lines from the same clip
ranges = []  # [clip, t0, t1, laugh_at_end, lines]
for clip, i, laugh in ORDER:
    if clip not in spans or spans[clip][0][i] is None: continue
    sp, D = spans[clip]
    s, e = sp[i]
    prev_end = sp[i-1][1] if i > 0 and sp[i-1] else 0.0
    next_start = sp[i+1][0] if i+1 < len(sp) and sp[i+1] else D
    t0 = max(prev_end + 0.05, s - 0.18, 0.0) if i > 0 else (0.0 if clip == "c01" else max(0.0, s - (0.8 if clip == "tag" else 0.3)))
    tail = 0.9 if laugh in ("big","small") else 0.3
    t1 = min(e + tail, max(e + 0.08, next_start - 0.08)) if i+1 < len(sp) else D
    if ranges and ranges[-1][0] == clip and ranges[-1][4][-1] == i-1:
        ranges[-1][2] = t1; ranges[-1][4].append(i); ranges[-1][5].append(laugh)
        if laugh == "applause": ranges[-1][3] = "applause"
    else:
        ranges.append([clip, t0, t1, "applause" if laugh == "applause" else None, [i], [laugh]])

os.makedirs(f"{OUT}/seg", exist_ok=True)
VF = "scale=1080:1920:flags=lanczos,fps=24,setsar=1"
segfiles, laughs, t = [], [], 0.0
for n, (clip, t0, t1, laugh, lines, lls) in enumerate(ranges):
    sf = f"{OUT}/seg/s{n:02d}.mp4"
    vf = VF
    if laugh == "applause":  # freeze the final frame under applause
        vf = VF + ",tpad=stop_mode=clone:stop_duration=2.2"
    af = "aresample=48000,apad" if laugh == "applause" else "aresample=48000"
    cmd = ["ffmpeg","-v","error","-y","-ss",f"{t0:.3f}","-to",f"{t1:.3f}","-i",f"{OUT}/{clip}_v1.mp4","-vf",vf,"-af",af]
    if laugh == "applause": cmd += ["-t", f"{t1-t0+2.2:.3f}"]
    cmd += ["-c:v","libx264","-preset","veryfast","-crf","18","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-ar","48000","-ac","2",sf]
    subprocess.run(cmd, check=True)
    d = dur(sf)
    for li, ll in zip(lines, lls):
        if ll:
            laughs.append((ll, t + spans[clip][0][li][1] - t0 + 0.05))
    segfiles.append(sf); t += d
open(f"{OUT}/seg/list.txt","w").write("".join(f"file '{os.path.abspath(s)}'\n" for s in segfiles))
subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",f"{OUT}/seg/list.txt","-c","copy",f"{OUT}/cut_nolaugh.mp4"], check=True)

# laugh tracks: rotate through the library so no two laughs in a row are the same
small = ["04_laugh_2.3s.mp3","02_laugh_3.0s.mp3","09_light-applause_4.5s.mp3"]
big = ["01_laugh_5.4s.mp3","07_laugh_5.4s.mp3","03_laugh-into-applause_7.7s.mp3","10_laugh-into-applause_7.5s.mp3","06_laugh-into-applause_8.0s.mp3"]
inputs, filt, si, bi = [], [], 0, 0
for k, (kind, at) in enumerate(laughs):
    if kind == "small": f, L, vol = small[si % len(small)], 2.4, 0.55; si += 1
    elif kind == "big": f, L, vol = big[bi % len(big)], 3.4, 0.6; bi += 1
    else: f, L, vol = "12_laugh-and-applause_16.3s.mp3", 2.6, 0.65
    inputs += ["-i", f"{LAUGH}/{f}"]
    ms = int(at*1000)
    filt.append(f"[{k+1}:a]atrim=0:{L},afade=t=in:d=0.08,afade=t=out:st={L-0.9:.2f}:d=0.9,volume={vol},aresample=48000,adelay={ms}|{ms}[l{k}]")
mix = "[0:a]" + "".join(f"[l{k}]" for k in range(len(laughs)))
filt.append(f"{mix}amix=inputs={len(laughs)+1}:normalize=0:duration=first,alimiter=limit=0.95[a]")
subprocess.run(["ffmpeg","-v","error","-y","-i",f"{OUT}/cut_nolaugh.mp4",*inputs,"-filter_complex",";".join(filt),
                "-map","0:v","-map","[a]","-c:v","copy","-c:a","aac","-b:a","192k",f"{OUT}/IT_Employees_Survey_H3_edit.mp4"], check=True)
print("ranges", json.dumps([(r[0], round(r[1],2), round(r[2],2), r[3], r[4]) for r in ranges]))
print("laughs", [(k, round(a,2)) for k,a in laughs])
print("duration", dur(f"{OUT}/IT_Employees_Survey_H3_edit.mp4"))
