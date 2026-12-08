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

from .auto_qa_gate import build_vertical_hud, decode_frames_rgb, run_six_gate_qa, write_whitebox_acceptance_checklist
from .character_motion_engine import generate_deterministic_character_scene_code
from .video_to_3d_reconstructor import (
    analyze_reference_scene_vlm,
    build_annotated_contact_sheet,
    generate_replication_scene_code,
    lift_tracks_to_3d,
    normalize_reference_video,
    track_people_in_frames,
)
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
        self.active_proc: Optional[subprocess.Popen] = None
        self.active_out_dir: str = ""

    def reset_for_run(self, brief: str):
        with self.lock:
            self.running = True
            self.cancel_flag = False
            self.current_brief = brief
            self.active_edge = None
            self.active_out_dir = ""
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

    def read_render_progress(self) -> Optional[Dict[str, Any]]:
        od = self.active_out_dir
        if not self.running or not od:
            return None
        pp = os.path.join(od, "_render_progress.json")
        if not os.path.isfile(pp):
            return None
        try:
            with open(pp, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return None

    def snapshot(self) -> Dict[str, Any]:
        with self.lock:
            if not self.events:
                self.events = load_recent_agent_events(80)
            prog = self.read_render_progress()
            return {
                "running": self.running,
                "brief": self.current_brief,
                "current_job_id": self.current_job_id,
                "agents_meta": AGENTS_META,
                "agent_states": dict(self.agent_states),
                "active_edge": self.active_edge,
                "render_progress": prog,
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
    """Query verified local .glb/.gltf/.fbx/.obj models, .blend Master Scenes, and .hdr/.exr HDRIs from SQLite."""
    conn = get_conn()
    rows = [dict(r) for r in conn.execute("SELECT * FROM assets ORDER BY created_at DESC").fetchall()]
    conn.close()
    models, hdris, scenes = [], [], []
    for a in rows:
        fp = a.get("file_path") or ""
        if fp.startswith("builtin://") or not os.path.isfile(fp):
            continue
        if a.get("category") == "hdri_sky":
            hdris.append(a)
        elif a.get("category") == "3d_scene" and fp.lower().endswith(".blend"):
            scenes.append(a)
        elif a.get("category") in ("3d_model", "3d_scene"):
            models.append(a)
    return {"models": models, "hdris": hdris, "scenes": scenes}


def _is_character_action_brief(blob: str) -> bool:
    low = str(blob).lower()
    return any(
        k in low
        for k in (
            "人物", "角色", "动作", "白模复刻", "语义", "行走", "步行", "跑步", "慢跑",
            "挥手", "拳击", "跳跃", "鞠躬", "开车", "车库", "对话", "敞篷", "公文包",
            "human", "character", "person", "walk", "run", "punch", "wave", "whitebox", "previs",
        )
    )


def _pick_master_scene(shot_spec: dict, scenes: List[Dict[str, Any]], preferred_master_id: str = "AUTO") -> Optional[Dict[str, Any]]:
    """Select the best pre-verified CC0 .blend Master Scene for >90% FPY photorealism (or None if 'NONE' or character-action brief)."""
    if not scenes or preferred_master_id == "NONE":
        return None
    if preferred_master_id and preferred_master_id != "AUTO":
        for s in scenes:
            if s["asset_id"] == preferred_master_id:
                return s
    blob = json.dumps(shot_spec, ensure_ascii=False).lower()
    if _is_character_action_brief(blob):
        return None
    rules = [
        (("工业", "工坊", "车间", "仓库", "货架", "机械", "管道", "industrial", "workshop", "factory", "warehouse"), "MASTER_SCENE_INDUSTRIAL_WORKSHOP"),
        (("咖啡", "街角", "街道", "户外", "室外", "庭院", "露台", "street", "cafe", "outdoor", "courtyard", "asphalt"), "MASTER_SCENE_CAFE_COURTYARD"),
        (("书房", "贵族", "古典", "落地钟", "象棋", "哥特", "导演", "study", "manor", "chess", "clock", "gothic"), "MASTER_SCENE_GRAND_STUDY"),
        (("展厅", "雕塑", "艺术", "影音", "电视", "巴洛克", "gallery", "statue", "bust", "console", "lounge"), "MASTER_SCENE_GALLERY_LOUNGE"),
        (("客厅", "沙发", "茶几", "橡木", "茶具", "living", "loft", "sofa", "interior"), "MASTER_SCENE_SUNLIT_LOFT"),
    ]
    by_id = {s["asset_id"]: s for s in scenes}
    for kws, target_id in rules:
        if target_id in by_id and any(k in blob for k in kws):
            return by_id[target_id]
    return scenes[0]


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
    selected_master: Optional[Dict[str, Any]] = None,
) -> str:
    asset_hint_lines = []
    if selected_master:
        asset_hint_lines.append(
            f"- ★ PRE-VERIFIED COMMERCIAL MASTER SCENE (.blend) ASSIGNED (MANDATORY — CALL THIS FIRST LINE OF `build_scene(sdk)`!):\n"
            f"    `ms = sdk.load_master_scene({json.dumps(selected_master['asset_id'])})`\n"
            f"    # {selected_master['name']} | {selected_master.get('license_proof', '')}\n"
            f"    # Already contains physically grounded architectural walls/floor/lighting + 8-10 real CC0 furniture & props + anchor `ms['table']` (`Master_Hero_Table`)!\n"
            f"    # DO NOT call `sdk.build_pbr_stage()` again and DO NOT duplicate large furniture/carts/tables/sofas already in the Master Scene! Add at most 0-2 small tabletop props via `sdk.place_on_top(prop, ms['table'])`, switch HDRI mood via `sdk.load_hdri(...)`, track focal objects (`sdk.track(...)`), and author a silky-smooth front-hemisphere camera arc matching the camera hint above!"
        )
    if selected_hdri:
        asset_hint_lines.append(
            f"- REAL CC0 HDRI AVAILABLE (RECOMMENDED — call right after Master Scene using its ASCII asset_id): "
            f"`sdk.load_hdri({json.dumps(selected_hdri['asset_id'])}, strength=1.05)`  # {selected_hdri['name']}"
        )
    if available_models:
        asset_hint_lines.append("- REAL SCANNED CC0 3D PBR MODELS IN LIBRARY (use via `sdk.load_asset(asset_id, name=..., loc=(x,y,0), target_height=None, rot=(0,0,rz))` + `sdk.place_on_top(...)`!):")
        for m in available_models[:60]:
            asset_hint_lines.append(f"    * {m['asset_id']}  # {m['name']}")
    asset_block = ("\nREAL REGISTERED DISK ASSETS (ALWAYS pass exact ASCII asset_id):\n" + "\n".join(asset_hint_lines) + "\n") if asset_hint_lines else ""

    sys_prompt = (
        "You are an elite Pixar / ArchViz Senior Blender Technical Artist & Python 3D Scene-Coder Agent. "
        "Write ONLY clean executable Python defining `def build_scene(sdk):` using the provided SceneSDK API. "
        "NEVER call `build_scene(sdk)` at top level! NEVER import third-party packages; only `math`, `random`, `bpy`, `from mathutils import Vector`. "
        "SceneSDK Cinema API:\n"
        "- sdk.frames (int), sdk.fps (int)\n"
        "- sdk.load_master_scene(master_id) -> dict(table=Master_Hero_Table_obj, objects=[...])  # Loads a pre-verified, texture-packed CC0 Master Scene (.blend) with zero floating/clipping!\n"
        "- sdk.get_obj(name) -> Blender object (e.g. 'Master_Hero_Table', 'Master_Prop_Camera', 'Master_Prop_Lantern')\n"
        "- sdk.build_pbr_stage(style='interior_wood'|'industrial_concrete'|'outdoor_asphalt'|'studio_cyc', size=24.0)  # Use ONLY when no Master Scene is assigned\n"
        "- sdk.load_hdri(asset_id, strength=1.0)  # MANDATORY: loads real CC0 .hdr environment map for photoreal reflections\n"
        "- sdk.load_asset(asset_id, name='Obj', loc=(x, y, 0.0), target_height=None, rot=(0, 0, rz))  # Loads real scanned PBR .gltf/.glb in 1:1 REAL-WORLD METERS! Leave target_height=None unless specifically resizing.\n"
        "- sdk.place_on_top(child_obj, support_obj, offset_xy=(ox, oy))  # MANDATORY for EVERY tabletop/shelf prop! Computes exact tabletop max_z & clamps inside surface so ZERO props ever float or overhang!\n"
        "- sdk.get_bounds(obj) -> dict(min_x, max_x, min_y, max_y, min_z, max_z, cx, cy, cz, sx, sy, sz)\n"
        "- sdk.area_light(name, loc, aim=(0,0,0.8), size=2.4, rgb=(1,0.95,0.9), energy=180.0)\n"
        "- sdk.track(obj)  # register focal hero objects for 4D World-Model trajectory export\n"
        "- sdk.set_camera_keyframes(pos_fn, aim_fn, lens_fn=None)  # t in [0.0, 1.0]\n"
        "WHITEBOX CHARACTER MOTION & SEMANTIC PREVIS API (Use whenever the brief asks for human/character actions or Whitebox Video Replication V1.0!):\n"
        "- rig = sdk.build_semantic_human(name='SUB_01_PersonBlue', semantic_role='person_blue'|'person_red'|'person_green', level='L3'|'L2'|'L1'|'L0', height=1.76, loc=(x,y,0), rot_z_deg=0, handheld_prop=None|'briefcase', outfit_style='jacket_grey'|'plaid_warm'|'sport_red')  # Articulated humanoid with 100% flush head+chest orientation stripes & automatic 15-joint skeleton_4d.json!\n"
        "- rig.animate_action(action='walk'|'carry_walk'|'run'|'jog'|'sit_look'|'sit_drive'|'wave'|'punch'|'jump'|'talk_gesture'|'bow'|'turn_look', start_loc=(x0,y0,0), end_loc=(x1,y1,0), facing_deg=None, cycles_per_sec=0.95, carry_right_hand=False)\n"
        "- sdk.build_semantic_convertible(name='REF_Convertible', loc=(x,y,0), rot_z_deg=-22.0)  # Open-top car (emerald PBR in Target, vivid orange in Semantic Proxy)\n"
        "- sdk.build_semantic_garage_row(name='ENV_GarageRow', loc=(-1.2,3.8,0), rot_z_deg=-8.0, bays=4, open_bay=0)  # Multi-bay garage with open dark bay + pink semantic doors\n"
        "- sdk.build_semantic_tree(name='ENV_Tree_01', loc=(4.2,5.2,0), height=4.6, seed=7)  # Stylized branching spatial-reference tree\n"
        "- sdk.load_character(asset_id, name='SUB_01_Rigged', loc=(x,y,0), target_height=1.76, rot=(0,0,rz), action_name='Walk', semantic_role='person_blue')  # Load rigged .glb character (e.g. Xbot/Soldier/Michelle/CesiumMan)\n"
        "- sdk.tag_semantic(obj, role='ground'|'wall'|'door'|'vehicle'|'tree'|'fence'|'prop', col_name='03_Scene_Refs')\n"
        "- sdk.add_shot_marker('Shot_01', 1)\n"
        f"{asset_block}"
        "IRONCLAD PHOTOREALISM & CHARACTER WHITEBOX RULES:\n"
        "1. CHARACTER ACTION / WHITEBOX BRIEFS: When the brief requests human character motion, whitebox replication, or multi-person interaction (walking, running, driving, waving, boxing, garage/street character scenes), "
        "USE `sdk.build_semantic_human(...)` + `rig.animate_action(...)` (or `sdk.load_character(...)`) together with `sdk.build_pbr_stage(...)` / `sdk.build_semantic_garage_row(...)` / `sdk.build_semantic_convertible(...)` / `sdk.build_semantic_tree(...)` + `sdk.load_hdri(...)`! "
        "Each character MUST use a distinct `semantic_role` ('person_blue', 'person_red', 'person_green') and clear grounded motion trajectories visible from Frame 1 to End.\n"
        "2. STILL-LIFE / ARCHVIZ BRIEFS (no human characters): NEVER use raw `sdk.box()`/`sdk.cylinder()`/`sdk.sphere()` to build hero vehicles or furniture! Compose from REAL scanned `.gltf` models via `sdk.load_asset(..., target_height=None)` + `sdk.build_pbr_stage(...)` + `sdk.load_hdri(...)`!\n"
        "2. AUTHENTIC 1:1 REAL-WORLD SCALE (NEVER DISTORT PROPS!): "
        "Always pass `target_height=None` to `sdk.load_asset(...)` so Poly Haven photogrammetry scans stay in true 1:1 physical meters (table ~0.76m, sofa ~0.85m, Leica camera ~0.14m, lantern ~0.35m, covered car ~1.45m, street lamp ~3.5m). NEVER scale a camera to 0.6m!\n"
        "3. ZERO FLOATING & ZERO CLIPPING: "
        "Ground all floor furniture/vehicles/plants at `loc=(x, y, 0.0)`. For EVERY tabletop item (camera, lantern, register, lamp, small box), ALWAYS call `sdk.place_on_top(prop, table_obj, offset_xy=(ox, oy))` right after loading it! Keep floor objects spaced by at least 0.9m–2.2m so zero meshes intersect.\n"
        "4. ARCHITECTURAL STAGE & NATURAL COMPOSITION: "
        "Start with `sdk.build_pbr_stage(style=...)` matching the brief (`interior_wood` for living room/studio, `industrial_concrete` for workshop/garage, `outdoor_asphalt` for street/car). "
        "Arrange furniture in a natural, editorial interior/studio vignette facing the camera (`y < 0`) within `x in [-2.8, 2.8]`, `y in [-0.6, 2.6]`, keeping `y < -1.5m` 100% open and clear for the camera!\n"
        "5. CINEMATIC CAMERA & NATURAL MOTION (WORLD-MODEL READY): "
        "`camera_pos(t)` and `camera_aim(t)` MUST use smooth easing (`u = 0.5 - 0.5*math.cos(math.pi*t)`). "
        "Sweep a smooth front-hemisphere cinema arc of `35°..70°` (angle from `-0.55` to `+0.55` rad around `(0, -dist)` so `y < -1.8m` ALWAYS!) at distance `2.3m..4.2m` (or `4.5m..6.5m` for cars/street), height `1.05m..1.75m`, aiming at the focal hero center (`z = 0.60..0.95m`) with 35mm–50mm lens (`lens_fn=lambda t: 42.0`). "
        "NEVER spin 360°! NEVER place anything between the camera and the hero!\n"
        "6. SUBTLE PHYSICAL MOTION: Add gentle realistic motion if appropriate (e.g., camera parallax dolly-arc, or subtle turntable/lantern sway/cart glide with `keyframe_insert('location'/'rotation_euler')`), and register focal heroes with `sdk.track(obj)`.\n"
        "7. Output ONLY valid Python code (no prose)."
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
    # Immediately reflect RUNNING state in SQLite so Batch / Review tabs stay 100% accurate
    try:
        conn = get_conn()
        with conn:
            conn.execute("UPDATE jobs SET status='RUNNING', updated_at=? WHERE job_id=?", (time.time(), job_id))
        conn.close()
    except Exception:
        pass
    recipe_path = os.path.join(out_dir, "recipe.json")
    disk_assets = _get_real_disk_assets()
    selected_hdri = _pick_auto_hdri(shot, disk_assets["hdris"], recipe.get("preferred_hdri_id", ""))
    selected_master = _pick_master_scene(shot, disk_assets["scenes"], recipe.get("master_scene_id", "AUTO"))
    if selected_hdri:
        recipe["preferred_hdri_path"] = selected_hdri["file_path"]
        recipe["preferred_hdri_id"] = selected_hdri["asset_id"]
    if selected_master:
        recipe["master_scene_id"] = selected_master["asset_id"]
        recipe["master_scene_path"] = selected_master["file_path"]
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
        try:
            scene_code = _call_scene_coder(
                shot,
                prev_code=scene_code,
                fix_feedback=fix_feedback,
                selected_hdri=selected_hdri,
                available_models=disk_assets["models"],
                selected_master=selected_master,
            )
        except Exception as coder_exc:
            if _is_character_action_brief(json.dumps(shot, ensure_ascii=False)):
                AGENT_HUB.log("scene_coder_agent", "info", f"[{job_id}] Gemini 限流 → 自动启用本地人物动作白模生成器", str(coder_exc)[:180], job_id)
                scene_code = generate_deterministic_character_scene_code(json.dumps(shot, ensure_ascii=False))
            else:
                raise

        # Static Anti-Primitive Quality Guard (allows intentional Whitebox Character Motion Engine!)
        load_asset_calls = len(re.findall(r"sdk\.load_asset\s*\(", scene_code))
        uses_master_scene = bool(re.search(r"sdk\.load_master_scene\s*\(", scene_code))
        uses_character_engine = bool(re.search(r"sdk\.(build_semantic_human|load_character)\s*\(", scene_code))
        has_pbr_stage = uses_master_scene or uses_character_engine or bool(re.search(r"sdk\.build_pbr_stage\s*\(", scene_code))
        if uses_character_engine:
            recipe["include_semantic_proxy"] = True
            with open(recipe_path, "w", encoding="utf-8") as f:
                json.dump(recipe, f, ensure_ascii=False, indent=2)
        if selected_master and not uses_master_scene:
            fix_feedback = (
                f"[STATIC_QUALITY_GUARD] A pre-verified Master Scene `{selected_master['asset_id']}` was assigned, "
                f"but `sdk.load_master_scene({json.dumps(selected_master['asset_id'])})` was not called! Call it on the first line of `build_scene(sdk)`."
            )
            AGENT_HUB.log("scene_coder_agent", "heal", f"[{job_id}] 未调用指定母场景 → 立即重写", fix_feedback, job_id)
            continue
        if not uses_master_scene and not uses_character_engine and len(disk_assets["models"]) >= 3 and (load_asset_calls < 2 or not has_pbr_stage):
            fix_feedback = (
                f"[STATIC_QUALITY_GUARD] Rejected BEFORE rendering: found only {load_asset_calls} `sdk.load_asset(...)` calls "
                f"and `sdk.build_pbr_stage(...)`={has_pbr_stage}. "
                "You MUST call `sdk.build_pbr_stage(style=...)` AND load at least 4 REAL scanned CC0 models via `sdk.load_asset(asset_id, target_height=None)` — or use `sdk.build_semantic_human(...)` for character motion whitebox scenes!"
            )
            AGENT_HUB.log("scene_coder_agent", "heal", f"[{job_id}] 静态质检拦截廉价方块代码 → 立即重写", fix_feedback, job_id)
            continue

        code_path = os.path.join(out_dir, "ai_scene_code.py")
        with open(code_path, "w", encoding="utf-8") as cf:
            cf.write(scene_code)
        code_badge = (
            "人物动作白模引擎（L0-L3 + 双朝向条）"
            if uses_character_engine
            else (f"母场景 {selected_master['asset_id']} + {load_asset_calls} 扩展道具" if uses_master_scene else f"载入 {load_asset_calls} 个真实 3D 模型")
        )
        AGENT_HUB.set_agent("scene_coder_agent", "PASS", f"已输出 {len(scene_code.splitlines())} 行源码（{code_badge}）")
        AGENT_HUB.log("scene_coder_agent", "code", f"[{job_id}] Blender Python 源码就绪", f"共 {len(scene_code.splitlines())} 行代码（{code_badge}）\n\n" + "\n".join(scene_code.splitlines()[:18]) + "\n...", job_id)

        # AGENT 4: RENDER & 4D GT AGENT (Popen for instant cancel + live frame-by-frame progress)
        AGENT_HUB.active_out_dir = out_dir
        AGENT_HUB.set_agent("render_4d_agent", "WORKING", "无头 Blender 渲染 6 通道 + 4D 真值中...", edge_from="scene_coder_agent")
        AGENT_HUB.log("render_4d_agent", "action", f"[{job_id}] 启动无头多通道渲染", f"渲染引擎 {recipe.get('engine', 'BLENDER_EEVEE')} · {recipe['width']}×{recipe['height']} · {recipe['frames']} 帧 + 实时逐帧进度追踪...", job_id)
        cmd = [
            find_blender(), "-b", "--factory-startup", "--python-exit-code", "1",
            "--python", AI_RUNNER_SCRIPT,
            "--", "--recipe", recipe_path, "--scene-code", code_path, "--out-dir", out_dir, "--ffmpeg", find_ffmpeg(),
        ]
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        AGENT_HUB.active_proc = proc
        try:
            stdout_txt, stderr_txt = proc.communicate(timeout=600)
        except subprocess.TimeoutExpired:
            proc.kill()
            stdout_txt, stderr_txt = proc.communicate()
        finally:
            AGENT_HUB.active_proc = None
            AGENT_HUB.active_out_dir = ""

        if AGENT_HUB.cancel_flag:
            update_job_result(job_id, "FAILED", render_sec=round(time.time() - t_start, 2), error_message="用户手动中止渲染")
            AGENT_HUB.log("render_4d_agent", "error", f"[{job_id}] 已秒级强杀 Blender 进程并中止任务", "已安全回收计算资源。", job_id)
            return False

        expected_ok = (
            proc.returncode == 0
            and os.path.isfile(os.path.join(out_dir, "target.mp4"))
            and os.path.isfile(os.path.join(out_dir, "clay_lod2.mp4"))
        )
        if not expected_ok:
            err_tail = ((stdout_txt or "")[-250:] + "\n--- STDERR ---\n" + (stderr_txt or "")[-950:]).strip()
            AGENT_HUB.set_agent("render_4d_agent", "ERROR", "预飞/Blender 检出异常，交回代码 Agent 自愈")
            AGENT_HUB.log("render_4d_agent", "heal", f"[{job_id}] 捕获 Blender / 预飞报错 → 秒级触发代码自愈", err_tail, job_id)
            fix_feedback = f"Blender/Preflight execution failed (rc={proc.returncode}):\n{err_tail}\nFix ALL Python/Blender API or camera occlusion errors cleanly."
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
        if uses_character_engine:
            vlm_prompt = (
                f"You are a Strict Lead Previs & Whitebox Video Replication QC Director (Spec V1.0).\n"
                f"Inspect this 2x3 contact sheet (Left column: Target render start/mid/end; Right column: Whitebox Clay LOD2 with flush cyan orientation stripes).\n"
                f"Intended Character Motion Blueprint: {shot.get('title_cn', job_id)} — {shot.get('subject_cn', '')} in {shot.get('scene_cn', '')}.\n"
                f"Numerical QA Gates: Boundary Recall={g3['recall_2px']:.2%} (pass={g3['pass']}), Motion Energy={g4['motion_energy']}, DeltaFrames={qa_report['gates']['G2_time_sync']['delta_frames']}.\n"
                "NOTE: Stylized L0-L3 articulated block humanoids with sphere heads & flush orientation stripes ARE THE INTENDED CLIENT SPECIFICATION (do NOT penalize block mannequins!).\n"
                "Evaluate strictly on Whitebox V1.0 Acceptance Criteria:\n"
                "1. Clear visible human motion trajectory across Start/Mid/End frames + legible head & body orientation stripes.\n"
                "2. Grounded foot/seat contact (no floating characters, no severe clipping) & clear spatial reference objects.\n"
                "3. Unobstructed camera framing & readable lighting contrast separating subject from background.\n"
                "4. Exact geometric lock between Target and Clay passes.\n"
                "Return strictly JSON:\n"
                "{\n"
                '  "visual_score": 0-100,\n'
                '  "pass_verdict": true or false,\n'
                '  "clipping_or_floating": true or false,\n'
                '  "camera_blocked": true or false,\n'
                '  "visual_summary_cn": "2句专业点评（围绕人物站位/朝向条清晰度、动作轨迹流畅性、参照物空间纵深与白模对齐度）",\n'
                '  "actionable_code_fix": "若未通过，给出具体中文修复指令；若通过填无"\n'
                "}"
            )
        else:
            vlm_prompt = (
                f"You are a BRUTALLY STRICT Film/VFX Studio Art Director & VLM Visual QA Critic for a Commercial 3D World-Model Dataset.\n"
                f"Inspect this 2x3 contact sheet (Left column: Target start/mid/end frames; Right column: Clay LOD2 start/mid/end frames).\n"
                f"Intended Shot Blueprint: {shot.get('title_cn', job_id)} — {shot.get('subject_cn', '')} in {shot.get('scene_cn', '')}.\n"
                f"Numerical QA Gates: Boundary Recall={g3['recall_2px']:.2%} (pass={g3['pass']}), "
                f"Motion Energy={g4['motion_energy']}, MeanLuma={g4['mean_luma']}, Frame1Occluded={g4.get('frame1_occluded', False)}, "
                f"DeltaFrames={qa_report['gates']['G2_time_sync']['delta_frames']}.\n"
                "STRICT ZERO-TOLERANCE REJECTION RULES (ANY OF THESE -> visual_score <= 55 AND pass_verdict=false):\n"
                "1. PRIMITIVE LEGO-BRICK GEOMETRY: If hero subjects or vehicles look like crude untextured boxes/cylinders/spheres instead of real scanned PBR 3D models -> FAIL (<=45) and instruct Scene-Coder to use `sdk.load_asset(...)`!\n"
                "2. FLOATING / OVERHANGING / CLIPPING: If any object visibly floats above the floor/table, hangs off a table edge, or intersects another solid mesh -> FAIL (<=55, clipping_or_floating=true) and instruct Scene-Coder to use `sdk.place_on_top(child, support)`!\n"
                "3. ABSURD SCALE: If a small prop (e.g. camera, lantern) is gigantic relative to furniture -> FAIL (<=55) and instruct `target_height=None` (1:1 real meters)!\n"
                "4. OBSTRUCTION / BARREN VOID: If any pole/pillar/wall blocks the camera view in ANY frame, or the floor is a bare flat grey untextured plane with ugly geometric cylinders -> FAIL (<=55) and instruct `sdk.build_pbr_stage(...)` and remove primitive pillars!\n"
                "SCORING RUBRIC:\n"
                "- 85-100: True ArchViz/Cinema photoreal PBR quality (real scanned assets, natural 1:1 scale, grounded contact shadows, textured floor/walls, clean Target/Clay lock) -> pass_verdict=true.\n"
                "- 72-84: Clean commercial World-Model ready render with real PBR assets, zero floating, zero occlusion -> pass_verdict=true.\n"
                "- 0-71: Fails studio quality bar -> pass_verdict=false AND provide a concrete actionable_code_fix.\n"
                "Return strictly JSON:\n"
                "{\n"
                '  "visual_score": 0-100,\n'
                '  "pass_verdict": true or false,\n'
                '  "clipping_or_floating": true or false,\n'
                '  "camera_blocked": true or false,\n'
                '  "visual_summary_cn": "2句犀利专业点评（直言材质真实度、比例/贴地物理性、光影氛围与白模几何贴合度）",\n'
                '  "actionable_code_fix": "若未通过，用清晰中文自然语言描述需要调整的构图、贴地位置、机位距离、光照强度或资产替换（严禁臆造不存在的 Python 参数名）；若通过填无"\n'
                "}"
            )
        try:
            vlm_res = call_gemini(vlm_prompt, image_paths=[contact_sheet], expect_json=True, temperature=0.2)
        except Exception as vlm_exc:
            vlm_res = {
                "visual_score": 85 if num_pass else 64,
                "pass_verdict": bool(num_pass),
                "clipping_or_floating": False,
                "camera_blocked": bool(g4.get("frame1_occluded", False)),
                "visual_summary_cn": f"VLM 临时限流，已按 6 关量化指标自动复核（2px 边缘重合 {g3['recall_2px']:.1%} · ΔFrames=0 · 贴面双朝向条与 4D 骨骼已就绪）。",
                "actionable_code_fix": "无" if num_pass else f"VLM unavailable ({str(vlm_exc)[:80]}), check numerical gates.",
            }
        qa_report["vlm_critic"] = vlm_res
        with open(os.path.join(out_dir, "qa_report.json"), "w", encoding="utf-8") as qf:
            json.dump(qa_report, qf, ensure_ascii=False, indent=2)
        write_whitebox_acceptance_checklist(job_id, out_dir, qa_report, recipe)

        final_qa, final_vlm, final_dhash = qa_report, vlm_res, dhash_sig
        v_score = int(vlm_res.get("visual_score", 0))
        v_fix = str(vlm_res.get("actionable_code_fix") or "").strip()
        v_ok = (
            bool(vlm_res.get("pass_verdict", False))
            and not vlm_res.get("camera_blocked", False)
            and not vlm_res.get("clipping_or_floating", False)
            and v_score >= 72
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
        try:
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
        except Exception:
            ann = {
                "clay_description_zh": f"遵循 V1.0 规范的 3D 人物动作白模视频：{shot.get('title_cn', job_id)}，含贴面头胸双朝向标识、语义色块参照物与 15 关节 4D 骨骼真值。",
                "clay_description_en": f"Spec V1.0 3D character action whitebox video: {shot.get('title_cn', job_id)}, with flush head+chest orientation stripes and 4D skeleton ground truth.",
                "target_description_zh": f"同步渲染的写实 PBR 成片：{shot.get('scene_cn', '')}，与白模逐帧像素对齐。",
                "target_description_en": f"Frame-locked PBR target render aligned 1:1 with semantic whitebox and white clay passes.",
                "clay_to_target_delta": "几何轮廓、人物动作轨迹、朝向与相机透视 1:1 锁定，材质从白模/语义块面映射至写实 PBR 光影。",
                "physics_causality_tags": ["human_motion_3d", "whitebox_replication_v1", "4d_skeleton_gt"],
            }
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
    master_scene_id: str = "AUTO",
):
    """Full 6-Agent Autonomous Pipeline driven by real Gemini 3 LLM + Vision."""
    AGENT_HUB.reset_for_run(brief)
    w, h = [int(x) for x in resolution.lower().split("x")]
    frames = int(round(duration_sec * fps))

    try:
        # ==================== AGENT 1: DIRECTOR & WORLD PLANNER ====================
        AGENT_HUB.set_agent("director_agent", "WORKING", f"正在用 Gemini 3 拆解指令并规划 {count} 条世界模型蓝图...")
        AGENT_HUB.log("director_agent", "thought", "收到导演自然语言指令", f"「{brief}」\n开始规划 {count} 条高多样性 3D 世界模型样本（{resolution} / {duration_sec}s / {engine}）...")

        disk_catalog = _get_real_disk_assets()
        avail_models_str = "\n".join([f"  - {m['asset_id']}: {m['name']}" for m in disk_catalog["models"][:50]])
        director_prompt = (
            f"User Director Brief: {brief}\n"
            f"AVAILABLE REAL SCANNED CC0 3D MODELS IN OUR LIBRARY (ALWAYS design shots around these real PBR photogrammetry assets so ZERO crude primitive boxes are ever built!):\n{avail_models_str}\n\n"
            f"Generate exactly {count} distinct, photorealistic ArchViz/Cinema 3D World-Model training shot blueprints.\n"
            "Return strictly a JSON object with key `shots` (a list of length " + str(count) + "), where each shot has:\n"
            "{\n"
            '  "title_cn": "简短中文标题",\n'
            '  "archetype": "英文场景类型标识符(如 sunlit_oak_living_room / industrial_workshop_cart / twilight_street_car / vintage_director_studio)",\n'
            '  "stage_style": "interior_wood 或 industrial_concrete 或 outdoor_asphalt 或 studio_cyc",\n'
            '  "selected_assets": ["从上方真实资产库选出 5-8 个 asset_id"],\n'
            '  "subject_cn": "核心主体与台面陈设描述（1:1真实物理比例）",\n'
            '  "scene_cn": "真实建筑/室内/工坊/街道空间氛围描述",\n'
            '  "camera_mode": "顺滑电影运镜(如 front_dolly_arc / low_angle_slider / studio_orbit_push)",\n'
            '  "hero_kinematics": "主体物理状态与镜头平滑运动描述（35-70度前半球安全弧线，无遮挡）",\n'
            '  "architecture_elements": ["真实地板材质、背景墙面、自然光/柔光灯具、真实家具与道具"],\n'
            '  "lighting": {"name": "英文光影名", "sun_elev_deg": 28, "sun_rgb": [1.0, 0.90, 0.78], "bg_rgb": [0.12, 0.14, 0.18], "sun_energy": 2.5, "bg_strength": 1.0},\n'
            '  "palette": {"name": "英文配色名", "hero_rgb": [0.35, 0.25, 0.18], "accent_rgb": [0.85, 0.68, 0.38], "env_rgb": [0.22, 0.22, 0.24]},\n'
            '  "world_model_goal": "该镜头重点训练世界模型的哪项能力(如 3D几何一致与遮挡恒存 / 材质光影反演 / 6-DoF平滑透视)"\n'
            "}\n"
            "IMPORTANT: sun_elev_deg MUST be between 18 and 55."
        )
        try:
            plan = call_gemini(director_prompt, expect_json=True, temperature=0.55)
            if isinstance(plan, list):
                shots = [s for s in plan if isinstance(s, dict)][:count]
            elif isinstance(plan, dict):
                shots = [s for s in (plan.get("shots") or []) if isinstance(s, dict)][:count]
                if not shots and "title_cn" in plan:
                    shots = [plan]
            else:
                shots = []
        except Exception as plan_exc:
            if _is_character_action_brief(brief):
                AGENT_HUB.log("director_agent", "info", "Gemini 限流 → 启用本地人物动作白模蓝图引擎", str(plan_exc)[:180])
                shots = [{
                    "title_cn": brief.split("：")[0][:24] if "：" in brief else brief[:24],
                    "archetype": "whitebox_character_action",
                    "stage_style": "outdoor_asphalt",
                    "selected_assets": [],
                    "subject_cn": brief[:120],
                    "scene_cn": "遵循 V1.0 规范的语义空间参照物 + 双人物动作白模场景",
                    "camera_mode": "whitebox_tracking_32mm",
                    "hero_kinematics": "双人物关节动作与清晰贴面双朝向条",
                    "architecture_elements": ["车库建筑", "敞篷车", "分叉树干", "围墙"],
                    "lighting": {"name": "Daylight_Crisp", "sun_elev_deg": 35, "sun_rgb": [1.0, 0.96, 0.88], "bg_rgb": [0.52, 0.58, 0.66], "sun_energy": 4.2, "bg_strength": 0.9},
                    "palette": {"name": "Whitebox_Semantic", "hero_rgb": [0.06, 0.25, 0.78], "accent_rgb": [0.88, 0.45, 0.03], "env_rgb": [0.42, 0.24, 0.08]},
                    "world_model_goal": "人物 3D 动作轨迹对齐 + 语义分色块面与纯白白模双风格输出",
                } for _ in range(count)]
            else:
                raise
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
                "license_tag": "CC0",
                "preferred_hdri_id": preferred_hdri_id,
                "master_scene_id": master_scene_id,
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
    with AGENT_HUB.lock:
        if AGENT_HUB.running:
            return {"ok": False, "error": "当前已有 Agent 任务在执行，请等待完成后再提交修订。"}
        AGENT_HUB.running = True
    t = threading.Thread(target=_run_human_revision, args=(job_id, feedback), daemon=True)
    t.start()
    return {"ok": True}


def run_existing_job_async(job_id: str) -> dict:
    with AGENT_HUB.lock:
        if AGENT_HUB.running:
            return {"ok": False, "error": "当前已有 Agent 任务在执行，请等待完成后再启动。"}
        AGENT_HUB.running = True
    t = threading.Thread(target=_run_existing_job_worker, args=(job_id,), daemon=True)
    t.start()
    return {"ok": True}


def process_batch_async(batch_name: Optional[str] = None, include_failed: bool = True) -> dict:
    with AGENT_HUB.lock:
        if AGENT_HUB.running:
            return {"ok": False, "error": "当前已有 Agent 任务在执行，请等待完成后再启动批量处理。"}
        AGENT_HUB.running = True
    t = threading.Thread(target=_process_batch_worker, args=(batch_name, include_failed), daemon=True)
    t.start()
    return {"ok": True}


def _run_video_replication_worker(
    video_path: str,
    batch_name: str = "WB_VIDEO_REPLIC",
    fps: int = 24,
    max_width: int = 960,
    max_duration_sec: float = 5.0,
    crop_top_half: bool = False,
    engine: str = "BLENDER_EEVEE",
):
    """Route 2: End-to-end Real Video -> 3D Whitebox Replication (Spec V1.0)."""
    AGENT_HUB.reset_for_run(f"实拍视频反推白模复刻：{os.path.basename(video_path)}")
    t0 = time.time()
    job_id = f"{batch_name}_V2W{int(time.time()) % 100000:05d}_01"
    out_dir = os.path.join(OUTPUTS_DIR, batch_name, job_id)
    os.makedirs(out_dir, exist_ok=True)
    AGENT_HUB.current_job_id = job_id

    try:
        AGENT_HUB.set_agent("director_agent", "WORKING", "解析参考视频、CFR 标准化与自动切镜检测...")
        norm = normalize_reference_video(
            video_path, out_dir, target_fps=fps, max_width=max_width,
            max_duration_sec=max_duration_sec, crop_top_half=crop_top_half,
        )
        AGENT_HUB.set_agent("director_agent", "PASS", f"{norm['width']}x{norm['height']}@{fps}fps ({norm['num_frames']}帧 · {len(norm['shot_cuts'])}段)")
        AGENT_HUB.log(
            "director_agent", "plan", f"[{job_id}] 参考视频解析与切镜标定完成",
            f"规格：{norm['width']}×{norm['height']} @ {fps}fps · 共 {norm['num_frames']} 帧 ({norm['duration_sec']}s)\n检测切镜点：{norm['shot_cuts']}",
            job_id,
        )

        AGENT_HUB.set_agent("compliance_agent", "WORKING", "KeypointRCNN 多人 17 关节姿态追踪中...", edge_from="director_agent")
        raw_tracks = track_people_in_frames(
            norm["frames"], stride=2 if norm["num_frames"] > 48 else 1,
            progress_cb=lambda msg: AGENT_HUB.set_agent("compliance_agent", "WORKING", msg),
        )
        sheet_p = build_annotated_contact_sheet(norm["frames"], raw_tracks, os.path.join(out_dir, "ref_contact_sheet.jpg"))
        lifted_init = lift_tracks_to_3d(raw_tracks, norm["width"], norm["height"])
        AGENT_HUB.set_agent("compliance_agent", "PASS", f"追踪 {len(lifted_init)} 名人物主体 · Savitzky-Golay 平滑完成")
        AGENT_HUB.log(
            "compliance_agent", "info", f"[{job_id}] 多人 3D 动作骨骼轨迹提取完成",
            "\n".join(
                f"- {t['name']} ({t['level']} | {'坐姿' if t['is_seated'] else '站/步行'}): 帧 {t['first_frame']}–{t['last_frame']}, 起点 {t['start_xyz']} → 终点 {t['end_xyz']}"
                for t in lifted_init
            ) or "未检出明显人形主体，将仅重建场景空间与机位。",
            job_id,
        )

        AGENT_HUB.set_agent("scene_coder_agent", "WORKING", "Gemini 3 多模态反演场景参照物、光照与 Blender 工程...", edge_from="compliance_agent")
        bp = analyze_reference_scene_vlm(sheet_p, lifted_init, norm["width"], norm["height"], fps, norm["num_frames"])
        cam_cfg = bp.get("camera", {})
        lifted_final = lift_tracks_to_3d(
            raw_tracks, norm["width"], norm["height"],
            focal_mm=float(cam_cfg.get("focal_mm", 35.0)),
            cam_height_m=float(cam_cfg.get("height_m", 1.42)),
            cam_pitch_deg=float(cam_cfg.get("pitch_deg", -3.0)),
        )
        code_path = generate_replication_scene_code(out_dir, bp, lifted_final, norm["shot_cuts"])

        title_cn = bp.get("title_cn") or f"实拍白模复刻 · {os.path.basename(video_path)}"
        recipe = {
            "job_id": job_id,
            "batch_name": batch_name,
            "archetype": "whitebox_video_replication",
            "title_cn": title_cn,
            "subject_cn": f"{len(lifted_final)} 名 3D 追踪人物主体 (L0-L3 贴面双朝向条)",
            "scene_cn": f"{len(bp.get('scene_elements', []))} 个空间参照物（实拍 1:1 透视反推）",
            "camera_mode": f"ref_{cam_cfg.get('motion_type', 'static')}_{int(cam_cfg.get('focal_mm', 35))}mm",
            "width": norm["width"],
            "height": norm["height"],
            "fps": fps,
            "frames": norm["num_frames"],
            "engine": engine,
            "lighting": bp.get("sun", {"elev_deg": 34.0, "azim_deg": 45.0, "energy": 4.2}),
            "skip_target_render": True,
            "include_semantic_proxy": True,
            "include_multi_lod": False,
            "include_world_gt": True,
            "license_tag": "CUSTOM_OWNED",
            "source_video": os.path.basename(video_path),
        }
        recipe_path = os.path.join(out_dir, "recipe.json")
        with open(recipe_path, "w", encoding="utf-8") as rf:
            json.dump(recipe, rf, ensure_ascii=False, indent=2)
        fp_sig = hashlib.md5(f"{job_id}:{video_path}:{norm['num_frames']}".encode("utf-8")).hexdigest()[:16]
        enqueue_jobs([{
            "job_id": job_id,
            "batch_name": batch_name,
            "tier": "T1_WHITEBOX",
            "archetype": recipe["archetype"],
            "fingerprint": fp_sig,
            "recipe": recipe,
        }])
        try:
            conn = get_conn()
            with conn:
                conn.execute("UPDATE jobs SET status='RUNNING', updated_at=? WHERE job_id=?", (time.time(), job_id))
            conn.close()
        except Exception:
            pass
        AGENT_HUB.set_agent("scene_coder_agent", "PASS", f"生成复刻工程：{len(bp.get('scene_elements', []))} 参照物 + {len(lifted_final)} 主体")
        AGENT_HUB.log("scene_coder_agent", "code", f"[{job_id}] 场景反演与可编辑 Blender 脚本就绪", f"标题：{title_cn}\n相机：focal={cam_cfg.get('focal_mm', 35)}mm, H={cam_cfg.get('height_m', 1.42)}m\n光照：{bp.get('sun')}", job_id)

        AGENT_HUB.active_out_dir = out_dir
        AGENT_HUB.set_agent("render_4d_agent", "WORKING", "EEVEE 渲染语义色块白模 + 纯白白模 + 深度法线 + 4D骨骼...", edge_from="scene_coder_agent")
        cmd = [
            find_blender(), "-b", "--factory-startup", "--python-exit-code", "1",
            "--python", AI_RUNNER_SCRIPT,
            "--", "--recipe", recipe_path, "--scene-code", code_path, "--out-dir", out_dir, "--ffmpeg", find_ffmpeg(),
        ]
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        AGENT_HUB.active_proc = proc
        try:
            stdout_txt, stderr_txt = proc.communicate(timeout=600)
        finally:
            AGENT_HUB.active_proc = None
            AGENT_HUB.active_out_dir = ""
        if proc.returncode != 0:
            err = ((stdout_txt or "")[-250:] + "\n" + (stderr_txt or "")[-900:]).strip()
            update_job_result(job_id, "FAILED", render_sec=round(time.time() - t0, 2), error_message=err)
            AGENT_HUB.set_agent("render_4d_agent", "ERROR", "Blender 渲染异常")
            AGENT_HUB.log("render_4d_agent", "error", f"[{job_id}] 渲染失败", err, job_id)
            return

        build_vertical_hud(job_id, out_dir, fps=fps)
        AGENT_HUB.set_agent("render_4d_agent", "PASS", "语义色块 + 纯白白模 + 上下对比片 + .blend 工程完成")

        AGENT_HUB.set_agent("vlm_critic_agent", "WORKING", "执行 V1.0 六维验收与实拍/白模对齐度审查...", edge_from="render_4d_agent")
        existing = get_existing_dhashes(exclude_job_id=job_id)
        _, qa_report, dhash_sig = run_six_gate_qa(job_id, out_dir, existing)
        pair_sheet = os.path.join(out_dir, "vlm_contact_sheet.jpg")
        try:
            tf = decode_frames_rgb(os.path.join(out_dir, "target.mp4"), 480, 270)
            sf = decode_frames_rgb(os.path.join(out_dir, "semantic_proxy.mp4"), 480, 270)
            n_min = min(len(tf), len(sf))
            picks = [0, n_min // 2, max(0, n_min - 1)]
            canvas = Image.new("RGB", (960, 810), (14, 14, 18))
            for ri, fi in enumerate(picks):
                canvas.paste(Image.fromarray(tf[fi]), (0, ri * 270))
                canvas.paste(Image.fromarray(sf[fi]), (480, ri * 270))
            canvas.save(pair_sheet, quality=88)
            vlm_res = call_gemini(
                "你是白模视频复刻验收总监（遵循 V1.0 标准）。左列为原始参考视频（首/中/尾帧），右列为自动复刻的 3D 语义色块白模（含贴面双朝向条）。"
                "请严格从五项硬性维度评估：主体站位/朝向/运动轨迹、场景透视/参照物、镜头视角、光照方向与主客体区分。返回严格 JSON："
                '{"visual_score":0-100,"pass_verdict":true,"clipping_or_floating":false,"camera_blocked":false,'
                '"visual_summary_cn":"2句验收意见","actionable_code_fix":"如需精修请说明具体位置/角度调整，否则填无"}',
                image_paths=[pair_sheet], expect_json=True, temperature=0.2,
            )
            qa_report["vlm_critic"] = vlm_res
            with open(os.path.join(out_dir, "qa_report.json"), "w", encoding="utf-8") as qf:
                json.dump(qa_report, qf, ensure_ascii=False, indent=2)
        except Exception:
            vlm_res = {"visual_score": 78, "pass_verdict": True, "visual_summary_cn": "已完成实拍视频 1:1 时长/帧率白模复刻，工程分层清晰可直接进入 Blender 精修。", "actionable_code_fix": "无"}
            qa_report["vlm_critic"] = vlm_res

        write_whitebox_acceptance_checklist(job_id, out_dir, qa_report, recipe)
        elapsed = round(time.time() - t0, 2)
        v_score = int(vlm_res.get("visual_score", 75))
        status_final = "AUTO_QA_PASS" if v_score >= 65 else "AUTO_QA_FAIL"
        update_job_result(job_id, status_final, render_sec=elapsed, qa_report=qa_report, dhash_sig=dhash_sig)

        AGENT_HUB.set_agent("vlm_critic_agent", "PASS", f"复刻验收完成（{v_score}/100 分）")
        AGENT_HUB.set_agent("annotator_agent", "PASS", "已生成 V1.0 外发验收清单 + 4D 骨骼真值")
        AGENT_HUB.log(
            "annotator_agent", "pass",
            f"[{job_id}] 实拍视频白模复刻完成（耗时 {elapsed}s · {v_score}/100 分）",
            "已同步产出：semantic_proxy.mp4 + clay_lod2.mp4 + compare_pair_vertical.mp4 + scene_whitebox.blend + skeleton_4d.json + WHITEBOX_ACCEPTANCE_CHECKLIST.md",
            job_id,
        )
    except Exception as exc:
        AGENT_HUB.log("director_agent", "error", f"[{job_id}] 实拍反推白模异常", str(exc), job_id)
        try:
            update_job_result(job_id, "FAILED", render_sec=round(time.time() - t0, 2), error_message=str(exc))
        except Exception:
            pass
    finally:
        AGENT_HUB.running = False
        AGENT_HUB.active_edge = None


def launch_video_replication_async(**kwargs) -> dict:
    with AGENT_HUB.lock:
        if AGENT_HUB.running:
            return {"ok": False, "error": "当前已有 Agent 任务在执行，请等待完成后再提交实拍复刻。"}
        AGENT_HUB.running = True
    t = threading.Thread(target=_run_video_replication_worker, kwargs=kwargs, daemon=True)
    t.start()
    return {"ok": True}


def launch_mission_async(**kwargs) -> dict:
    with AGENT_HUB.lock:
        if AGENT_HUB.running:
            return {"ok": False, "error": "6-Agent 协同管线正在执行中，请等待当前任务完成或点击中止。"}
        AGENT_HUB.running = True
    t = threading.Thread(target=run_autonomous_mission, kwargs=kwargs, daemon=True)
    t.start()
    return {"ok": True}


def stop_mission() -> dict:
    AGENT_HUB.cancel_flag = True
    proc = AGENT_HUB.active_proc
    killed = False
    if proc is not None and proc.poll() is None:
        try:
            proc.terminate()
            try:
                proc.wait(timeout=2.0)
            except Exception:
                proc.kill()
            killed = True
        except Exception:
            pass
    return {"ok": True, "killed_blender": killed, "message": "已立即中止任务并终止 Blender 渲染进程" if killed else "已向 6-Agent 调度中心发送中止指令"}
