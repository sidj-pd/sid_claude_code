"""Small ComfyUI API client for the Runpod H3 pod."""
import json, sys, time, uuid, urllib.request, urllib.parse, urllib.error, os, mimetypes
BASE = "https://mwp12ngl9twbu1-8188.proxy.runpod.net"
CID = str(uuid.uuid4())
def _req(path, data=None, headers=None, timeout=120):
    h = {"User-Agent": "curl/8.5.0"}; h.update(headers or {})
    r = urllib.request.Request(BASE + path, data=data, headers=h)
    with urllib.request.urlopen(r, timeout=timeout) as resp:
        return resp.read()
def upload(path, name=None):
    name = name or os.path.basename(path)
    b = "----h3" + uuid.uuid4().hex; body = []
    for k, v in (("type", "input"), ("overwrite", "true")):
        body.append(f"--{b}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n".encode())
    ct = mimetypes.guess_type(name)[0] or "application/octet-stream"
    body.append(f"--{b}\r\nContent-Disposition: form-data; name=\"image\"; filename=\"{name}\"\r\nContent-Type: {ct}\r\n\r\n".encode())
    body.append(open(path, "rb").read()); body.append(f"\r\n--{b}--\r\n".encode())
    return json.loads(_req("/upload/image", b"".join(body), {"Content-Type": f"multipart/form-data; boundary={b}"}, timeout=300))
def queue(prompt):
    data = json.dumps({"prompt": prompt, "client_id": CID}).encode()
    try:
        out = _req("/prompt", data, {"Content-Type": "application/json"})
    except urllib.error.HTTPError as e:
        print("QUEUE ERROR", e.code, e.read().decode()[:3000]); sys.exit(1)
    return json.loads(out)["prompt_id"]
def wait(pid, max_s=3000, every=15):
    t0 = time.time()
    while time.time() - t0 < max_s:
        try:
            h = json.loads(_req(f"/history/{pid}"))
        except Exception as e:
            print("poll err", e, flush=True); time.sleep(every); continue
        if pid in h:
            st = h[pid].get("status", {})
            if st.get("completed") or st.get("status_str") in ("success", "error"):
                return h[pid], time.time() - t0
        time.sleep(every)
    return None, time.time() - t0
def download(item, dest):
    q = urllib.parse.urlencode({"filename": item["filename"], "subfolder": item.get("subfolder", ""), "type": item.get("type", "output")})
    open(dest, "wb").write(_req("/view?" + q, timeout=600)); return dest
