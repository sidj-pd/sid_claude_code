"""Generate one H3 clip. usage: gen.py plate prompt.txt seconds out.mp4 [mod1,mod2|none] [seed] [WxH]"""
import sys, json, random
sys.path.insert(0, ".")
import comfy
plate, pf, secs, out = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4]
voices = [] if len(sys.argv) <= 5 or sys.argv[5] == "none" else sys.argv[5].split(",")
seed = int(sys.argv[6]) if len(sys.argv) > 6 and sys.argv[6] != "r" else random.randint(1, 2**48)
W, H = (int(v) for v in (sys.argv[7] if len(sys.argv) > 7 else "768x1376").split("x"))
text = open(pf).read()
x = max(5, round(secs * 24)); frames = x + (5 - x % 17) % 17
p = {
 "121": {"class_type": "VAELoader", "inputs": {"vae_name": "minimax_h3_video_vae_fp16.safetensors"}},
 "122": {"class_type": "VAELoader", "inputs": {"vae_name": "minimax_h3_audio_vae_fp32.safetensors"}},
 "127": {"class_type": "CLIPLoader", "inputs": {"clip_name": "qwen3vl_32b_minimax_h3_int8_convrot.safetensors", "type": "minimax", "device": "default"}},
 "135": {"class_type": "UNETLoader", "inputs": {"unet_name": "minimax_h3_fl2va_pruned_int8_convrot.safetensors", "weight_dtype": "default"}},
 "158": {"class_type": "LoraLoaderModelOnly", "inputs": {"model": ["135", 0], "lora_name": "minimax_h3_fl2v_turbo_8step_v1.1_768p_comfyui_bf16.safetensors", "strength_model": 0.8}},
 "184": {"class_type": "BasicScheduler", "inputs": {"model": ["158", 0], "scheduler": "simple", "steps": 8, "denoise": 1.0}},
 "148": {"class_type": "ExtendIntermediateSigmas", "inputs": {"sigmas": ["184", 0], "steps": 2, "start_at_sigma": 0.8, "end_at_sigma": 0.0, "spacing": "linear"}},
 "150": {"class_type": "KSamplerSelect", "inputs": {"sampler_name": "euler"}},
 "154": {"class_type": "RandomNoise", "inputs": {"noise_seed": seed}},
 "182": {"class_type": "LoadImage", "inputs": {"image": plate}},
 "130": {"class_type": "MiniMaxH3ImageToVideo", "inputs": {"clip": ["127", 0], "vae": ["121", 0], "prompt": text, "width": W, "height": H, "length": frames, "first_frame": ["182", 0]}},
 "149": {"class_type": "BasicGuider", "inputs": {"model": ["158", 0], "conditioning": ["130", 0]}},
 "153": {"class_type": "SamplerCustomAdvanced", "inputs": {"noise": ["154", 0], "guider": ["149", 0], "sampler": ["150", 0], "sigmas": ["148", 0], "latent_image": ["130", 1]}},
 "133": {"class_type": "VAEDecode", "inputs": {"samples": ["153", 0], "vae": ["121", 0]}},
 "134": {"class_type": "VAEDecodeAudio", "inputs": {"samples": ["153", 0], "vae": ["122", 0]}},
 "119": {"class_type": "VHS_VideoCombine", "inputs": {"images": ["133", 0], "audio": ["134", 0], "frame_rate": 24, "loop_count": 0, "filename_prefix": "survey/clip", "format": "video/h264-mp4", "pix_fmt": "yuv420p", "crf": 14, "save_metadata": False, "trim_to_audio": False, "pingpong": False, "save_output": True}},
}
if voices:
    ins = {"show_info": False}
    for i in range(1, 9):
        ins[f"mod_{i}"] = voices[i-1] if i <= len(voices) else "(none)"; ins[f"strength_{i}"] = 1.0; ins[f"copies_{i}"] = 1
    p["186"] = {"class_type": "MiniMaxH3RefModsLoader", "inputs": ins}
    p["187"] = {"class_type": "MiniMaxH3RefModApply", "inputs": {"conditioning": ["130", 0], "mods": ["186", 0], "override": False, "retention": 0.85, "curve_direction": "constant", "scramble_seed": -1, "curve_shape": "linear", "curve_value": 1.0}}
    p["149"]["inputs"]["conditioning"] = ["187", 0]
pid = comfy.queue(p); print("queued", pid, "frames", frames, "seed", seed, W, H, flush=True)
h, t = comfy.wait(pid, max_s=3600, every=15)
if not h: print("TIMEOUT", round(t)); sys.exit(2)
st = h.get("status", {})
if st.get("status_str") != "success": print("FAILED", json.dumps(st)[:3000]); sys.exit(3)
items = [it for o in h["outputs"].values() for k in ("gifs", "videos") for it in o.get(k, []) if it["filename"].endswith(".mp4")]
items.sort(key=lambda it: "audio" not in it["filename"])
if not items: print("NO VIDEO", json.dumps(h["outputs"])[:1500]); sys.exit(4)
comfy.download(items[0], out); print("saved", out, "in", round(t), "s")
