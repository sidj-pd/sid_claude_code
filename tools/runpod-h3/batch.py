import sys, json, subprocess, time
sys.path.insert(0, ".")
import comfy
for f in ("plate_wide.png","plate_emp.png","plate_ram.png","../voice/ramanna_ref1.wav","../voice/ramanna_ref2.wav","../voice/ramanna_ref3.wav","../voice/employee_ref1.wav"):
    for a in range(5):
        try: print(comfy.upload(f), flush=True); break
        except Exception as e: print("upload retry", f, e, flush=True); time.sleep(10)
p={"2":{"class_type":"VAELoader","inputs":{"vae_name":"minimax_h3_audio_vae_fp32.safetensors"}}}
refs=[("ramanna_ref1.wav","ramanna_voice_v2_1","Ramanna, Indian male clerk voice, natural and conversational, Bangalore Kannadiga English accent"),
      ("ramanna_ref2.wav","ramanna_voice_v2_2","Ramanna, Indian male clerk voice, natural and conversational, Bangalore Kannadiga English accent"),
      ("ramanna_ref3.wav","ramanna_voice_v2_3","Ramanna, Indian male clerk voice, natural and conversational, Bangalore Kannadiga English accent"),
      ("employee_ref1.wav","employee_voice","Young Bangalore IT employee, irritated, clipped, slightly nasal, Indian English accent")]
for i,(f,n,d) in enumerate(refs):
    p[f"1{i}"]={"class_type":"LoadAudio","inputs":{"audio":f}}
    p[f"3{i}"]={"class_type":"MiniMaxH3RefModAudioExtract","inputs":{"audio":[f"1{i}",0],"audio_vae":["2",0],"name":n,"max_seconds":30.0,"max_tokens":5120,"budget_policy":"truncate","concept_type":"voice","description":d,"subfolder":"","save":True}}
    p[f"4{i}"]={"class_type":"MiniMaxH3RefModSave","inputs":{"mods":[f"3{i}",0],"filename_prefix":"","subfolder":""}}
pid=comfy.queue(p); h,t=comfy.wait(pid,max_s=900,every=5)
print("mods", round(t), (h or {}).get("status",{}).get("status_str"), flush=True)
R="ramanna_voice_v2_1,ramanna_voice_v2_2,ramanna_voice_v2_3"; E="employee_voice"
jobs=[("c01","plate_wide.png",10,R+","+E),("c04","plate_ram.png",10,R),("c05","plate_emp.png",8,E),("c06","plate_ram.png",10,R),
      ("c07","plate_emp.png",8,E),("c08","plate_ram.png",8,R),("c09","plate_emp.png",6,E),("c10","plate_wide.png",6,R+","+E),("tag","plate_ram.png",5,R)]
for name,plate,secs,v in jobs:
    for attempt in range(2):
        r=subprocess.run(["python3","gen.py",plate,f"p_{name}.txt",str(secs),f"out/{name}_v1.mp4",v],capture_output=True,text=True)
        print(name, attempt, (r.stdout+r.stderr).strip().splitlines()[-1:] , flush=True)
        if r.returncode==0: break
print("ALLDONE", flush=True)
