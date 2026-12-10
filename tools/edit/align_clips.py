"""Align each tourist-episode clip to its script lines; write spans to align.json."""
import json, re, subprocess, wave, sys
from pocketsphinx import Decoder

D = sys.argv[1]
LINES = {
 "c01": ["so you want me to write a complaint letter to a hotel in vietnam", "yes sir they insulted my family"],
 "c02": ["what did they do", "only the bathrobe anything else", "five hours for breakfast", "at least the room was comfortable"],
 "c03": ["at checkout they asked me to return this", "the breakfast sir fourteen of us went at seven we left at twelve"],
 "c04": ["we went in for breakfast and made it into brunch", "very small kettle sir we could cook only rice in it"],
 "c05": ["you cooked rice in the kettle", "did the other guests complain", "where", "what else did they object to"],
 "c06": ["and dal", "about the noise sir we were only playing antakshari", "in the hotel lobby very good acoustics"],
 "c07": ["the airport authority says we can't eat at the terminal", "sir we were very disciplined one bedsheet fourteen people fourteen paper plates"],
 "c08": ["how was the vietnamese food", "and sightseeing"],
 "c09": ["we don't know sir we carried one suitcase of chutneys and pickles"],
 "c10": ["at the boat jetty they asked us to stand in a queue", "sir we are indians we don't do queue we do crowd"],
 "c11": ["to the manager hotel in vietnam subject apology on behalf of indians"],
 "c12": ["respected sir please do not judge all indians most of us know how to stand in a queue and how to use a kettle"],
 "c14": ["sir money i can attach manners i can't"],
 "c15": ["next december we are going to japan"],
 "c16": ["to the people of japan subject advance apology"],
}
FILES = {"c01": "r13", "c02": "r03", "c03": "r08", "c04": "r10", "c05": "r07", "c06": "r04", "c07": "r06",
         "c08": "r12", "c09": "r05", "c10": "r14", "c11": "r09", "c12": "r02", "c14": "r01", "c15": "r11", "c16": "r15"}
SUBS = {"antakshari": "antakshari", "dal": "dal", "bedsheet": "bed sheet", "sightseeing": "sightseeing", "vietnamese": "vietnamese"}

def words_ok(d, ws):
    out = []
    for w in ws:
        if d.lookup_word(w) is None:
            # unknown word: drop it from the alignment text (timing comes from neighbours)
            continue
        out.append(w)
    return out

res = {}
for c, lines in LINES.items():
    r = FILES[c]
    with wave.open(f"{D}/src/{r}.wav", "rb") as f:
        data = f.readframes(f.getnframes())
    dur = len(data) / 2 / 16000
    d = Decoder(samprate=16000, bestpath=False)
    per_line = [words_ok(d, " ".join(SUBS.get(w, w) for w in l.split()).split()) for l in lines]
    allw = [w for l in per_line for w in l]
    try:
        d.set_align_text(" ".join(allw))
        d.start_utt(); d.process_raw(data, full_utt=True); d.end_utt()
        al = [(x.word.lower().split("(")[0], x.start_frame / 100, (x.end_frame + 1) / 100) for x in d.seg()
              if x.word not in ("<sil>", "<s>", "</s>", "[NOISE]")]
    except Exception as e:
        print("align failed", c, e); al = []
    spans, k = [], 0
    for l in per_line:
        seg = al[k:k + len(l)]; k += len(l)
        spans.append([round(seg[0][1], 2), round(seg[-1][2], 2)] if seg else None)
    res[c] = {"file": r, "dur": round(dur, 2), "spans": spans, "nwords": len(al), "expected": len(allw)}
    print(c, r, res[c])
json.dump(res, open(f"{D}/align.json", "w"), indent=1)
