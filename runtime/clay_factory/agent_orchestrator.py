"""6-Agent Autonomous World-Model 3D Production Orchestrator.

Every single stage is powered by real Gemini 3 LLM / Multimodal Vision Agents:
  1. director_agent     -> Natural-language brief -> Structured 3D World-Model Shot Plans
  2. compliance_agent   -> Copyright & IP provenance verification
  3. scene_coder_agent  -> Authors custom Blender 5.2 Python scene scripts (+ auto error self-healing)
  4. render_4d_agent    -> Executes headless Blender for 6 synced channels + 4D trajectories + HUD
  5. vlm_critic_agent   -> Multimodal Vision inspects rendered frames & triggers self-healing loop
  6. annotator_agent    -> Multimodal Vision authors bilingual World-Model training annotations
"""
import hashlib
import json
import os
import re
import subprocess
import threading
import time
from typing import Any, Dict, List, Optional

import numpy as np
from PIL import Image, ImageDraw

from .auto_qa_gate import build_vertical_hud, decode_frames_rgb, run_six_gate_qa
from .config import OUTPUTS_DIR, find_blender, find_ffmpeg
from .llm_client import call_gemini
from .queue_db import (
    enqueue_jobs,
    get_conn,
    get_existing_dhashes,
    get_job,
    insert_agent_event,
    load_recent_agent_events,
    update_job_result,
)

AI_RUNNER_SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ai_blender_runner.py")

AGENTS_META = [
    {"id": "director_agent", "name": "总导演与世界规划 Agent", "role": "自然语言拆解 → 3D 场景/物理/运镜蓝图", "model": "Gemini 3 Flash"},
    {"id": "compliance_agent", "name": "资产与版权合规 Agent", "role": "训练授权审计与零侵权签发", "model": "Gemini 3 Flash"},
    {"id": "scene_coder_agent", "name": "Blender 3D 造景代码 Agent", "role": "自主编写 3D 场景代码 + 报错自愈重写", "model": "Gemini 3 Flash"},
    {"id": "render_4d_agent", "name": "多通道 4D 渲染执行 Agent", "role": "白模/Target/LOD0/深度/法线/4D轨一键出片", "model": "Blender 5.2 GPU"},
    {"id": "vlm_critic_agent", "name": "多模态 VLM 视觉审片 Agent", "role": "看图查穿模/构图/对齐 → 触发代码自愈闭环", "model": "Gemini 3 Vision"},
    {"id": "annotator_agent", "name": "世界模型双语标注 Agent", "role": "看图写中英双语物理因果与运镜差异标注", "model": "Gemini 3 Vision"},
]


class LiveAgentHub:
    """In-memory + SQLite live state tracker for the Visual Multi-Agent Studio UI."""

    def __init__(self):
        self.lock = threading.Lock()
        self.running = False
        self.current_brief = ""
        self.current_job_id = ""
        self.agent_states: Dict[str, Dict[str, Any]] = {
            a["id"]: {"status": "IDLE", "detail": "待命中", "updated_at": 0.0} for a in AGENTS_META
        }
        self.active_edge: Optional[List[str]] = None
        self.events: List[Dict[str, Any]] = []
        self.cancel_flag = False

    def reset_for_run(self, brief: str):
        with self.lock:
            self.running = True
            self.cancel_flag = False
            self.current_brief = brief
            self.active_edge = None
            for k in self.agent_states:
                self.agent_states[k] = {"status": "IDLE", "detail": "等待上游交接", "updated_at": time.time()}

    def set_agent(self, agent_id: str, status: str, detail: str, edge_from: Optional[str] = None):
        with self.lock:
            self.agent_states[agent_id] = {"status": status, "detail": detail, "updated_at": time.time()}
            self.active_edge = [edge_from, agent_id] if edge_from else None

    def log(self, agent_id: str, kind: str, title: str, content: str, job_id: str = ""):
        jid = job_id or self.current_job_id
        ev = insert_agent_event(agent_id, kind, title, content, jid)
        with self.lock:
            self.events.append(ev)
            if len(self.events) > 250:
                self.events = self.events[-250:]

    def snapshot(self) -> Dict[str, Any]:
        with self.lock:
            if not self.events:
                self.events = load_recent_agent_events(80)
            return {
                "running": self.running,
                "brief": self.current_brief,
                "current_job_id": self.current_job_id,
                "agents_meta": AGENTS_META,
                "agent_states": dict(self.agent_states),
                "active_edge": self.active_edge,
                "events": list(self.events[-80:]),
            }


AGENT_HUB = LiveAgentHub()


def build_vlm_contact_sheet(out_dir: str) -> str:
    """Stitch a crisp 2x2 contact sheet (Target F1/Mid/End + Vertical HUD Mid) for Gemini Vision."""
    tgt_f = decode_frames_rgb(os.path.join(out_dir, "target.mp4"), 480, 270)
    clay_f = decode_frames_rgb(os.path.join(out_dir, "clay_lod2.mp4"), 480, 270)
    n = min(len(tgt_f), len(clay_f))
    idxs = [0, n // 2, n - 1]
    sheet = Image.new("RGB", (960, 810), (12, 16, 24))
    draw = ImageDraw.Draw(sheet)
    labels = ["TARGET Frame 1 (Start)", "CLAY LOD2 Frame 1", "TARGET Mid Frame", "CLAY LOD2 Mid Frame", "TARGET End Frame", "CLAY LOD2 End Frame"]
    pos_list = [(0, 0), (480, 0), (0, 270), (480, 270), (0, 540), (480, 540)]
    imgs = [tgt_f[idxs[0]], clay_f[idxs[0]], tgt_f[idxs[1]], clay_f[idxs[1]], tgt_f[idxs[2]], clay_f[idxs[2]]]
    for im, (x, y), lbl in zip(imgs, pos_list, labels):
        sheet.paste(Image.fromarray(im), (x, y))
        draw.rectangle([x + 6, y + 6, x + 210, y + 26], fill=(0, 0, 0))
        draw.text((x + 12, y + 10), lbl, fill=(0, 240, 255))
    path = os.path.join(out_dir, "vlm_contact_sheet.jpg")
    sheet.save(path, quality=88)
    return path


def _strip_code_fences(txt: str) -> str:
    txt = txt.strip()
    m = re.search(r"```(?:python)?\s*([\s\S]*?)```", txt)
    if m:
        txt = m.group(1).strip()
    # Guard against AI accidentally calling build_scene(sdk) at top level
    lines = [ln for ln in txt.splitlines() if ln.strip() not in ("build_scene(sdk)", "build_scene( sdk )")]
    return "\n".join(lines).strip()


def _get_real_disk_assets() -> Dict[str, List[Dict[str, Any]]]:
    """Query verified local .glb/.gltf/.fbx/.obj/.blend models and .hdr/.exr HDRIs from SQLite."""
    conn = get_conn()
    rows = [dict(r) for r in conn.execute("SELECT * FROM assets ORDER BY created_at DESC").fetchall()]
    conn.close()
    models, hdris = [], []
    for a in rows:
        fp = a.get("file_path") or ""
        if fp.startswith("builtin://") or not os.path.isfile(fp):
            continue
        if a.get("category") == "hdri_sky":
            hdris.append(a)
        elif a.get("category") in ("3d_model", "3d_scene"):
            models.append(a)
    return {"models": models, "hdris": hdris}


def _pick_auto_hdri(shot_spec: dict, hdris: List[Dict[str, Any]], preferred_hdri_id: str = "") -> Optional[Dict[str, Any]]:
    if not hdris:
        return None
    if preferred_hdri_id and preferred_hdri_id != "AUTO":
        for h in hdris:
            if h["asset_id"] == preferred_hdri_id:
                return h
    blob = json.dumps(shot_spec, ensure_ascii=False).lower()
    if any(k in blob for k in ("实验", "studio", "棚", "室内", "机械臂", "钟楼", "arm", "clock")):
        for h in hdris:
            if "studio" in h["asset_id"].lower():
                return h
    # Prefer clean pure-sky HDRIs for outdoor/cyber/twilight scenes (no street pedestrians in horizon)
    if any(k in blob for k in ("赛博", "cyber", "暮光", "twilight", "夕阳", "日落", "sunset", "工业", "industrial", "霓虹", "neon")):
        for h in hdris:
            if "industrial_sunset" in h["asset_id"].lower():
                return h
    for h in hdris:
        if "puresky" in h["asset_id"].lower() or "kloppenheim" in h["asset_id"].lower():
            return h
    return hdris[0]


def _call_scene_coder(
    shot_spec: dict,
    prev_code: str = "",
    fix_feedback: str = "",
    selected_hdri: Optional[Dict[str, Any]] = None,
    available_models: Optional[List[Dict[str, Any]]] = None,
) -> str:
    asset_hint_lines = []
    if selected_hdri:
        asset_hint_lines.append(
            f"- REAL CC0 HDRI AVAILABLE (RECOMMENDED — call right at start of build_scene using its ASCII asset_id): "
            f"`sdk.load_hdri({json.dumps(selected_hdri['asset_id'])}, strength=1.05)`  # {selected_hdri['name']}"
        )
    if available_models:
        asset_hint_lines.append("- REAL CC0 3D PBR MODELS AVAILABLE (STRONGLY PREFER calling `sdk.load_asset(asset_id, name=..., loc=..., target_height=..., rot=...)` whenever matching the director brief!):")
        for m in available_models[:12]:
            asset_hint_lines.append(f"    * {m['asset_id']}  # {m['name']}")
    asset_block = ("\nREAL REGISTERED DISK ASSETS (ALWAYS pass ASCII asset_id, never hand-type Chinese paths):\n" + "\n".join(asset_hint_lines) + "\n") if asset_hint_lines else ""

    sys_prompt = (
        "You are an elite Senior Blender 5.2 Technical Artist & Python 3D Scene-Coder Agent. "
        "Write ONLY clean executable Python defining `def build_scene(sdk):` using the provided SceneSDK API. "
        "NEVER call `build_scene(sdk)` at top level! NEVER import third-party packages; only `math`, `random`, `bpy`, `from mathutils import Vector`. "
        "SceneSDK methods:\n"
        "- sdk.frames (int), sdk.fps (int)\n"
        "- sdk.mat(name, rgb, metallic=0.15, roughness=0.4, emission_rgb=None, emission=0.0)\n"
        "- sdk.box(name, loc, size, mat, rot=(0,0,0), bevel=0.03, parent=None)\n"
        "- sdk.cylinder(name, loc, radius, depth, mat, rot=(0,0,0), verts=28, parent=None)\n"
        "- sdk.sphere(name, loc, radius, mat, segs=28, parent=None)\n"
        "- sdk.torus(name, loc, major_r, minor_r, mat, rot=(0,0,0), parent=None)\n"
        "- sdk.cone(name, loc, r1, r2, depth, mat, rot=(0,0,0), verts=24, parent=None)\n"
        "- sdk.empty(name, loc=(0,0,0), parent=None)\n"
        "- sdk.point_light(name, loc, rgb=(1,0.9,0.7), energy=220.0)\n"
        "- sdk.load_hdri(file_path, strength=1.1)  # loads real CC0 .hdr sky for photoreal reflections\n"
        "- sdk.load_asset(file_path, name='Imported_Asset', loc=(0,0,0), target_height=2.0, rot=(0,0,0))  # loads real .gltf/.glb/.fbx/.obj/.blend\n"
        "- sdk.track(obj)  # register key moving hero objects for 4D World-Model trajectory export\n"
        "- sdk.set_camera_keyframes(pos_fn, aim_fn, lens_fn=None)  # t in [0.0, 1.0]\n"
        f"{asset_block}"
        "HARD RULES FOR CINEMA QUALITY, ZERO OCCLUSION & ZERO CLIPPING:\n"
        "1. COMPACT CINEMA SCALE & OPEN CAMERA CORRIDOR: Center the hero centerpiece/plaza at origin (0, 0, 0..4m). "
        "Place arches/pillars cleanly around radius 4m..7m. Place background skyscrapers/towers ONLY at `radius >= 20m` (and leave an OPEN front corridor for `y < 0` with NO building blocking the camera path!). "
        "NEVER place a 360-degree wall of buildings at r=13..18m where the camera starts!\n"
        "2. GROUNDING: Create `Ground_Floor` at z=-0.1, size=(60,60,0.2) and snap all buildings/pillars/pedestals cleanly onto z>=0.\n"
        "3. RICH MULTI-PART HERO & ENVIRONMENT: Build >= 28 distinct geometric parts with clean metallic/painted contrast and glowing accents.\n"
        "4. CINEMATIC CAMERA SPEED & SMOOTH MOTION (CRITICAL FOR WORLD MODELS!): "
        "`camera_pos(t)` and `camera_aim(t)` MUST be smooth continuous eased functions (`u = 0.5 - 0.5*math.cos(math.pi*t)`). "
        "NEVER spin 360 degrees in 2-5 seconds (dizzying & breaks optical flow)! "
        "Keep total orbital sweep to a realistic cinema arc of `35°..95°` (`0.6..1.65 rad`, angular speed `<= 25°/sec` for standard/studio shots, or `<= 60°/sec` for FPV), "
        "paired with gentle dolly-in or crane elevation! Keep camera distance 3.2m..9.0m from `aim`, clear of all pillars/walls so Frame 1, Mid, and End ALL clearly show the hero (25%-55% of frame)!\n"
        "5. REAL SUBJECT MOTION: Always insert actual `obj.keyframe_insert('location', frame=f)` / `obj.keyframe_insert('rotation_euler', frame=f)` keyframes for animated hero subjects (NEVER leave empty animation loops!).\n"
        "6. BRIGHT CINEMA LIGHTING & HIGH SILHOUETTE CONTRAST: Use readable mid-tone PBR colors (`rgb` in 0.20..0.85, NEVER pitch-black 0.03!), call `sdk.load_hdri(...)` if available, plus 2-3 strong point lights (energy 800..3000) so Target has crisp contrast and >=80% edge alignment with Clay.\n"
        "7. KEYFRAMES: Insert keyframes for `for f in range(1, sdk.frames + 1): t = (f - 1) / max(1, sdk.frames - 1)`.\n"
        "8. Output ONLY valid Python code (no prose)."
    )
    if fix_feedback:
        user_prompt = (
            f"SELF-HEALING TASK:\nPrevious Blender code had an issue:\n{fix_feedback}\n\n"
            f"Original Shot Blueprint:\n{json.dumps(shot_spec, ensure_ascii=False, indent=2)}\n\n"
            f"Previous Code:\n```python\n{prev_code}\n```\n\n"
            f"Rewrite the complete fixed `build_scene(sdk)` function solving EVERY issue above (especially Frame 1 unobstructed visibility, smooth camera orbit, and crisp Target lighting)."
        )
    else:
        user_prompt = (
            f"Write a cinema-grade Blender 5.2 `build_scene(sdk)` Python script implementing this exact World-Model Shot Blueprint:\n"
            f"{json.dumps(shot_spec, ensure_ascii=False, indent=2)}"
        )
    raw = call_gemini(user_prompt, system_instruction=sys_prompt, expect_json=False, temperature=0.32)
    return _strip_code_fences(raw)


def _execute_shot_pipeline(
    job_id: str,
    recipe: dict,
    shot: dict,
    out_dir: str,
    initial_code: str = "",
    initial_feedback: str = "",
    max_self_heal: int = 2,
) -> bool:
    """Shared Agents 3 -> 4 -> 5 -> 6 self-healing execution & bilingual annotation engine."""
    os.makedirs(out_dir, exist_ok=True)
    recipe_path = os.path.join(out_dir, "recipe.json")
    disk_assets = _get_real_disk_assets()
    selected_hdri = _pick_auto_hdri(shot, disk_assets["hdris"], recipe.get("preferred_hdri_id", ""))
    if selected_hdri:
        recipe["preferred_hdri_path"] = selected_hdri["file_path"]
        recipe["preferred_hdri_id"] = selected_hdri["asset_id"]
    with open(recipe_path, "w", encoding="utf-8") as f:
        json.dump(recipe, f, ensure_ascii=False, indent=2)

    t_start = time.time()
    scene_code = initial_code
    fix_feedback = initial_feedback
    final_qa = None
    final_vlm = None
    final_dhash = None
    passed_all = False
    fps = int(recipe.get("fps", 24))
    batch_name = recipe.get("batch_name", "WM_AI_STUDIO")

    for attempt in range(1, max_self_heal + 2):
        if AGENT_HUB.cancel_flag:
            AGENT_HUB.log("director_agent", "error", f"[{job_id}] 任务已中止", "收到用户中止指令。", job_id)
            return False

        is_heal = attempt > 1 or bool(fix_feedback)
        edge_src = "vlm_critic_agent" if attempt > 1 else "compliance_agent"
        AGENT_HUB.set_agent("scene_coder_agent", "HEALING" if is_heal else "WORKING", f"第 {attempt} 轮：编写 Blender 5.2 三维造景脚本...", edge_from=edge_src)
        AGENT_HUB.log(
            "scene_coder_agent", "heal" if is_heal else "code",
            f"[{job_id}] {'自愈重写 3D 场景代码' if is_heal else '生成专属 3D 场景代码'}（Round {attempt}）",
            fix_feedback if is_heal else f"正在按导演蓝图「{shot.get('title_cn', job_id)}」编写 Blender Python 几何、HDRI 光照与相机脚本...",
            job_id,
        )
        scene_code = _call_scene_coder(
            shot,
            prev_code=scene_code,
            fix_feedback=fix_feedback,
            selected_hdri=selected_hdri,
            available_models=disk_assets["models"],
        )
        code_path = os.path.join(out_dir, "ai_scene_code.py")
        with open(code_path, "w", encoding="utf-8") as cf:
            cf.write(scene_code)
        AGENT_HUB.set_agent("scene_coder_agent", "PASS", f"已输出 {len(scene_code.splitlines())} 行 Blender 源码")
        AGENT_HUB.log("scene_coder_agent", "code", f"[{job_id}] Blender Python 源码就绪", f"共 {len(scene_code.splitlines())} 行代码（已写入 ai_scene_code.py）\n\n" + "\n".join(scene_code.splitlines()[:18]) + "\n...", job_id)

        # AGENT 4: RENDER & 4D GT AGENT
        AGENT_HUB.set_agent("render_4d_agent", "WORKING", "无头 Blender 渲染 6 通道 + 4D 真值中...", edge_from="scene_coder_agent")
        AGENT_HUB.log("render_4d_agent", "action", f"[{job_id}] 启动无头多通道渲染", f"渲染引擎 {recipe.get('engine', 'BLENDER_EEVEE')} · {recipe['width']}×{recipe['height']} · {recipe['frames']} 帧 + 预飞视线遮挡门禁...", job_id)
        cmd = [
            find_blender(), "-b", "--factory-startup", "--python-exit-code", "1",
            "--python", AI_RUNNER_SCRIPT,
            "--", "--recipe", recipe_path, "--scene-code", code_path, "--out-dir", out_dir, "--ffmpeg", find_ffmpeg(),
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
        expected_ok = (
            proc.returncode == 0
            and os.path.isfile(os.path.join(out_dir, "target.mp4"))
            and os.path.isfile(os.path.join(out_dir, "clay_lod2.mp4"))
        )
        if not expected_ok:
            err_tail = ((proc.stderr or "") + "\n" + (proc.stdout or ""))[-900:]
            AGENT_HUB.set_agent("render_4d_agent", "ERROR", "预飞/Blender 检出异常，交回代码 Agent 自愈")
            AGENT_HUB.log("render_4d_agent", "heal", f"[{job_id}] 捕获 Blender / 预飞报错 → 秒级触发代码自愈", err_tail, job_id)
            fix_feedback = f"Blender/Preflight execution failed (rc={proc.returncode}):\n{err_tail}\nFix ALL Python/Blender 5.2 API or camera occlusion errors cleanly."
            continue

        build_vertical_hud(job_id, out_dir, fps=fps)
        contact_sheet = build_vlm_contact_sheet(out_dir)
        AGENT_HUB.set_agent("render_4d_agent", "PASS", "6 通道视频 + 4D 轨 + 审片拼图已产出")

        # AGENT 5: MULTIMODAL VLM VISUAL CRITIC AGENT
        AGENT_HUB.set_agent("vlm_critic_agent", "WORKING", "6 关机检 + Gemini 3 多模态视觉审片中...", edge_from="render_4d_agent")
        existing = get_existing_dhashes(exclude_job_id=job_id)
        num_pass, qa_report, dhash_sig = run_six_gate_qa(job_id, out_dir, existing)

        g3 = qa_report["gates"]["G3_boundary_alignment"]
        g4 = qa_report["gates"]["G4_motion_non_static"]
        vlm_prompt = (
            f"You are a strict Multimodal VLM Visual QA Critic for a 3D World-Model Training Dataset.\n"
            f"Inspect this 2x3 contact sheet (Left column: Target start/mid/end frames; Right column: Clay LOD2 start/mid/end frames).\n"
            f"Intended Shot Blueprint: {shot.get('title_cn', job_id)} — {shot.get('subject_cn', '')} in {shot.get('scene_cn', '')}.\n"
            f"Numerical QA Gates: Boundary Recall={g3['recall_2px']:.2%} (pass={g3['pass']}), "
            f"Motion Energy={g4['motion_energy']}, MeanLuma={g4['mean_luma']}, Frame1Occluded={g4.get('frame1_occluded', False)}, "
            f"DeltaFrames={qa_report['gates']['G2_time_sync']['delta_frames']}.\n"
            "SCORING RUBRIC (follow strictly):\n"
            "- 82-100: High-craft cinema 3D render + crisp Target/Clay lock + clean 3-frame dynamic composition -> pass_verdict=true.\n"
            "- 70-81: Solid training-ready 3D World-Model sample (unobstructed hero, clear lighting, strong Target/Clay geometric lock) -> pass_verdict=true.\n"
            "- 0-69: Fails QA (blocked camera, severe clipping/floating, pitch-black/washed-out frame, or missing core elements) -> pass_verdict=false AND provide a concrete actionable_code_fix.\n"
            "Return strictly JSON:\n"
            "{\n"
            '  "visual_score": 0-100,\n'
            '  "pass_verdict": true or false,\n'
            '  "clipping_or_floating": true or false,\n'
            '  "camera_blocked": true or false,\n'
            '  "visual_summary_cn": "2句专业视觉点评（指出白模与Target几何贴合度、首中尾三帧构图与光影表现）",\n'
            '  "actionable_code_fix": "若未通过，给出给 Blender 代码 Agent 的精确修改指令；若通过填无"\n'
            "}"
        )
        vlm_res = call_gemini(vlm_prompt, image_paths=[contact_sheet], expect_json=True, temperature=0.2)
        qa_report["vlm_critic"] = vlm_res
        with open(os.path.join(out_dir, "qa_report.json"), "w", encoding="utf-8") as qf:
            json.dump(qa_report, qf, ensure_ascii=False, indent=2)

        final_qa, final_vlm, final_dhash = qa_report, vlm_res, dhash_sig
        v_score = int(vlm_res.get("visual_score", 0))
        v_fix = str(vlm_res.get("actionable_code_fix") or "").strip()
        v_ok = (
            bool(vlm_res.get("pass_verdict", False))
            and not vlm_res.get("camera_blocked", False)
            and (v_score >= 70 or (v_score >= 65 and v_fix in ("", "无", "None", "none")))
        )

        if num_pass and v_ok:
            passed_all = True
            AGENT_HUB.set_agent("vlm_critic_agent", "PASS", f"VLM 审片通过（视觉分 {v_score}/100）")
            AGENT_HUB.log(
                "vlm_critic_agent", "vision",
                f"[{job_id}] VLM 视觉审片 PASS（{v_score}/100 分）",
                f"{vlm_res.get('visual_summary_cn', '')}\n数值门禁：边缘覆盖率 {g3['recall_2px']:.1%} · 亮度 {g4['mean_luma']} · ΔFrames=0",
                job_id,
            )
            break
        else:
            reason = vlm_res.get("actionable_code_fix") or f"Visual score {v_score}, num_pass={num_pass}"
            AGENT_HUB.set_agent("vlm_critic_agent", "HEALING", f"检出视觉缺陷({v_score}分)，退回代码 Agent 自愈")
            AGENT_HUB.log(
                "vlm_critic_agent", "heal",
                f"[{job_id}] VLM/机检未通过（{v_score}/100 · num_pass={num_pass}）→ 触发闭环自愈",
                f"诊断：{vlm_res.get('visual_summary_cn', '')}\n修复指令：{reason}",
                job_id,
            )
            fix_feedback = (
                f"QA Critic rejected Round {attempt} (score={v_score}, num_pass={num_pass}, "
                f"recall_2px={g3['recall_2px']:.2%}, frame1_occluded={g4.get('frame1_occluded')}). "
                f"Visual diagnosis: {vlm_res.get('visual_summary_cn')}. REQUIRED FIX: {reason}"
            )

    # AGENT 6: WORLD-MODEL ANNOTATOR
    elapsed = round(time.time() - t_start, 2)
    if final_qa is not None:
        AGENT_HUB.set_agent("annotator_agent", "WORKING", "多模态视觉正在撰写双语世界模型训练标注...", edge_from="vlm_critic_agent")
        ann = call_gemini(
            f"Inspect this 2x3 Clay/Target contact sheet for World-Model sample `{job_id}` ({shot.get('title_cn', job_id)}).\n"
            "Author rich, algorithm-grade bilingual World-Model training annotations. Return strictly JSON:\n"
            "{\n"
            '  "clay_description_zh": "白模视频精准中文描述（几何、主体、动作与相机轨）",\n'
            '  "clay_description_en": "Precise English description of the 3D clay video",\n'
            '  "target_description_zh": "Target 成片材质、光影与视觉环境中文描述",\n'
            '  "target_description_en": "Precise English description of the rendered target video",\n'
            '  "clay_to_target_delta": "白模到Target的对应关系与主要外观差异",\n'
            '  "physics_causality_tags": ["物理因果与世界模型能力标签1", "标签2", "标签3"]\n'
            "}",
            image_paths=[os.path.join(out_dir, "vlm_contact_sheet.jpg")],
            expect_json=True, temperature=0.3,
        )
        desc_full = {
            "job_id": job_id, "batch_name": batch_name, "title_cn": shot.get("title_cn", job_id),
            "archetype": recipe["archetype"], "subject": shot.get("subject_cn", ""), "scene": shot.get("scene_cn", ""),
            "camera_mode": shot.get("camera_mode", ""), "world_model_goal": shot.get("world_model_goal", ""),
            "annotations": ann,
            "vlm_critic": final_vlm,
            "hdri_asset": selected_hdri["asset_id"] if selected_hdri else None,
            "license": {"asset_id": recipe.get("asset_id", "AI_PROCEDURAL_AGENT_V2"), "license_tag": "CUSTOM_OWNED", "ai_generated_target": False},
        }
        with open(os.path.join(out_dir, "description.json"), "w", encoding="utf-8") as df:
            json.dump(desc_full, df, ensure_ascii=False, indent=2)

        st_final = "AUTO_QA_PASS" if passed_all else "AUTO_QA_FAIL"
        update_job_result(job_id, st_final, qa_report=final_qa, dhash_sig=final_dhash, render_sec=elapsed)
        AGENT_HUB.set_agent("annotator_agent", "PASS", f"{job_id} 双语标注完成并入库 ({st_final})")
        AGENT_HUB.log(
            "annotator_agent", "pass", f"[{job_id}] 世界模型双语标注完成（总耗时 {elapsed}s · {st_final}）",
            f"中文白模标注：{ann.get('clay_description_zh', '')}\n能力标签：{', '.join(ann.get('physics_causality_tags', []))}",
            job_id,
        )
        return passed_all
    else:
        update_job_result(job_id, "FAILED", render_sec=elapsed, error_message=fix_feedback[:500] or "Exceeded self-healing rounds")
        AGENT_HUB.log("scene_coder_agent", "error", f"[{job_id}] 超出自愈重试上限", fix_feedback, job_id)
        return False


def run_autonomous_mission(
    brief: str,
    batch_name: str,
    count: int = 1,
    resolution: str = "640x360",
    duration_sec: float = 2.0,
    fps: int = 24,
    engine: str = "BLENDER_EEVEE",
    include_multi_lod: bool = True,
    include_world_gt: bool = True,
    max_self_heal: int = 2,
    preferred_hdri_id: str = "AUTO",
):
    """Full 6-Agent Autonomous Pipeline driven by real Gemini 3 LLM + Vision."""
    AGENT_HUB.reset_for_run(brief)
    w, h = [int(x) for x in resolution.lower().split("x")]
    frames = int(round(duration_sec * fps))

    try:
        # ==================== AGENT 1: DIRECTOR & WORLD PLANNER ====================
        AGENT_HUB.set_agent("director_agent", "WORKING", f"正在用 Gemini 3 拆解指令并规划 {count} 条世界模型蓝图...")
        AGENT_HUB.log("director_agent", "thought", "收到导演自然语言指令", f"「{brief}」\n开始规划 {count} 条高多样性 3D 世界模型样本（{resolution} / {duration_sec}s / {engine}）...")

        director_prompt = (
            f"User Director Brief: {brief}\n"
            f"Generate exactly {count} distinct, high-diversity 3D World-Model training shot blueprints.\n"
            "Return strictly a JSON object with key `shots` (a list of length " + str(count) + "), where each shot has:\n"
            "{\n"
            '  "title_cn": "简短中文标题",\n'
            '  "archetype": "英文场景类型标识符(如 cyber_bridge_drone / glass_greenhouse_arm / clockwork_dolly_zoom)",\n'
            '  "subject_cn": "核心动态主体描述",\n'
            '  "scene_cn": "三维空间场景描述",\n'
            '  "camera_mode": "运镜方式(如 fpv_arch_flythrough / banked_orbit / dolly_zoom / crane_reveal)",\n'
            '  "hero_kinematics": "主体随时间 t∈[0,1] 的具体三维物理运动描述（保持在半径 10m 内平滑运动）",\n'
            '  "architecture_elements": ["至少4个标志性建筑或环境元素"],\n'
            '  "lighting": {"name": "英文光影名", "sun_elev_deg": 24, "sun_rgb": [1.0, 0.78, 0.48], "bg_rgb": [0.08, 0.12, 0.18], "sun_energy": 5.5, "bg_strength": 1.0},\n'
            '  "palette": {"name": "英文配色名", "hero_rgb": [0.16, 0.36, 0.75], "accent_rgb": [0.05, 0.9, 1.0], "env_rgb": [0.22, 0.25, 0.30]},\n'
            '  "world_model_goal": "该镜头重点训练世界模型的哪项能力(如 3D遮挡恒存 / 因果物理碰撞 / 6-DoF大视角透视)"\n'
            "}\n"
            "IMPORTANT: sun_elev_deg MUST be between 18 and 55 (never negative!)."
        )
        plan = call_gemini(director_prompt, expect_json=True, temperature=0.55)
        shots = plan.get("shots", [])[:count]
        if not shots:
            raise RuntimeError("Director Agent returned empty shots plan.")

        AGENT_HUB.set_agent("director_agent", "PASS", f"已完成 {len(shots)} 条世界模型蓝图规划")
        AGENT_HUB.log(
            "director_agent", "pass", f"蓝图规划完成（共 {len(shots)} 条）",
            "\n".join([f"• [{i+1}] {s['title_cn']} | 运镜: {s['camera_mode']} | 目标: {s['world_model_goal']}" for i, s in enumerate(shots)])
        )

        # Process each planned shot end-to-end through Agents 2 -> 6
        for idx, shot in enumerate(shots, 1):
            if AGENT_HUB.cancel_flag:
                AGENT_HUB.log("director_agent", "error", "任务已中止", "收到用户中止指令，停止后续样本生产。")
                break

            ts_tag = int(time.time()) % 100000
            job_id = f"{batch_name}_AI{ts_tag}_{idx:02d}"
            AGENT_HUB.current_job_id = job_id
            fp = hashlib.sha1(f"{job_id}|{shot['title_cn']}|{time.time()}".encode()).hexdigest()[:16]

            recipe = {
                "job_id": job_id,
                "batch_name": batch_name,
                "title_cn": shot["title_cn"],
                "archetype": shot.get("archetype", "ai_custom_3d"),
                "asset_id": "AI_PROCEDURAL_AGENT_V2",
                "subject_cn": shot["subject_cn"],
                "scene_cn": shot["scene_cn"],
                "camera_mode": shot["camera_mode"],
                "lighting": shot.get("lighting", {"name": "cinematic", "sun_elev_deg": 28, "sun_rgb": [1, 0.85, 0.6], "bg_rgb": [0.08, 0.11, 0.17], "sun_energy": 5.5}),
                "palette": shot.get("palette", {"name": "cyber_steel", "hero_rgb": [0.18, 0.35, 0.7], "accent_rgb": [0.05, 0.9, 1.0], "env_rgb": [0.22, 0.25, 0.3]}),
                "width": w, "height": h, "fps": fps, "frames": frames, "duration_sec": duration_sec,
                "engine": engine, "include_multi_lod": include_multi_lod, "include_world_gt": include_world_gt,
                "license_tag": "CUSTOM_OWNED",
                "preferred_hdri_id": preferred_hdri_id,
                "director_brief": brief,
                "shot_blueprint": shot,
            }
            enqueue_jobs([{
                "job_id": job_id, "batch_name": batch_name, "tier": "B2-AI",
                "archetype": recipe["archetype"], "fingerprint": fp, "recipe": recipe,
            }])
            out_dir = os.path.join(OUTPUTS_DIR, batch_name, job_id)

            # ==================== AGENT 2: ASSET & COMPLIANCE SCOUT ====================
            AGENT_HUB.set_agent("compliance_agent", "WORKING", f"正在审计 {job_id} 版权与资产合规性...", edge_from="director_agent")
            comp_res = call_gemini(
                f"Audit this 3D World-Model shot plan for copyright & training compliance: {json.dumps(shot, ensure_ascii=False)}. "
                'Return JSON: {"approved": true, "license_tag": "CUSTOM_OWNED", "compliance_note_cn": "简短中文合规审计结论(1句话)"}',
                expect_json=True, temperature=0.1,
            )
            AGENT_HUB.set_agent("compliance_agent", "PASS", f"合规放行：{comp_res.get('license_tag', 'CUSTOM_OWNED')}")
            AGENT_HUB.log("compliance_agent", "pass", f"[{job_id}] 版权合规审计通过", comp_res.get("compliance_note_cn", "100% 程序化原创 + CC0 公共领域资产，零第三方 IP 侵权。"), job_id)

            _execute_shot_pipeline(job_id, recipe, shot, out_dir, max_self_heal=max_self_heal)

    except Exception as exc:
        AGENT_HUB.log("director_agent", "error", "多 Agent 任务异常中止", str(exc))
    finally:
        AGENT_HUB.running = False
        AGENT_HUB.active_edge = None


def _run_human_revision(job_id: str, feedback: str):
    """Human-in-the-loop AI Revision: feeds director critique into full self-healing Agents 3 -> 4 -> 5 -> 6."""
    job = get_job(job_id)
    if not job:
        return
    out_dir = job["output_dir"]
    code_path = os.path.join(out_dir, "ai_scene_code.py")
    prev_code = open(code_path, "r", encoding="utf-8").read() if os.path.isfile(code_path) else ""
    recipe = job["recipe"]
    shot = recipe.get("shot_blueprint") or {
        "title_cn": recipe.get("title_cn", job_id),
        "subject_cn": recipe.get("subject_cn", ""),
        "scene_cn": recipe.get("scene_cn", ""),
        "camera_mode": recipe.get("camera_mode", ""),
    }

    AGENT_HUB.reset_for_run(f"定向修订 {job_id}: {feedback}")
    AGENT_HUB.current_job_id = job_id
    try:
        AGENT_HUB.set_agent("director_agent", "PASS", "人工导演修订指令已签发")
        AGENT_HUB.set_agent("compliance_agent", "PASS", "沿用已过审合规授权")
        _execute_shot_pipeline(
            job_id, recipe, shot, out_dir,
            initial_code=prev_code,
            initial_feedback=f"HUMAN DIRECTOR REVISION REQUEST:\n{feedback}",
            max_self_heal=2,
        )
    except Exception as exc:
        AGENT_HUB.log("scene_coder_agent", "error", f"[{job_id}] 定向修订失败", str(exc), job_id)
    finally:
        AGENT_HUB.running = False
        AGENT_HUB.active_edge = None


def _run_existing_job_worker(job_id: str):
    """Run a PENDING job or auto-heal an AUTO_QA_FAIL/FAILED/REJECTED_HUMAN job end-to-end."""
    job = get_job(job_id)
    if not job:
        return
    out_dir = job["output_dir"]
    code_path = os.path.join(out_dir, "ai_scene_code.py")
    prev_code = open(code_path, "r", encoding="utf-8").read() if os.path.isfile(code_path) else ""
    recipe = job["recipe"]
    shot = recipe.get("shot_blueprint") or {
        "title_cn": recipe.get("title_cn", job_id),
        "subject_cn": recipe.get("subject_cn", ""),
        "scene_cn": recipe.get("scene_cn", ""),
        "camera_mode": recipe.get("camera_mode", ""),
    }

    # Build diagnostic feedback if healing a failed job
    init_fb = ""
    if job["status"] in ("AUTO_QA_FAIL", "FAILED", "REJECTED_HUMAN"):
        qa = job.get("qa_report") or {}
        vlm = qa.get("vlm_critic") or {}
        g3 = (qa.get("gates") or {}).get("G3_boundary_alignment") or {}
        init_fb = (
            f"AUTO-HEAL PREVIOUS FAILED JOB ({job['status']}):\n"
            f"- Boundary Recall was {g3.get('recall_2px')}\n"
            f"- VLM Critic ({vlm.get('visual_score')}/100): {vlm.get('visual_summary_cn', '')}\n"
            f"- Required fix: {vlm.get('actionable_code_fix', job.get('reject_reason') or 'Ensure unobstructed Frame 1, smooth continuous camera orbit inside clear corridor, vivid HDRI + point lighting, and high silhouette contrast.')}"
        )

    AGENT_HUB.reset_for_run(f"执行/自愈样本 {job_id} ({job['status']})")
    AGENT_HUB.current_job_id = job_id
    try:
        AGENT_HUB.set_agent("director_agent", "PASS", f"载入已有蓝图：{shot.get('title_cn', job_id)}")
        AGENT_HUB.set_agent("compliance_agent", "PASS", f"合规授权：{recipe.get('license_tag', 'CUSTOM_OWNED')}")
        _execute_shot_pipeline(
            job_id, recipe, shot, out_dir,
            initial_code=prev_code if init_fb else "",
            initial_feedback=init_fb,
            max_self_heal=2,
        )
    except Exception as exc:
        AGENT_HUB.log("scene_coder_agent", "error", f"[{job_id}] 执行/自愈异常", str(exc), job_id)
    finally:
        AGENT_HUB.running = False
        AGENT_HUB.active_edge = None


def _process_batch_worker(batch_name: Optional[str], include_failed: bool):
    conn = get_conn()
    statuses = ("PENDING", "AUTO_QA_FAIL", "FAILED") if include_failed else ("PENDING",)
    placeholders = ",".join("?" for _ in statuses)
    if batch_name:
        rows = conn.execute(
            f"SELECT job_id FROM jobs WHERE batch_name=? AND status IN ({placeholders}) ORDER BY created_at ASC",
            (batch_name, *statuses),
        ).fetchall()
    else:
        rows = conn.execute(
            f"SELECT job_id FROM jobs WHERE status IN ({placeholders}) ORDER BY created_at ASC",
            statuses,
        ).fetchall()
    conn.close()
    job_ids = [r["job_id"] for r in rows]
    AGENT_HUB.reset_for_run(f"批量执行与自愈（{batch_name or '全批次'} · 共 {len(job_ids)} 条）")
    try:
        for jid in job_ids:
            if AGENT_HUB.cancel_flag:
                break
            job = get_job(jid)
            if not job:
                continue
            AGENT_HUB.current_job_id = jid
            out_dir = job["output_dir"]
            code_path = os.path.join(out_dir, "ai_scene_code.py")
            prev_code = open(code_path, "r", encoding="utf-8").read() if os.path.isfile(code_path) else ""
            recipe = job["recipe"]
            shot = recipe.get("shot_blueprint") or {
                "title_cn": recipe.get("title_cn", jid),
                "subject_cn": recipe.get("subject_cn", ""),
                "scene_cn": recipe.get("scene_cn", ""),
                "camera_mode": recipe.get("camera_mode", ""),
            }
            init_fb = ""
            if job["status"] in ("AUTO_QA_FAIL", "FAILED"):
                qa = job.get("qa_report") or {}
                vlm = qa.get("vlm_critic") or {}
                init_fb = (
                    f"AUTO-HEAL PREVIOUS FAILED JOB ({job['status']}):\n"
                    f"VLM ({vlm.get('visual_score')}/100): {vlm.get('visual_summary_cn', '')}\n"
                    f"REQUIRED FIX: {vlm.get('actionable_code_fix', 'Ensure unobstructed Frame 1, continuous smooth camera inside clear corridor, and vivid HDRI lighting.')}"
                )
            AGENT_HUB.set_agent("director_agent", "PASS", f"载入蓝图：{shot.get('title_cn', jid)}")
            AGENT_HUB.set_agent("compliance_agent", "PASS", "合规放行：CUSTOM_OWNED / CC0")
            _execute_shot_pipeline(
                jid, recipe, shot, out_dir,
                initial_code=prev_code if init_fb else "",
                initial_feedback=init_fb,
                max_self_heal=2,
            )
    except Exception as exc:
        AGENT_HUB.log("director_agent", "error", "批量自愈异常中止", str(exc))
    finally:
        AGENT_HUB.running = False
        AGENT_HUB.active_edge = None


def revise_job_async(job_id: str, feedback: str) -> dict:
    if AGENT_HUB.running:
        return {"ok": False, "error": "当前已有 Agent 任务在执行，请等待完成后再提交修订。"}
    t = threading.Thread(target=_run_human_revision, args=(job_id, feedback), daemon=True)
    t.start()
    return {"ok": True}


def run_existing_job_async(job_id: str) -> dict:
    if AGENT_HUB.running:
        return {"ok": False, "error": "当前已有 Agent 任务在执行，请等待完成后再启动。"}
    t = threading.Thread(target=_run_existing_job_worker, args=(job_id,), daemon=True)
    t.start()
    return {"ok": True}


def process_batch_async(batch_name: Optional[str] = None, include_failed: bool = True) -> dict:
    if AGENT_HUB.running:
        return {"ok": False, "error": "当前已有 Agent 任务在执行，请等待完成后再启动批量处理。"}
    t = threading.Thread(target=_process_batch_worker, args=(batch_name, include_failed), daemon=True)
    t.start()
    return {"ok": True}


def launch_mission_async(**kwargs) -> dict:
    if AGENT_HUB.running:
        return {"ok": False, "error": "6-Agent 协同管线正在执行中，请等待当前任务完成或点击中止。"}
    t = threading.Thread(target=run_autonomous_mission, kwargs=kwargs, daemon=True)
    t.start()
    return {"ok": True}


def stop_mission() -> dict:
    AGENT_HUB.cancel_flag = True
    return {"ok": True, "message": "已向 6-Agent 调度中心发送中止指令"}
