---
name: aura-3d-world-model
description: >-
  使用 AURA Studio 6-Agent 引擎自动生产 3D 白模视频与 <白模, Target> 世界模型 4D 训练数据
  （含 Multi-LOD 粗细白模、Depth 深度图、Normal 法线图、OpenGL/OpenCV 相机与物体 3D 轨迹、
  6 关量化质检、Gemini 3 多模态 VLM 视觉审片自愈与一键客户交付打包）。
  当用户要求制作白模视频、世界模型配对数据、3D 预演运镜、定向修改 3D 镜头或导出交付包时使用。
---

# AURA Studio · 3D 世界模型多 Agent 生产工作流

## 1. 核心能力与可用 MCP 工具
本插件已内置 `aura-3d-studio` 本地 MCP 服务，提供以下 8 个工具：
- `aura_start_studio`：启动/检查本地 Apple 风格可视化控制台（`http://127.0.0.1:8765`）与硬件状态；
- `aura_scan_assets`：扫描并合规入库本地 `.glb / .gltf / .fbx / .obj / .blend` 3D 模型与 `.hdr / .exr` 天空球；
- `aura_produce_3d_sample`：下达自然语言导演指令，自动驱动 **6 大 AI Agent**（总导演规划 → 版权合规 → Blender 5.2 代码编写 → 6 通道 4D 渲染 → Gemini 3 Vision 视觉审片自愈 → 双语标注）；
- `aura_get_agent_status`：查看 6-Agent 实时进度、自愈日志与最新产出；
- `aura_revise_sample`：将人工修改意见定向反馈给 Agent 3 修改 3D 源码并重渲复审；
- `aura_list_samples` / `aura_review_sample`：查询样本量化质检结果并执行 `APPROVED` / `REJECTED_HUMAN` 终审；
- `aura_export_delivery_zip`：一键导出仅含 `APPROVED` 样本的客户交付 ZIP（带 `manifest.csv`、`QA_REPORT.json`、`LICENSE_MANIFEST.json`）。

## 2. 标准执行 SOP
1. **先查环境与资产**：首次执行时调用 `aura_start_studio` 确认本地控制台、Blender 5.2 与 Gemini 模型连通，并提示用户可在 `http://127.0.0.1:8765` 实时查看。
2. **自然语言下达生产任务**：调用 `aura_produce_3d_sample` 时：
   - 正式交付建议设为 `resolution="1280x720"`、`duration_sec=4.0`（保证电影级平滑运镜角速度 `≤ 30°/秒`，杜绝 2 秒甩 360° 陀螺镜头）；
   - 明确要求优先调用本地已入库的 CC0 高精 PBR 模型与真实 HDRI 天空球。
3. **跟踪状态与自愈**：调用 `aura_get_agent_status` 检查 6-Agent 最终状态、边缘覆盖率（Recall）与 VLM 视觉评分。
4. **人机协同精修**：若用户提出局部修改（如调整主体尺寸、运镜弧度、光照亮度），直接调用 `aura_revise_sample(job_id, feedback)` 触发 AI 定向修改源码与重渲。
5. **终审与交付打包**：用户确认满意后，先调用 `aura_review_sample(job_id, "APPROVED")`，再调用 `aura_export_delivery_zip` 输出校验通过的交付压缩包。

## 3. 严格合规红线
- **严禁**使用外部 AI 视频生成模型产物冒充世界模型训练真值 Target；
- **严禁**入库无授权或爬虫来源的 3D 模型，仅允许 `CC0` / `CUSTOM_OWNED` / `COMMERCIAL_TRAIN_LICENSED`；
- **强制**通过 6 关自动化质检（CFR、ΔFrames=0、边缘对齐、非遮挡、去重、相机角速度 ≤ 95°/秒）后方可进入人工终审与导出。
