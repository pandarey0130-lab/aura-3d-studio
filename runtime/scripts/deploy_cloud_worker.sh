#!/usr/bin/env bash
# Cloud Linux RTX 4090 / 5090 Worker Node Bootstrap Script
# Deploys headless Blender + ffmpeg + Python deps and joins the shared task queue.
set -euo pipefail

BATCH_NAME="${1:-WM_BATCH_10K}"
WORKERS="${2:-2}"

echo "[1/3] Installing system dependencies (ffmpeg + headless GL libs)..."
if command -v apt-get >/dev/null 2>&1; then
  sudo apt-get update -y
  sudo apt-get install -y ffmpeg libxi6 libxxf86vm1 libxfixes3 libxrender1 libgl1 libxkbcommon0 python3-pip
fi

echo "[2/3] Installing Python QA dependencies..."
pip3 install --quiet numpy pillow

echo "[3/3] Starting Clay Factory GPU Worker Pool (batch=${BATCH_NAME}, workers=${WORKERS})..."
# Ensure shared NFS / OSS mount points workspace_data/ to the central storage
python3 factory_cli.py run --batch "${BATCH_NAME}" --workers "${WORKERS}"
