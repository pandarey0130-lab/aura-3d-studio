# AURA Studio · 3D 世界模型多 Agent 白模生产插件

> **AURA Studio 是一套由多模态 AI Agent 驱动的 3D 白模与世界模型 4D 真值自动化生产系统，输入一句话即可自动完成合规 3D 造景编程、6 通道零误差渲染（白模/Target/Multi-LOD/深度/法线/4D 轨迹）、VLM 视觉审片自愈与客户交付打包。**

---

## 核心特性

- **6 大 AI Agent 全自动协同**：
  1. **总导演与世界规划 Agent**：自然语言拆解为结构化 3D 场景、物理动力学与 6-DoF 运镜蓝图；
  2. **资产与版权合规 Agent**：强制拦截未授权资产，仅允许 `CC0` / `CUSTOM_OWNED` / `COMMERCIAL_TRAIN_LICENSED`；
  3. **Blender 3D 造景代码 Agent**：实时编写可执行的 Blender 4.x / 5.2+ Python 场景脚本，支持调用真实 `.glb/.gltf/.fbx/.blend` 模型与 `.hdr/.exr` 天空球，报错自动捕获堆栈自愈重写；
  4. **多通道 4D 渲染执行 Agent**：单次无头渲染出齐 `target.mp4`、`clay_lod2.mp4`、`clay_lod0_box.mp4`（Multi-LOD）、`aux_depth.mp4`、`aux_normal.mp4`、`compare_hud_vertical.mp4`（竖屏 4 联审片 HUD）、`camera_trajectory.json`（OpenGL + OpenCV）、`object_trajectories.json` 与零依赖 `scene_clay.blend`；
  5. **多模态 VLM 视觉审片与自愈 Agent**：6 关量化门禁（CFR、`ΔFrames=0`、2px 边缘覆盖率、防遮挡、视觉去重、电影级相机角速度 `≤ 95°/s`）+ Gemini 3 Vision 看图打分，检出缺陷自动打回代码 Agent 闭环修复；
  6. **世界模型双语标注 Agent**：看图输出中英双语训练描述、`白模→Target` 差异说明与物理因果标签。
- **Apple Pro 风格本地可视化中控台**（`http://127.0.0.1:8765`）：支持浅色/深色一键切换、真实硬件遥测、6 通道视频检视、快捷键 `A`/`R` 极速审片、**人机协同 AI 定向修订**与一键交付 ZIP 导出。
- **原生多平台 Agent 插件兼容**：内置零外部依赖 STDIO MCP Server（8 个标准工具）与 `SKILL.md`，支持 **元启 Agent（`tv.yingma.yuanqi`）**、**Antigravity**、**Codex / Claude MCP** 直接导入使用。

---

## 快速安装（元启 Agent / Antigravity / 本地运行）

### 1. 环境准备
- **Python 3.9+**（`pip3 install numpy pillow`）
- **Blender 4.x / 5.2+ LTS**（macOS 自动识别 `/Applications/Blender.app`，Linux 可设 `BLENDER_BIN`）
- **FFmpeg / FFprobe**（`brew install ffmpeg`）
- **Gemini API Key**（配置环境变量 `GEMINI_API_KEY`）

### 2. 在元启 Agent / MCP 客户端接入
直接将本仓库地址导入元启插件市场，或在 MCP 配置中挂载 STDIO Server：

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

### 3. 本地一键启动可视化控制台
```bash
python3 runtime/factory_cli.py init
python3 runtime/factory_cli.py review --port 8765
# 打开浏览器访问 http://127.0.0.1:8765
```

详细接入指南见 [`README_元启Agent插件安装与使用指南.md`](./README_元启Agent插件安装与使用指南.md)。

---

## 内置 MCP 工具一览

| 工具名 | 功能说明 |
| :--- | :--- |
| `aura_start_studio` | 启动/检查本地可视化控制台与硬件遥测状态 |
| `aura_produce_3d_sample` | 自然语言启动 6-Agent 全自动 3D 白模与 4D 真值生产 |
| `aura_get_agent_status` | 查询 6-Agent 实时状态、思考与自愈日志、最新产出与 VLM 评分 |
| `aura_revise_sample` | 人机协同 AI 定向修订：按人工意见改写 3D 源码并重渲复审 |
| `aura_list_samples` | 查询已产出样本的量化 QA 与本地 6 通道路径 |
| `aura_review_sample` | 人工终审过审（`APPROVED`）或驳回（`REJECTED_HUMAN`） |
| `aura_scan_assets` | 扫描本地 `.glb/.gltf/.fbx/.obj/.blend/.hdr/.exr` 合规入库 |
| `aura_export_delivery_zip` | 一键导出仅含 `APPROVED` 样本的客户交付 ZIP + 完整台账 |

## License

MIT License
