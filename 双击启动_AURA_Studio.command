#!/usr/bin/env bash
# 双击即可离线启动 AURA Studio 可视化控制台（自动注册内置 CC0 3D 模型与 2K HDRI）
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR/runtime"
(sleep 1.4 && open "http://127.0.0.1:8765") &
python3 factory_cli.py review --host 127.0.0.1 --port 8765
