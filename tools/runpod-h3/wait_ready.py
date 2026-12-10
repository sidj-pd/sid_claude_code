import json, time, sys
sys.path.insert(0, ".")
import comfy
t0 = time.time()
while time.time() - t0 < 2400:
    try:
        o = json.loads(comfy._req("/api/object_info", timeout=60))
        unets = o["UNETLoader"]["input"]["required"]["unet_name"][0]
        loras = o["LoraLoaderModelOnly"]["input"]["required"]["lora_name"][0]
        ok = any("fl2va" in u for u in unets) and any("fl2v_turbo" in l for l in loras) and "MiniMaxH3RefModAudioExtract" in o
        print(round(time.time() - t0), "up", ok, flush=True)
        if ok:
            json.dump(o, open("object_info.json", "w")); print("READY"); sys.exit(0)
    except Exception as e:
        print(round(time.time() - t0), "waiting", type(e).__name__, str(e)[:80], flush=True)
    time.sleep(20)
print("TIMEOUT"); sys.exit(2)
