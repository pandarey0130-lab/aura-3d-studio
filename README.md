<div align="center">

<img src="./assets/logo.svg" width="76" height="76" alt="AURA Studio Logo" />

# AURA Studio

**6-Agent Autonomous 3D Clay & World-Model 4D Data Production Engine**  
*One-Sentence Natural Language → 3D Scene Coding → 6-Channel 0-Frame Synced Rendering → VLM Visual Self-Healing → Client-Ready Delivery*

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/pandarey0130-lab/aura-3d-studio/blob/main/colab/AURA_Studio_Colab_GPU.ipynb)
[![License: MIT](https://img.shields.io/badge/License-MIT-0071E3.svg)](./LICENSE)
[![MCP Compatible](https://img.shields.io/badge/MCP-STDIO%20JSON--RPC%202.0-248A3D.svg)](./.mcp.json)
[![Blender 5.2+](https://img.shields.io/badge/Blender-4.x%20%2F%205.2%2B-FF9F0A.svg)](https://www.blender.org/)
[![Release v1.0.0](https://img.shields.io/badge/Release-v1.0.0-1D1D1F.svg)](https://github.com/pandarey0130-lab/aura-3d-studio/releases)

[English Overview](#english-overview) · [中文简介](#中文简介) · [Quick Start](#quick-start) · [MCP Tools](#mcp-tools) · [Download Release v1.0.0](https://github.com/pandarey0130-lab/aura-3d-studio/releases)

</div>

---

<p align="center">
  <img src="./docs/showcase_hero_banner.jpg" width="100%" alt="AURA Studio 3D Clay to 4D Ground Truth and Cinema Control" />
</p>

## English Overview

**AURA Studio** is an open-source, **6-Agent autonomous 3D synthetic data factory** built for **World-Model training**, **Embodied AI / VLA robotics**, and **3D Previs-to-Cinema video control**.

Given a single natural-language brief, 6 specialized Gemini 3 + Blender 5.2 agents collaborate autonomously to output **zero-frame-error 6-channel datasets**:
- **6 Synced Video Channels**: Photoreal PBR `target.mp4`, Fine Matte `clay_lod2.mp4`, Coarse OBB Multi-LOD `clay_lod0_box.mp4`, Metric `aux_depth.mp4`, World-Space `aux_normal.mp4`, and a 9:16 Vertical 4-Stack QA HUD.
- **4D World-Model Ground Truth**: Per-frame `camera_trajectory.json` (both **OpenGL & OpenCV** extrinsics + intrinsics `K`), per-frame `object_trajectories.json`, zero-dependency `scene_clay.blend`, and bilingual `description.json`.
- **Autonomous Visual Self-Healing**: A Multimodal VLM Critic inspects rendered frames alongside 6 deterministic QA gates (`CFR`, `ΔFrames=0`, 2px boundary recall, anti-occlusion, visual dedup, cinema angular-velocity guard `≤ 95°/s`) and loops defects back to the 3D Scene-Coder Agent for automatic repair.
- **Apple-Pro Local Visual Console** (`http://127.0.0.1:8765`) + **Zero-Dependency STDIO MCP Server** (native plugin for **Yuanqi Agent / Antigravity / Codex / Claude Desktop**).

<p align="center">
  <img src="./docs/showcase_photoreal_cc0.jpg" width="92%" alt="Real CC0 Photogrammetry PBR Target vs Clay LOD2 (95.1% Boundary Recall, VLM 85/100)" />
  <br/>
  <sub><i>Real CC0 Photogrammetry PBR Models + 2K HDRI Render vs. Sculptural Clay LOD2 — 95.1% 2px Boundary Recall · ΔFrames = 0 · VLM Score 85/100</i></sub>
</p>

---

## 中文简介

**AURA Studio 是一套由多模态 AI Agent 驱动的 3D 白模与世界模型 4D 真值自动化生产系统，输入一句话即可自动完成合规 3D 造景编程、6 通道零误差渲染（白模/Target/Multi-LOD/深度/法线/4D 轨迹）、VLM 视觉审片自愈与客户交付打包。**

```mermaid
flowchart LR
    A["1. 总导演规划 Agent<br/>自然语言 → 3D 蓝图"] --> B["2. 版权合规 Agent<br/>CC0 / 商用授权门禁"]
    B --> C["3. Blender 代码 Agent<br/>动态编写 3D 脚本 + 调真实高模"]
    C --> D["4. 多通道 4D 渲染引擎<br/>Target + Clay LOD2/0 + Depth + Normal + 4D轨"]
    D --> E["5. VLM 视觉审片 Agent<br/>6关量化QA + 看图打分"]
    E -->|"检出穿模/遮挡/超速 → 自动自愈重写"| C
    E -->|"PASS"| F["6. 双语世界标注 Agent<br/>输出中英标注 & 一键交付 ZIP"]
```

---

## Quick Start

### Prerequisites
- **Python 3.9+** (`pip3 install numpy pillow`)
- **Blender 4.x / 5.2+ LTS** (auto-detected on macOS `/Applications/Blender.app`, or set `BLENDER_BIN`)
- **FFmpeg / FFprobe** (`brew install ffmpeg`)
- **Gemini API Key** (`export GEMINI_API_KEY="your-key"`)

### Option 1: Install as Agent Plugin (元启 Agent / Antigravity / Codex / MCP)
Download **`aura-3d-studio_元启Agent插件包_v1.0.0.zip`** from [Releases](https://github.com/pandarey0130-lab/aura-3d-studio/releases) or import this GitHub repository URL directly.

Or attach the zero-dependency STDIO MCP server in any MCP client:
```json
{
  "mcpServers": {
    "aura-3d-studio": {
      "type": "stdio",
      "command": "python3",
      "args": ["mcp_server.py"],
      "cwd": "/path/to/aura-3d-studio"
    }
  }
}
```

### Option 2: Run the Local Apple-Style Visual Console
```bash
git clone https://github.com/pandarey0130-lab/aura-3d-studio.git
cd aura-3d-studio
python3 runtime/factory_cli.py init
python3 runtime/factory_cli.py review --port 8765
# Open http://127.0.0.1:8765
```

---

## MCP Tools

| Tool Name | Capability |
| :--- | :--- |
| `aura_start_studio` | Launch/check local Visual Studio (`http://127.0.0.1:8765`) & live hardware telemetry |
| `aura_produce_3d_sample` | Launch full 6-Agent natural-language 3D & 4D data production |
| `aura_get_agent_status` | Stream live 6-Agent status, thought/self-healing logs, VLM score & outputs |
| `aura_revise_sample` | Human-in-the-loop AI revision — feed critique back to Agent 3 to rewrite & re-render |
| `aura_list_samples` | Query real rendered samples with 6-gate QA metrics & local channel paths |
| `aura_review_sample` | Approve (`APPROVED`) or reject (`REJECTED_HUMAN`) samples |
| `aura_scan_assets` | Scan local `.glb/.gltf/.fbx/.obj/.blend/.hdr/.exr` with copyright compliance gate |
| `aura_export_delivery_zip` | Export verified client delivery ZIP (`manifest.csv` + `QA_REPORT.json` + `LICENSE_MANIFEST.json`) |

---

## License

MIT License · See [LICENSE](./LICENSE).
