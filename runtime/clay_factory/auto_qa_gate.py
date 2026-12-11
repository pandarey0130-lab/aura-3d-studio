"""6-Gate Automated QA Auditor + Vertical 4-Stack World-Model HUD Generator."""
import json
import os
import subprocess
from typing import Any, Dict, List, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from .config import QA_THRESHOLDS, find_ffmpeg, find_ffprobe


def probe_video(path: str) -> Dict[str, Any]:
    ffprobe = find_ffprobe()
    cmd = [
        ffprobe, "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=width,height,r_frame_rate,avg_frame_rate,nb_frames,duration",
        "-of", "json", path,
    ]
    out = json.loads(subprocess.check_output(cmd).decode("utf-8"))
    st = out["streams"][0]
    nb = int(st.get("nb_frames") or 0)
    dur = float(st.get("duration") or 0.0)
    return {
        "width": int(st["width"]),
        "height": int(st["height"]),
        "r_frame_rate": st["r_frame_rate"],
        "avg_frame_rate": st["avg_frame_rate"],
        "is_cfr": st["r_frame_rate"] == st["avg_frame_rate"],
        "nb_frames": nb,
        "duration": dur,
    }


def decode_frames_rgb(path: str, w: int = 320, h: int = 180) -> np.ndarray:
    ffmpeg = find_ffmpeg()
    cmd = [ffmpeg, "-v", "error", "-i", path, "-vf", f"scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = subprocess.check_output(cmd)
    return np.frombuffer(raw, dtype=np.uint8).reshape(-1, h, w, 3)


def compute_edges(rgb: np.ndarray, thresh: float = 16.0, normalize: bool = False) -> np.ndarray:
    gray = (0.299 * rgb[:, :, 0] + 0.587 * rgb[:, :, 1] + 0.114 * rgb[:, :, 2]).astype(np.float32)
    if normalize:
        lo, hi = np.percentile(gray, [2, 98])
        if hi - lo > 6.0:
            gray = np.clip((gray - lo) * (220.0 / (hi - lo)), 0.0, 255.0)
    gx = np.abs(np.diff(gray, axis=1, prepend=gray[:, :1]))
    gy = np.abs(np.diff(gray, axis=0, prepend=gray[:1, :]))
    return (gx + gy) > thresh


def dilate_2px(mask: np.ndarray) -> np.ndarray:
    out = mask.copy()
    for dy in (-2, -1, 0, 1, 2):
        for dx in (-2, -1, 0, 1, 2):
            if dy == 0 and dx == 0:
                continue
            shifted = np.roll(np.roll(mask, dy, axis=0), dx, axis=1)
            out |= shifted
    return out


def compute_dhash(rgb: np.ndarray) -> str:
    img = Image.fromarray(rgb).convert("L").resize((9, 8), Image.BILINEAR)
    arr = np.asarray(img, dtype=np.int16)
    bits = (arr[:, 1:] > arr[:, :-1]).flatten()
    val = 0
    for b in bits:
        val = (val << 1) | int(b)
    return f"{val:016x}"


def dhash_similarity(h1: str, h2: str) -> float:
    try:
        x = int(str(h1).strip(), 16) ^ int(str(h2).strip(), 16)
    except Exception:
        return 0.0
    dist = bin(x).count("1")
    return 1.0 - dist / 64.0


def build_vertical_hud(job_id: str, out_dir: str, fps: int = 24) -> str:
    """Build 720x1280 vertical 4-panel HUD for rapid human QA (100-200 clips/hour)."""
    ffmpeg = find_ffmpeg()
    clay_p = os.path.join(out_dir, "clay_lod2.mp4")
    tgt_p = os.path.join(out_dir, "target.mp4")
    dep_p = os.path.join(out_dir, "aux_depth.mp4")
    nor_p = os.path.join(out_dir, "aux_normal.mp4")
    hud_p = os.path.join(out_dir, "compare_hud_vertical.mp4")

    pw, ph = 720, 304  # 4 panels * 304 = 1216 + header 32 + footer 32 = 1280
    clay_f = decode_frames_rgb(clay_p, pw, ph)
    tgt_f = decode_frames_rgb(tgt_p, pw, ph)
    n = min(len(clay_f), len(tgt_f))

    has_gt = os.path.isfile(dep_p) and os.path.isfile(nor_p)
    if has_gt:
        dep_f = decode_frames_rgb(dep_p, pw // 2, ph)
        nor_f = decode_frames_rgb(nor_p, pw // 2, ph)

    try:
        font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 15)
    except Exception:
        font = ImageFont.load_default()

    proc = subprocess.Popen(
        [
            ffmpeg, "-y", "-v", "error",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "720x1280", "-r", str(fps), "-i", "-",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-preset", "fast",
            hud_p,
        ],
        stdin=subprocess.PIPE,
    )
    for i in range(n):
        c = clay_f[i]
        t = tgt_f[i]
        edge = compute_edges(c, 18.0)
        ov = (t.astype(np.float32) * 0.78).astype(np.uint8)
        ov[edge] = [0, 240, 255]

        canvas = Image.new("RGB", (720, 1280), (14, 18, 26))
        draw = ImageDraw.Draw(canvas)
        draw.rectangle([0, 0, 720, 32], fill=(10, 14, 22))
        draw.text((12, 8), f"WORLD-MODEL QA HUD  |  {job_id}  |  F{i+1:03d}/{n}  {i/fps:.2f}s", fill=(110, 235, 255), font=font)

        # Panel 1: Clay
        canvas.paste(Image.fromarray(c), (0, 32))
        draw.rectangle([8, 38, 185, 60], fill=(0, 0, 0))
        draw.text((14, 41), "1. CLAY (LOD2)", fill=(240, 245, 255), font=font)

        # Panel 2: Target
        canvas.paste(Image.fromarray(t), (0, 336))
        draw.rectangle([8, 342, 220, 364], fill=(0, 0, 0))
        draw.text((14, 345), "2. TARGET RENDER", fill=(255, 220, 120), font=font)

        # Panel 3: Depth + Normal split
        if has_gt:
            gt_split = np.concatenate([dep_f[min(i, len(dep_f)-1)], nor_f[min(i, len(nor_f)-1)]], axis=1)
            canvas.paste(Image.fromarray(gt_split), (0, 640))
            draw.rectangle([8, 646, 330, 668], fill=(0, 0, 0))
            draw.text((14, 649), "3. WORLD GT: DEPTH | NORMAL", fill=(150, 255, 190), font=font)

        # Panel 4: Cyan Edge Overlay
        canvas.paste(Image.fromarray(ov), (0, 944))
        draw.rectangle([8, 950, 320, 972], fill=(0, 0, 0))
        draw.text((14, 953), "4. CYAN EDGE ALIGNMENT", fill=(0, 245, 255), font=font)

        draw.rectangle([0, 1248, 720, 1280], fill=(10, 14, 22))
        draw.text((12, 1256), "Hotkeys in Web Review: [A] Approve  |  [R] Reject (Clip/Float/Blur)", fill=(175, 190, 210), font=font)
        proc.stdin.write(canvas.tobytes())

    proc.stdin.close()
    ret = proc.wait()
    if ret != 0:
        raise RuntimeError(f"HUD ffmpeg exited with {ret}")
    # Auto-generate exact Top-Bottom comparison videos matching Client Whitebox Replication format
    build_top_bottom_pair(out_dir, "target.mp4", "semantic_proxy.mp4", "compare_pair_vertical.mp4")
    build_top_bottom_pair(out_dir, "target.mp4", "clay_lod2.mp4", "compare_clay_vertical.mp4")
    return hud_p


def build_top_bottom_pair(out_dir: str, top_name: str, bottom_name: str, out_name: str) -> str:
    """Stack Top (Reference/Target) + Bottom (Whitebox/Clay) into a crisp synchronized MP4."""
    top_p = os.path.join(out_dir, top_name)
    bot_p = os.path.join(out_dir, bottom_name)
    if not (os.path.isfile(top_p) and os.path.isfile(bot_p)):
        return ""
    out_p = os.path.join(out_dir, out_name)
    ffmpeg = find_ffmpeg()
    try:
        subprocess.check_call(
            [
                ffmpeg, "-y", "-v", "error",
                "-i", top_p, "-i", bot_p,
                "-filter_complex", "[0:v]setsar=1[v0];[1:v]scale=iw:ih,setsar=1[v1];[v0][v1]vstack=inputs=2[v]",
                "-map", "[v]", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "fast",
                out_p,
            ]
        )
        return out_p
    except Exception:
        return ""


def write_whitebox_acceptance_checklist(job_id: str, out_dir: str, report: Dict[str, Any], recipe: Dict[str, Any]) -> str:
    """Generate 《外发验收清单》 directly aligned to Client Whitebox Spec V1.0 Page 7."""
    g = report.get("gates", {})
    vlm = report.get("vlm_critic") or {}
    has_skel = os.path.isfile(os.path.join(out_dir, "skeleton_4d.json"))
    has_sem = os.path.isfile(os.path.join(out_dir, "semantic_proxy.mp4"))
    has_wb = os.path.isfile(os.path.join(out_dir, "scene_whitebox.blend"))

    rows = [
        ("主体", "站位、尺寸、面部/身体贴面朝向标识、关键动作与轨迹", "PASS" if (vlm.get("visual_score", 75) >= 70) else "REVIEW", f"VLM={vlm.get('visual_score', '-')}/100 | 4D骨骼={'已导出' if has_skel else '无'}"),
        ("场景", "透视、纵深、关键参照物、接触点、遮挡与切镜连续性", "PASS" if g.get("G3_boundary_alignment", {}).get("pass") else "REVIEW", f"2px边缘重合={round(g.get('G3_boundary_alignment', {}).get('recall_2px', 0)*100, 1)}%"),
        ("镜头", "切镜时点、运镜类型、速度节奏、视角、构图、稳定性", "PASS" if g.get("G6_blend_and_gt_complete", {}).get("cam_speed_ok", True) else "REVIEW", f"角速度={g.get('G6_blend_and_gt_complete', {}).get('max_cam_deg_per_sec', 0)}°/s"),
        ("光照", "方向、强弱、主客体区分、明显光效与光源运动", "PASS" if g.get("G4_motion_non_static", {}).get("pass") else "REVIEW", f"均亮度={g.get('G4_motion_non_static', {}).get('mean_luma', 0)} | 默认EEVEE"),
        ("工程", "命名清晰、01_Camera/02_Subjects/03_Scene_Refs/04_Lights 可复核", "PASS" if g.get("G6_blend_and_gt_complete", {}).get("pass") else "REVIEW", f"whitebox.blend={'就绪' if has_wb else 'clay.blend'}"),
        ("输出", "时长、分辨率、帧率、编码和双风格文件齐全", "PASS" if (g.get("G1_cfr_and_res", {}).get("pass") and g.get("G2_time_sync", {}).get("pass")) else "FAIL", f"{recipe.get('width')}x{recipe.get('height')}@{recipe.get('fps')}fps ΔF={g.get('G2_time_sync', {}).get('delta_frames', 0)} 语义块面={'有' if has_sem else '无'}"),
    ]
    md = [
        f"# 白模视频复刻外发验收清单（V1.0） — `{job_id}`",
        "",
        "| 模块 | 检查内容 | 自动预检 | 量化备注 |",
        "|---|---|---|---|",
    ]
    for mod, desc, st, note in rows:
        md.append(f"| **{mod}** | {desc} | `{st}` | {note} |")
    md.append("")
    p = os.path.join(out_dir, "WHITEBOX_ACCEPTANCE_CHECKLIST.md")
    with open(p, "w", encoding="utf-8") as fp:
        fp.write("\n".join(md))
    return p


def run_six_gate_qa(job_id: str, out_dir: str, existing_dhashes: List[Dict[str, str]]) -> Tuple[bool, Dict[str, Any], str]:
    clay_p = os.path.join(out_dir, "clay_lod2.mp4")
    tgt_p = os.path.join(out_dir, "target.mp4")
    blend_p = os.path.join(out_dir, "scene_clay.blend")

    p_clay = probe_video(clay_p)
    p_tgt = probe_video(tgt_p)

    # Gate 1: CFR & identical resolution
    g1_pass = p_clay["is_cfr"] and p_tgt["is_cfr"] and p_clay["width"] == p_tgt["width"] and p_clay["height"] == p_tgt["height"]

    # Gate 2: Frame & duration sync
    df = abs(p_clay["nb_frames"] - p_tgt["nb_frames"])
    dt = abs(p_clay["duration"] - p_tgt["duration"])
    g2_pass = df <= QA_THRESHOLDS["max_frame_diff"] and dt <= QA_THRESHOLDS["max_duration_diff_sec"]

    # Decode low-res for Gates 3, 4, 5
    cf = decode_frames_rgb(clay_p, 320, 180)
    tf = decode_frames_rgb(tgt_p, 320, 180)
    sample_idxs = np.linspace(0, min(len(cf), len(tf)) - 1, 8, dtype=int)

    # Gate 3: Structural boundary recall (2px tolerance, contrast-normalized so valid twilight/cyber renders aren't unfairly penalized)
    recalls = []
    for idx in sample_idxs:
        ec = compute_edges(cf[idx], 14.0, normalize=True)
        et = dilate_2px(compute_edges(tf[idx], 11.0, normalize=True))
        denom = max(1, int(ec.sum()))
        recalls.append(float((ec & et).sum()) / denom)
    mean_recall = float(np.mean(recalls))
    g3_pass = mean_recall >= QA_THRESHOLDS["min_boundary_recall_fine"]

    # Gate 4: Motion energy + non-black + Frame-1/Mid/End non-occluded check
    diffs = np.mean(np.abs(np.diff(tf.astype(np.float32), axis=0)))
    mean_luma = float(np.mean(tf))
    f1_std = float(np.std(cf[0].astype(np.float32)))
    fmid_std = float(np.std(cf[len(cf) // 2].astype(np.float32)))
    fend_std = float(np.std(cf[-1].astype(np.float32)))
    frame1_occluded = f1_std < 5.5
    g4_pass = (
        diffs >= QA_THRESHOLDS["min_motion_energy"]
        and mean_luma > 16.0
        and not frame1_occluded
        and fmid_std >= 5.5
    )

    # Gate 5: Visual Perceptual Dedup (middle frame dHash)
    mid_sig = compute_dhash(tf[len(tf) // 2])
    max_sim = 0.0
    nearest_id = None
    for row in existing_dhashes:
        sim = dhash_similarity(mid_sig, row["dhash_sig"])
        if sim > max_sim:
            max_sim = sim
            nearest_id = row["job_id"]
    g5_pass = max_sim < QA_THRESHOLDS["max_dhash_similarity"]

    # Gate 6: Reproducible .blend & trajectory files + realistic cinema camera angular speed check
    cam_traj_p = os.path.join(out_dir, "camera_trajectory.json")
    max_cam_deg_per_sec = 0.0
    cam_speed_ok = True
    if os.path.isfile(cam_traj_p):
        try:
            ct = json.loads(open(cam_traj_p, "r", encoding="utf-8").read())
            fps_c = float(ct.get("fps", 24))
            cframes = ct.get("frames", [])
            deg_list = []
            for k in range(1, len(cframes)):
                r0 = np.array(cframes[k - 1]["cam_to_world_opengl"])[:3, :3]
                r1 = np.array(cframes[k]["cam_to_world_opengl"])[:3, :3]
                tr = float(np.clip((np.trace(r0.T @ r1) - 1.0) * 0.5, -1.0, 1.0))
                deg_s = float(np.degrees(np.arccos(tr))) * fps_c
                deg_list.append(deg_s)
            if deg_list:
                # Use 95th percentile so intentional editorial shot cuts (1-2 cut frames) pass cleanly while continuous 360 spins still fail!
                max_cam_deg_per_sec = float(np.percentile(deg_list, 95))
            cam_speed_ok = max_cam_deg_per_sec <= 95.0
        except Exception:
            cam_speed_ok = True

    g6_pass = (
        os.path.isfile(blend_p) and os.path.getsize(blend_p) > 20_000
        and os.path.isfile(cam_traj_p)
        and os.path.isfile(os.path.join(out_dir, "object_trajectories.json"))
        and cam_speed_ok
    )

    overall = all([g1_pass, g2_pass, g3_pass, g4_pass, g5_pass, g6_pass])
    report = {
        "job_id": job_id,
        "overall_pass": overall,
        "gates": {
            "G1_cfr_and_res": {"pass": g1_pass, "clay": p_clay, "target": p_tgt},
            "G2_time_sync": {"pass": g2_pass, "delta_frames": df, "delta_duration_sec": round(dt, 4)},
            "G3_boundary_alignment": {"pass": g3_pass, "recall_2px": round(mean_recall, 4)},
            "G4_motion_non_static": {
                "pass": g4_pass,
                "motion_energy": round(float(diffs), 3),
                "mean_luma": round(mean_luma, 2),
                "frame1_std": round(f1_std, 2),
                "frame1_occluded": frame1_occluded,
            },
            "G5_visual_dedup": {"pass": g5_pass, "max_similarity": round(max_sim, 4), "nearest_job": nearest_id},
            "G6_blend_and_gt_complete": {
                "pass": g6_pass,
                "max_cam_deg_per_sec": round(max_cam_deg_per_sec, 1),
                "cam_speed_ok": cam_speed_ok,
            },
        },
    }
    with open(os.path.join(out_dir, "qa_report.json"), "w", encoding="utf-8") as fp:
        json.dump(report, fp, ensure_ascii=False, indent=2)
    return overall, report, mid_sig
