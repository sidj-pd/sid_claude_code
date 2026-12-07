#!/usr/bin/env bash
# Vast.ai onstart: ComfyUI + MiniMax H3 (video FL2VA) + H3-Image, reachable via a Cloudflare quick tunnel.
# Progress markers are written to /root/status.txt and served at <tunnel>/status once ComfyUI is up
# (also printed to stdout for the Vast instance log).
set -u
LOG=/root/setup.log
exec > >(tee -a "$LOG") 2>&1
# Vast per-instance key: from env, PID 1 env, or /etc/environment
if [ -z "${CONTAINER_API_KEY:-}" ]; then
  for src in /proc/1/environ /etc/environment; do
    v=$(tr '\0' '\n' < $src 2>/dev/null | grep -E '^(export )?CONTAINER_API_KEY=' | head -1 | sed -E 's/^(export )?CONTAINER_API_KEY=//; s/"//g')
    [ -n "$v" ] && export CONTAINER_API_KEY="$v" && break
  done
fi
if [ -z "${CONTAINER_ID:-}" ]; then
  for src in /proc/1/environ /etc/environment; do
    v=$(tr '\0' '\n' < $src 2>/dev/null | grep -E '^(export )?CONTAINER_ID=' | head -1 | sed -E 's/^(export )?CONTAINER_ID=//; s/"//g')
    [ -n "$v" ] && export CONTAINER_ID="$v" && break
  done
fi
setlabel(){ [ -n "${CONTAINER_API_KEY:-}" ] && [ -n "${CONTAINER_ID:-}" ] && curl -s -m 20 -X PUT "https://console.vast.ai/api/v0/instances/${CONTAINER_ID}/" -H "Authorization: Bearer ${CONTAINER_API_KEY}" -H "Content-Type: application/json" -d "{\"label\":\"$1\"}" >/dev/null; }
mark(){ echo "[$(date -u +%H:%M:%S)] $*" | tee -a /root/status.txt; setlabel "st: $*"; }
mark "SETUP START key=${CONTAINER_API_KEY:+yes} id=${CONTAINER_ID:-none}"

export DEBIAN_FRONTEND=noninteractive
(command -v ffmpeg >/dev/null && command -v gcc >/dev/null) || (apt-get update -qq && apt-get install -y -qq git wget curl ffmpeg build-essential >/dev/null 2>&1)
export CC=gcc CXX=g++
mark "apt done"

# Cloudflare quick tunnel binary
[ -x /usr/local/bin/cloudflared ] || wget -q https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64 -O /usr/local/bin/cloudflared && chmod +x /usr/local/bin/cloudflared
mark "cloudflared installed"

W=/workspace; mkdir -p $W; cd $W
[ -d ComfyUI ] || git clone -q --depth 1 https://github.com/comfyanonymous/ComfyUI.git
mark "comfyui cloned: $(cd ComfyUI && git log -1 --format=%cd)"

if ! [ -f /root/.pipdone ] && ! python3 -c "import torch,sys; sys.exit(0 if 'cu130' in torch.__version__ else 1)" 2>/dev/null; then
python3 -m pip install -q -U pip
python3 -m pip install -q -U torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu130
mark "torch: $(python3 -c 'import torch;print(torch.__version__, torch.cuda.is_available())')"
python3 -m pip install -q -r ComfyUI/requirements.txt
python3 -m pip install -q -U "huggingface_hub[cli]" hf_transfer && touch /root/.pipdone
fi
mark "pip done"

export HF_HUB_ENABLE_HF_TRANSFER=0
M=$W/ComfyUI/models
dl(){ # repo file subdir  (skip if already on disk)
  f="$W/hf/$1/$2"
  if [ -s "$f" ] && [ $(stat -c %s "$f") -gt 1000000 ]; then mark "have $(basename $2) $(du -h "$f"|cut -f1)";
  else timeout 1800 hf download "$1" "$2" --local-dir "$W/hf/$1" >>/root/dl.log 2>&1 && mark "got $(basename $2)" || mark "FAILED $(basename $2) rc=$?"; fi
  mkdir -p "$M/$3" && ln -sf "$f" "$M/$3/$(basename $2)"
}
# reporter: every 20 s publish the last log line + model sizes as the instance label (debug channel)
( while true; do L=$(tail -n1 /root/setup.log | tr -d '"\\' | cut -c1-120); S=$(du -sh $W/hf 2>/dev/null | cut -f1); P=$(pgrep -fa "hf download|main.py|cloudflared" | wc -l); setlabel "st: $L | hf=$S procs=$P"; [ -f /root/.tunnel ] && break; sleep 20; done ) &
for x in "Comfy-Org/MiniMax-H3 diffusion_models/minimax_h3_fl2va_pruned_int8_convrot.safetensors diffusion_models" \
         "Comfy-Org/MiniMax-H3 text_encoders/qwen3vl_32b_minimax_h3_int8_convrot.safetensors text_encoders" \
         "Comfy-Org/MiniMax-H3 vae/minimax_h3_video_vae_int8_convrot.safetensors vae" \
         "Comfy-Org/MiniMax-H3 vae/minimax_h3_audio_vae_fp32.safetensors vae" \
         "Comfy-Org/MiniMax-H3-Image diffusion_models/minimax_h3_image_pruned_int8_convrot.safetensors diffusion_models" \
         "Comfy-Org/MiniMax-H3-Image vae/minimax_h3_image_vae_fp16.safetensors vae" \
         "lightx2v/Minimax-h3-Turbo minimax_h3_fl2v_turbo_8step_v1.0_comfyui_bf16.safetensors loras"; do dl $x & PIDS="${PIDS:-} $!"; done
wait $PIDS
mark "downloads finished"

cd $W/ComfyUI
nohup python3 main.py --listen 127.0.0.1 --port 8188 > /root/comfy.log 2>&1 &
for i in $(seq 1 120); do mark "waiting comfyui $i $(tail -n1 /root/comfy.log | cut -c1-80)"; curl -s http://127.0.0.1:8188/system_stats >/dev/null && break; sleep 5; done
mark "comfyui up"
cp /root/status.txt $W/ComfyUI/output/status.txt 2>/dev/null
U=""
for try in 1 2 3 4 5 6; do
  pkill -f "cloudflared tunnel" 2>/dev/null; sleep 2
  nohup cloudflared tunnel --no-autoupdate --protocol http2 --url http://127.0.0.1:8188 > /root/cf.log 2>&1 &
  for i in $(seq 1 45); do U=$(grep -o 'https://[a-z0-9-]*\.trycloudflare\.com' /root/cf.log | head -1); [ -n "$U" ] && break; sleep 2; done
  [ -n "$U" ] && break
  mark "tunnel try $try failed: $(grep -iE 'err|fail|429' /root/cf.log | tail -1 | cut -c1-90)"; sleep $((try*10))
done
mark "TUNNEL $U"
echo "[$(date -u +%H:%M:%S)] SETUP DONE" >> /root/status.txt
touch /root/.tunnel; sleep 1; setlabel "$U"
