# AURA Studio · 元启 Agent 插件安装与使用指南（v1.0.0）

本插件包严格同时兼容 **元启 Agent（`tv.yingma.yuanqi` / Codex-Plugin + MCP + DSH Bundle）** 与 **标准 Agent Plugins 1.0 / Antigravity 插件规范**，开箱自带完整 6-Agent 生产引擎、Apple 风格可视化控制台、零外部依赖 STDIO MCP 服务与标准 `SKILL.md`。

---

## 一、插件包结构一览

```text
aura-3d-studio/
├── plugin.json                     # 标准 Agent Plugins 1.0 / Antigravity 清单
├── .codex-plugin/plugin.json       # 元启 Agent (tv.yingma.yuanqi) 原生插件清单
├── .mcp.json & mcp_config.json     # STDIO MCP 服务声明（零额外依赖）
├── mcp_server.py                   # 8 个生产级 MCP 工具入口（JSON-RPC 2.0）
├── skills/aura-3d-world-model/     # Agent 技能说明书（SKILL.md）
├── rules/AGENTS.md                 # 版权合规、角速度与质检硬约束
├── assets/logo.svg & logo-dark.svg # Apple 极简单线棱镜图标（浅色/深色双版）
├── dsh-bundle/                     # 元启原生 DSH 本地插件桥接配置
├── runtime/                        # 完整自包含 AURA Studio 6-Agent 引擎与前端
└── install_local.sh                # macOS / Linux 一键安装脚本
```

---

## 二、3 种导入安装方式（任选其一）

### 方式 1：在「元启 Agent」插件中心直接导入 ZIP（最简单）
1. 打开 **元启.app** → 进入 **插件 / 技能管理（或扩展市场 → 本地导入）**；
2. 直接选择打包好的 **`aura-3d-studio_元启Agent插件包_v1.0.0.zip`** 导入；
3. 在插件环境变量中确认已填入 `GEMINI_API_KEY`（如希望复用本机已下载的 20 个 CC0 高精资产与样本库，可追加设置 `AURA_DATA_DIR` 与 `AURA_ASSETS_DIR`）。

### 方式 2：在「元启 Agent」MCP 设置里直接挂载
如果你在元启里使用自定义 MCP 接入，直接添加 STDIO Server：
- **名称**：`aura-3d-studio`
- **命令**：`python3`
- **参数**：`<解压路径>/mcp_server.py`
- **环境变量**（可选，推荐本机复用现有资产）：
  - `AURA_DATA_DIR=/path/to/your/aura_workspace_data`
  - `AURA_ASSETS_DIR=/path/to/your/aura_assets`

### 方式 3：运行一键本地安装脚本
```bash
bash install_local.sh
```

---

## 三、安装后在元启里直接这样对话即可驱动

- **“启动 AURA Studio 并检查当前资产库和最新样本”** → 自动调用 `aura_start_studio` 拉起 `http://127.0.0.1:8765`
- **“用 AURA Studio 生产 1 条 1280×720 4秒的世界模型样本，使用本地 CC0 高精资产和实景 HDRI，缓慢环绕 65 度”** → 自动触发 6-Agent 协同生产
- **“把最新一条样本的相机往后拉 2 米、把主光调亮，让 AI 重改”** → 自动调用 `aura_revise_sample` 改代码并重渲复审
- **“把所有人工通过的样本一键打成客户交付 ZIP”** → 自动调用 `aura_export_delivery_zip`

---

## 四、本机运行依赖要求
- **Python 3.9+**（需安装 `numpy` 与 `pillow`：`pip3 install numpy pillow`）
- **Blender 4.x / 5.2+ LTS**（macOS 默认自动探测 `/Applications/Blender.app/Contents/MacOS/Blender`，或设置 `BLENDER_BIN`）
- **FFmpeg / FFprobe**（`brew install ffmpeg`）
- **Gemini API Key**（环境变量 `GEMINI_API_KEY`）
