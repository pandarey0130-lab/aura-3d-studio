#!/usr/bin/env python3
"""Zero-Dependency Standard MCP (JSON-RPC 2.0 over stdio) Server for AURA Studio.

Compatible with:
  - 元启 Agent (tv.yingma.yuanqi / DSH MCP client)
  - Codex / Claude Desktop / Cursor / Antigravity MCP hosts
Exposes 8 production tools for 6-Agent 3D Clay & World-Model 4D Data Production.
"""
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

PLUGIN_ROOT = os.path.dirname(os.path.abspath(__file__))
RUNTIME_DIR = os.path.join(PLUGIN_ROOT, "runtime")
if RUNTIME_DIR not in sys.path:
    sys.path.insert(0, RUNTIME_DIR)

STUDIO_HOST = os.environ.get("AURA_STUDIO_HOST", "127.0.0.1")
STUDIO_PORT = int(os.environ.get("AURA_STUDIO_PORT", "8765"))
STUDIO_URL = f"http://{STUDIO_HOST}:{STUDIO_PORT}"

TOOLS = [
    {
        "name": "aura_start_studio",
        "description": "启动或检查本地 AURA Studio Apple 风格可视化生产控制台（默认 http://127.0.0.1:8765），返回访问地址、Gemini 模型连通状态与真实硬件遥测。",
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
    },
    {
        "name": "aura_produce_3d_sample",
        "description": "通过自然语言指令启动 6-Agent 全自动 3D 白模与世界模型 4D 真值生产（总导演规划→版权合规→Blender 5.2 代码编写→6 通道渲染→Gemini 3 VLM 视觉审片自愈→双语标注）。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "brief": {"type": "string", "description": "自然语言导演指令（描述场景、主体物理动作、真实 CC0 资产与运镜要求）"},
                "batch_name": {"type": "string", "default": "WM_AI_STUDIO", "description": "批次名称"},
                "count": {"type": "integer", "default": 1, "minimum": 1, "maximum": 20, "description": "本次生产条数"},
                "resolution": {"type": "string", "default": "1280x720", "enum": ["640x360", "1280x720", "1920x1080"]},
                "duration_sec": {"type": "number", "default": 4.0, "description": "单条时长（秒，建议 4.0-5.0s 保持舒适电影运镜速度）"},
            },
            "required": ["brief"],
        },
    },
    {
        "name": "aura_get_agent_status",
        "description": "查询 6 大 AI Agent 实时协同状态、最近思考/代码/视觉审片日志、最新产出样本的 6 通道路径与 VLM 评分。",
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
    },
    {
        "name": "aura_revise_sample",
        "description": "人机协同 AI 定向修订：将具体修改意见发回 Agent 3（3D 代码 Agent），基于原 Blender 源码定向改写、重渲 6 通道并由 VLM 复审。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "job_id": {"type": "string", "description": "要修订的样本编号（如 WM_PHOTOREAL_CC0_AI12120_01）"},
                "feedback": {"type": "string", "description": "具体导演修订意见（如：把运镜改为65度缓推、缩小相机高度到0.28m）"},
            },
            "required": ["job_id", "feedback"],
        },
    },
    {
        "name": "aura_list_samples",
        "description": "列出本地真实已产出的 3D 白模与世界模型样本列表（含 6 关量化 QA 结果、VLM 分数与本地文件路径）。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "status": {"type": "string", "default": "ALL", "enum": ["ALL", "AUTO_QA_PASS", "APPROVED", "AUTO_QA_FAIL", "REJECTED_HUMAN"]},
                "batch_name": {"type": "string", "default": ""},
            },
        },
    },
    {
        "name": "aura_review_sample",
        "description": "对指定样本执行人工终审操作：通过（APPROVED）、驳回（REJECTED_HUMAN）或重新入队（PENDING）。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "job_id": {"type": "string"},
                "decision": {"type": "string", "enum": ["APPROVED", "REJECTED_HUMAN", "PENDING"]},
                "reject_reason": {"type": "string", "default": ""},
            },
            "required": ["job_id", "decision"],
        },
    },
    {
        "name": "aura_scan_assets",
        "description": "扫描本地磁盘目录中的真实 .glb/.gltf/.fbx/.obj/.blend 模型与 .hdr/.exr HDRI 天空球，通过版权门禁校验并注册入库。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "directory": {"type": "string", "description": "本地资产目录绝对路径"},
                "license_tag": {"type": "string", "default": "CC0", "enum": ["CC0", "CUSTOM_OWNED", "COMMERCIAL_TRAIN_LICENSED"]},
            },
            "required": ["directory"],
        },
    },
    {
        "name": "aura_export_delivery_zip",
        "description": "一键打包所有人工终审通过（APPROVED）的样本为客户交付 ZIP（自动附带 manifest.csv、QA_REPORT.json、LICENSE_MANIFEST.json 并做完整性校验）。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "batch_name": {"type": "string", "default": "", "description": "指定批次名；留空则导出全部 APPROVED 样本"},
            },
        },
    },
]


def _http_json(method: str, path: str, body: dict = None, timeout: int = 30) -> dict:
    url = STUDIO_URL + path
    data = json.dumps(body, ensure_ascii=False).encode("utf-8") if body is not None else None
    headers = {"Content-Type": "application/json"} if data is not None else {}
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def _ensure_studio_running() -> dict:
    try:
        hw = _http_json("GET", "/api/telemetry", timeout=2)
        return {"started_now": False, "url": STUDIO_URL, "telemetry": hw}
    except Exception:
        pass

    cli = os.path.join(RUNTIME_DIR, "factory_cli.py")
    env = os.environ.copy()
    env.setdefault("AURA_DATA_DIR", os.path.join(RUNTIME_DIR, "workspace_data"))
    env.setdefault("AURA_ASSETS_DIR", os.path.join(RUNTIME_DIR, "assets"))
    subprocess.Popen(
        [sys.executable, cli, "review", "--host", STUDIO_HOST, "--port", str(STUDIO_PORT)],
        cwd=RUNTIME_DIR,
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        start_new_session=True,
    )
    for _ in range(25):
        time.sleep(0.25)
        try:
            hw = _http_json("GET", "/api/telemetry", timeout=2)
            return {"started_now": True, "url": STUDIO_URL, "telemetry": hw}
        except Exception:
            continue
    raise RuntimeError(f"Failed to start AURA Studio on {STUDIO_URL}")


def handle_tool_call(name: str, args: dict) -> dict:
    info = _ensure_studio_running()

    if name == "aura_start_studio":
        st = _http_json("GET", "/api/agents/state")
        ov = _http_json("GET", "/api/overview")
        return {
            "studio_url": STUDIO_URL,
            "started_now": info["started_now"],
            "telemetry": info["telemetry"],
            "ai_status": st.get("ai_status"),
            "stats": ov.get("stats"),
            "registered_assets": ov.get("asset_count"),
        }

    if name == "aura_produce_3d_sample":
        res = _http_json("POST", "/api/agents/launch", {
            "brief": args["brief"],
            "batch_name": args.get("batch_name", "WM_AI_STUDIO"),
            "count": int(args.get("count", 1)),
            "resolution": args.get("resolution", "1280x720"),
            "duration_sec": float(args.get("duration_sec", 4.0)),
        })
        return {"launch_result": res, "studio_url": STUDIO_URL, "tip": "可调用 aura_get_agent_status 轮询 6-Agent 实时进度或在浏览器打开 studio_url 实时查看。"}

    if name == "aura_get_agent_status":
        st = _http_json("GET", "/api/agents/state")
        return {
            "running": st.get("running"),
            "current_job_id": st.get("current_job_id"),
            "ai_status": st.get("ai_status"),
            "agent_states": st.get("agent_states"),
            "recent_events": st.get("events", [])[-10:],
            "latest_job": st.get("latest_job"),
            "studio_url": STUDIO_URL,
        }

    if name == "aura_revise_sample":
        return _http_json("POST", "/api/jobs/revise", {"job_id": args["job_id"], "feedback": args["feedback"]})

    if name == "aura_list_samples":
        st = urllib.parse.quote(args.get("status", "ALL"))
        b = urllib.parse.quote(args.get("batch_name", ""))
        rows = _http_json("GET", f"/api/jobs?status={st}&batch={b}")
        summary = []
        for j in rows[:50]:
            qa = j.get("qa_report") or {}
            summary.append({
                "job_id": j["job_id"],
                "batch_name": j["batch_name"],
                "status": j["status"],
                "title": j["recipe"].get("title_cn") or j["archetype"],
                "render_sec": j.get("render_sec"),
                "boundary_recall_2px": qa.get("gates", {}).get("G3_boundary_alignment", {}).get("recall_2px"),
                "vlm_score": (qa.get("vlm_critic") or {}).get("visual_score"),
                "output_dir": j.get("output_dir"),
                "available_videos": j.get("available_videos", []),
            })
        return {"count": len(summary), "samples": summary}

    if name == "aura_review_sample":
        return _http_json("POST", "/api/review", {
            "job_id": args["job_id"],
            "decision": args["decision"],
            "reject_reason": args.get("reject_reason", ""),
        })

    if name == "aura_scan_assets":
        return _http_json("POST", "/api/assets/scan", {
            "directory": args["directory"],
            "license_tag": args.get("license_tag", "CC0"),
        })

    if name == "aura_export_delivery_zip":
        return _http_json("POST", "/api/export", {"batch_name": args.get("batch_name") or None})

    raise ValueError(f"Unknown tool: {name}")


def send_msg(obj: dict):
    sys.stdout.write(json.dumps(obj, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def main():
    for raw_line in sys.stdin:
        line = raw_line.strip()
        if not line:
            continue
        req_id = None
        try:
            msg = json.loads(line)
            req_id = msg.get("id")
            method = msg.get("method", "")
            params = msg.get("params") or {}

            if method == "initialize":
                send_msg({
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "protocolVersion": params.get("protocolVersion", "2024-11-05"),
                        "capabilities": {"tools": {}},
                        "serverInfo": {"name": "aura-3d-studio", "version": "1.0.0"},
                    },
                })
            elif method in ("notifications/initialized", "notifications/cancelled"):
                continue
            elif method == "ping":
                send_msg({"jsonrpc": "2.0", "id": req_id, "result": {}})
            elif method == "tools/list":
                send_msg({"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}})
            elif method == "tools/call":
                tname = params.get("name", "")
                targs = params.get("arguments") or {}
                try:
                    res = handle_tool_call(tname, targs)
                    send_msg({
                        "jsonrpc": "2.0",
                        "id": req_id,
                        "result": {
                            "content": [{"type": "text", "text": json.dumps(res, ensure_ascii=False, indent=2)}],
                            "isError": False,
                        },
                    })
                except Exception as exc:
                    send_msg({
                        "jsonrpc": "2.0",
                        "id": req_id,
                        "result": {
                            "content": [{"type": "text", "text": f"Error executing {tname}: {exc}"}],
                            "isError": True,
                        },
                    })
            elif req_id is not None:
                send_msg({"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Method not found: {method}"}})
        except Exception as exc:
            if req_id is not None:
                send_msg({"jsonrpc": "2.0", "id": req_id, "error": {"code": -32603, "message": str(exc)}})


if __name__ == "__main__":
    main()
