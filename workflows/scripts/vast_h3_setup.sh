#!/usr/bin/env bash
# Vast.ai onstart: ComfyUI + MiniMax H3 (video FL2VA) + H3-Image, reachable via a Cloudflare quick tunnel.
# Progress markers are written to /root/status.txt and served at <tunnel>/status once ComfyUI is up
# (also printed to stdout for the Vast instance log).
set -u
LOG=/root/setup.log
exec > >(tee -a "$LOG") 2>&1
mark(){ echo "[$(date -u +%H:%M:%S)] $*" | tee -a /root/status.txt; }
mark "SETUP START"

export DEBIAN_FRONTEND=noninteractive
apt-get update -qq && apt-get install -y -qq git wget curl ffmpeg >/dev/null 2>&1
mark "apt done"

# Cloudflare quick tunnel binary
wget -q https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64 -O /usr/local/bin/cloudflared && chmod +x /usr/local/bin/cloudflared
mark "cloudflared installed"

W=/workspace; mkdir -p $W; cd $W
[ -d ComfyUI ] || git clone -q --depth 1 https://github.com/comfyanonymous/ComfyUI.git
mark "comfyui cloned: $(cd ComfyUI && git log -1 --format=%cd)"

python3 -m pip install -q -U pip
python3 -m pip install -q -U torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu130
mark "torch: $(python3 -c 'import torch;print(torch.__version__, torch.cuda.is_available())')"
python3 -m pip install -q -r ComfyUI/requirements.txt
python3 -m pip install -q -U "huggingface_hub[cli]" hf_transfer
mark "pip done"

export HF_HUB_ENABLE_HF_TRANSFER=1
M=$W/ComfyUI/models
dl(){ # repo file subdir
  hf download "$1" "$2" --local-dir "$W/hf/$1" >/dev/null 2>&1 && mkdir -p "$M/$3" && ln -sf "$W/hf/$1/$2" "$M/$3/$(basename $2)" && mark "got $(basename $2)" || mark "FAILED $2"
}
dl Comfy-Org/MiniMax-H3 diffusion_models/minimax_h3_fl2va_pruned_int8_convrot.safetensors diffusion_models &
dl Comfy-Org/MiniMax-H3 text_encoders/qwen3vl_32b_minimax_h3_int8_convrot.safetensors text_encoders &
dl Comfy-Org/MiniMax-H3 vae/minimax_h3_video_vae_int8_convrot.safetensors vae &
dl Comfy-Org/MiniMax-H3 vae/minimax_h3_audio_vae_fp32.safetensors vae &
dl Comfy-Org/MiniMax-H3-Image diffusion_models/minimax_h3_image_pruned_int8_convrot.safetensors diffusion_models &
dl Comfy-Org/MiniMax-H3-Image vae/minimax_h3_image_vae_fp16.safetensors vae &
dl lightx2v/Minimax-h3-Turbo minimax_h3_fl2v_turbo_8step_v1.0_comfyui_bf16.safetensors loras &
wait
mark "downloads finished"

cd $W/ComfyUI
nohup python3 main.py --listen 127.0.0.1 --port 8188 > /root/comfy.log 2>&1 &
for i in $(seq 1 120); do curl -s http://127.0.0.1:8188/system_stats >/dev/null && break; sleep 5; done
mark "comfyui up"
cp /root/status.txt $W/ComfyUI/output/status.txt 2>/dev/null
nohup cloudflared tunnel --no-autoupdate --url http://127.0.0.1:8188 > /root/cf.log 2>&1 &
for i in $(seq 1 60); do U=$(grep -o 'https://[a-z0-9-]*\.trycloudflare\.com' /root/cf.log | head -1); [ -n "$U" ] && break; sleep 2; done
mark "TUNNEL $U"
# publish the tunnel URL as the instance label so it can be read through the Vast API
if [ -n "${CONTAINER_API_KEY:-}" ] && [ -n "${CONTAINER_ID:-}" ]; then
  curl -s -X PUT "https://console.vast.ai/api/v0/instances/${CONTAINER_ID}/" -H "Authorization: Bearer ${CONTAINER_API_KEY}" -H "Content-Type: application/json" -d "{\"label\":\"$U\"}" >/dev/null && mark "label set"
fi
mark "SETUP DONE"
