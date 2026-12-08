"""AURA Studio v1.3 — Route 2: Real Video -> 3D Whitebox Replication Reconstructor.

Pipeline compliant with 《白模视频复刻项目需求与验收标准 V1.0》:
  1. Probe & normalize input reference video -> CFR target.mp4 + automatic shot-cut detection.
  2. Multi-person 17-joint COCO pose detection (PyTorch KeypointRCNN ResNet50-FPN) +
     IoU/centroid multi-object tracking + Savitzky-Golay temporal smoothing (zero jitter).
  3. Pinhole metric 2D->3D skeletal lifting (torso-anchored depth so cropped legs stay smooth!)
     + standing/seated classification + facing yaw estimation.
  4. Gemini 3 Multimodal VLM Scene & Lighting Decomposition from annotated 2x2 contact sheet:
     extracts focal length, camera height/pitch, sun azimuth/elevation, handheld props, and
     essential spatial reference geometry (buildings, doors, vehicles, trees, fences, tables).
  5. Emits clean, human-editable Blender `ai_scene_code.py` -> renders dual-style outputs:
     `semantic_proxy.mp4` + `clay_lod2.mp4` + `compare_pair_vertical.mp4` +
     `compare_clay_vertical.mp4` + `scene_whitebox.blend` + `skeleton_4d.json` +
     `WHITEBOX_ACCEPTANCE_CHECKLIST.md`.
"""
import json
import math
import os
import subprocess
from typing import Any, Callable, Dict, List, Optional, Tuple

import numpy as np
from PIL import Image, ImageDraw
from scipy.signal import savgol_filter

from .config import find_ffmpeg, find_ffprobe
from .llm_client import call_gemini
from .net_utils import open_url


# COCO 17 keypoint indices
KP_NOSE = 0
KP_LEYE, KP_REYE = 1, 2
KP_LEAR, KP_REAR = 3, 4
KP_LSHOULDER, KP_RSHOULDER = 5, 6
KP_LELBOW, KP_RELBOW = 7, 8
KP_LWRIST, KP_RWRIST = 9, 10
KP_LHIP, KP_RHIP = 11, 12
KP_LKNEE, KP_RKNEE = 13, 14
KP_LANKLE, KP_RANKLE = 15, 16

SUBJECT_ROLE_CYCLE = [
    "person_blue",
    "person_red",
    "person_green",
    "person_purple",
    "person_yellow",
]

_CACHED_KP_MODEL = None
_CACHED_KP_DEVICE = None


def _get_keypoint_model():
    global _CACHED_KP_MODEL, _CACHED_KP_DEVICE
    if _CACHED_KP_MODEL is not None:
        return _CACHED_KP_MODEL, _CACHED_KP_DEVICE
    import urllib.request
    import torch
    import torchvision
    from torchvision.models.detection import KeypointRCNN_ResNet50_FPN_Weights

    weights = KeypointRCNN_ResNet50_FPN_Weights.DEFAULT
    # Pre-cache weights through hardened net_utils.open_url (macOS CA + live system proxy failover!)
    hub_dir = os.path.join(torch.hub.get_dir(), "checkpoints")
    os.makedirs(hub_dir, exist_ok=True)
    fname = os.path.basename(weights.url.split("?")[0])
    ckpt_path = os.path.join(hub_dir, fname)
    if not os.path.isfile(ckpt_path) or os.path.getsize(ckpt_path) < 10_000_000:
        tmp_p = ckpt_path + ".part"
        req = urllib.request.Request(weights.url, headers={"User-Agent": "AURA-Studio/1.3"})
        with open_url(req, timeout=180) as resp, open(tmp_p, "wb") as wf:
            while True:
                chunk = resp.read(1024 * 512)
                if not chunk:
                    break
                wf.write(chunk)
        os.replace(tmp_p, ckpt_path)

    device = "cuda" if torch.cuda.is_available() else "cpu"
    model = torchvision.models.detection.keypointrcnn_resnet50_fpn(weights=weights)
    model.eval().to(device)
    _CACHED_KP_MODEL = model
    _CACHED_KP_DEVICE = device
    return model, device


def normalize_reference_video(
    src_video: str,
    out_dir: str,
    target_fps: int = 24,
    max_width: int = 960,
    max_duration_sec: float = 6.0,
    crop_top_half: bool = False,
) -> Dict[str, Any]:
    """Normalize any input video into CFR `target.mp4`, decode RGB frames, and detect shot cuts."""
    os.makedirs(out_dir, exist_ok=True)
    ffprobe = find_ffprobe()
    ffmpeg = find_ffmpeg()

    probe = json.loads(
        subprocess.check_output(
            [
                ffprobe, "-v", "error", "-select_streams", "v:0",
                "-show_entries", "stream=width,height,r_frame_rate,nb_frames,duration",
                "-of", "json", src_video,
            ]
        ).decode("utf-8")
    )
    st = probe["streams"][0]
    src_w = int(st["width"])
    src_h = int(st["height"])
    src_dur = float(st.get("duration") or 3.0)
    use_dur = min(src_dur, float(max_duration_sec))

    eff_h = src_h // 2 if crop_top_half else src_h
    scale = min(1.0, float(max_width) / max(1, src_w))
    out_w = max(320, int(round(src_w * scale / 2.0) * 2))
    out_h = max(180, int(round(eff_h * scale / 2.0) * 2))

    vf_parts = []
    if crop_top_half:
        vf_parts.append("crop=iw:ih/2:0:0")
    vf_parts.append(f"scale={out_w}:{out_h}:flags=lanczos")
    vf_parts.append(f"fps={target_fps}")
    vf = ",".join(vf_parts)

    target_mp4 = os.path.join(out_dir, "target.mp4")
    subprocess.check_call(
        [
            ffmpeg, "-y", "-v", "error",
            "-i", src_video, "-t", f"{use_dur:.3f}",
            "-vf", vf,
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "fast",
            "-r", str(target_fps), "-an", target_mp4,
        ]
    )

    # Decode frames into numpy array (N, H, W, 3)
    raw = subprocess.check_output(
        [ffmpeg, "-v", "error", "-i", target_mp4, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    )
    frames = np.frombuffer(raw, dtype=np.uint8).reshape(-1, out_h, out_w, 3)
    n_frames = len(frames)

    # Detect shot cuts via normalized inter-frame L1 + color histogram jump
    shot_cuts = [1]
    if n_frames > 4:
        small = frames[:, ::8, ::8, :].astype(np.float32)
        diffs = np.mean(np.abs(np.diff(small, axis=0)), axis=(1, 2, 3))
        med = float(np.median(diffs)) + 1e-3
        for idx, d in enumerate(diffs):
            if d > max(28.0, med * 4.5) and (idx + 2 - shot_cuts[-1]) >= 8:
                shot_cuts.append(idx + 2)

    return {
        "target_mp4": target_mp4,
        "frames": frames,
        "width": out_w,
        "height": out_h,
        "fps": target_fps,
        "num_frames": n_frames,
        "duration_sec": round(n_frames / max(1, target_fps), 3),
        "shot_cuts": shot_cuts,
    }


def _box_iou(a: List[float], b: List[float]) -> float:
    x1, y1 = max(a[0], b[0]), max(a[1], b[1])
    x2, y2 = min(a[2], b[2]), min(a[3], b[3])
    inter = max(0.0, x2 - x1) * max(0.0, y2 - y1)
    area_a = max(1.0, (a[2] - a[0]) * (a[3] - a[1]))
    area_b = max(1.0, (b[2] - b[0]) * (b[3] - b[1]))
    return inter / (area_a + area_b - inter + 1e-6)


def track_people_in_frames(
    frames: np.ndarray,
    stride: int = 2,
    score_thresh: float = 0.72,
    progress_cb: Optional[Callable[[str], None]] = None,
) -> List[Dict[str, Any]]:
    """Run multi-person 17-joint KeypointRCNN tracking with temporal interpolation & Savitzky-Golay smoothing."""
    import torch

    model, device = _get_keypoint_model()
    n_frames, h, w, _ = frames.shape
    sample_indices = list(range(0, n_frames, max(1, stride)))
    if sample_indices[-1] != n_frames - 1:
        sample_indices.append(n_frames - 1)

    if progress_cb:
        progress_cb(f"在 {device.upper()} 上运行 KeypointRCNN 多人 17 关节姿态检测（采样 {len(sample_indices)}/{n_frames} 帧）...")

    # Step 1: Detect people per sampled frame
    per_frame_dets: Dict[int, List[dict]] = {}
    with torch.no_grad():
        for si in sample_indices:
            img_t = torch.from_numpy(frames[si].copy()).permute(2, 0, 1).float().div(255.0).to(device)
            out = model([img_t])[0]
            scores = out["scores"].cpu().numpy()
            boxes = out["boxes"].cpu().numpy()
            kps = out["keypoints"].cpu().numpy()  # (M, 17, 3) -> x, y, vis
            kp_scores = out["keypoints_scores"].cpu().numpy() if "keypoints_scores" in out else np.ones((len(scores), 17))
            dets = []
            for m in range(len(scores)):
                if float(scores[m]) < score_thresh:
                    continue
                bx = [float(v) for v in boxes[m]]
                bw, bh = bx[2] - bx[0], bx[3] - bx[1]
                if bh < h * 0.10 or bw < 14:
                    continue
                k_arr = kps[m].copy()
                # Normalize visibility confidence into [0,1]
                k_arr[:, 2] = 1.0 / (1.0 + np.exp(-kp_scores[m] * 0.5))
                dets.append({"score": float(scores[m]), "box": bx, "kps": k_arr})
            per_frame_dets[si] = dets

    # Step 2: Link detections across frames into persistent tracks
    tracks: List[dict] = []
    next_tid = 1
    for si in sample_indices:
        dets = per_frame_dets.get(si, [])
        used_dets = set()
        # Match existing active tracks by IoU + center proximity
        for tr in tracks:
            last_f = tr["last_frame"]
            if si - last_f > max(12, stride * 6):
                continue
            last_box = tr["obs"][last_f]["box"]
            lcx = 0.5 * (last_box[0] + last_box[2])
            lcy = 0.5 * (last_box[1] + last_box[3])
            best_j, best_sim = -1, 0.0
            for j, d in enumerate(dets):
                if j in used_dets:
                    continue
                iou = _box_iou(last_box, d["box"])
                dcx = 0.5 * (d["box"][0] + d["box"][2])
                dcy = 0.5 * (d["box"][1] + d["box"][3])
                dist_norm = math.hypot(dcx - lcx, dcy - lcy) / max(w, h)
                sim = iou + max(0.0, 0.45 - dist_norm * 2.2)
                if sim > 0.25 and sim > best_sim:
                    best_sim = sim
                    best_j = j
            if best_j >= 0:
                used_dets.add(best_j)
                tr["obs"][si] = dets[best_j]
                tr["last_frame"] = si

        for j, d in enumerate(dets):
            if j not in used_dets:
                tracks.append({"track_id": next_tid, "obs": {si: d}, "last_frame": si})
                next_tid += 1

    # Step 2b: Occlusion Re-ID — merge non-overlapping tracks at nearly identical screen position (e.g., seated driver occluded by passerby!)
    tracks.sort(key=lambda t: min(t["obs"].keys()))
    merged: List[dict] = []
    for tr in tracks:
        t_frames = sorted(tr["obs"].keys())
        t_start, t_end = t_frames[0], t_frames[-1]
        t_cxs = [0.5 * (o["box"][0] + o["box"][2]) for o in tr["obs"].values()]
        t_cys = [0.5 * (o["box"][1] + o["box"][3]) for o in tr["obs"].values()]
        tcx, tcy = float(np.median(t_cxs)), float(np.median(t_cys))
        matched = None
        for m in merged:
            m_frames = sorted(m["obs"].keys())
            if t_start <= m_frames[-1]:
                continue
            mcx = float(np.median([0.5 * (o["box"][0] + o["box"][2]) for o in m["obs"].values()]))
            mcy = float(np.median([0.5 * (o["box"][1] + o["box"][3]) for o in m["obs"].values()]))
            if abs(tcx - mcx) < w * 0.14 and abs(tcy - mcy) < h * 0.14:
                matched = m
                break
        if matched is not None:
            matched["obs"].update(tr["obs"])
            matched["last_frame"] = max(matched["last_frame"], tr["last_frame"])
        else:
            merged.append(tr)
    tracks = merged

    # Filter out spurious 1-2 frame false detections; sort by prominence (area * count)
    min_obs = max(3, int(len(sample_indices) * 0.12))
    valid_tracks = []
    for tr in tracks:
        if len(tr["obs"]) < min_obs:
            continue
        areas = [(o["box"][2] - o["box"][0]) * (o["box"][3] - o["box"][1]) for o in tr["obs"].values()]
        tr["prominence"] = float(np.mean(areas)) * len(tr["obs"])
        valid_tracks.append(tr)
    valid_tracks.sort(key=lambda t: t["prominence"], reverse=True)
    valid_tracks = valid_tracks[:5]

    # Step 3: Dense frame-by-frame interpolation + Savitzky-Golay smoothing
    dense_tracks = []
    for idx, tr in enumerate(valid_tracks):
        obs_frames = sorted(tr["obs"].keys())
        f_start, f_end = obs_frames[0], obs_frames[-1]
        kps_dense = np.zeros((n_frames, 17, 3), dtype=np.float32)
        box_dense = np.zeros((n_frames, 4), dtype=np.float32)
        vis_mask = np.zeros(n_frames, dtype=bool)

        obs_kps = np.stack([tr["obs"][f]["kps"] for f in obs_frames], axis=0)
        obs_box = np.stack([tr["obs"][f]["box"] for f in obs_frames], axis=0)
        t_obs = np.array(obs_frames, dtype=np.float32)
        t_all = np.arange(f_start, f_end + 1, dtype=np.float32)

        for j in range(17):
            for c in range(3):
                kps_dense[f_start : f_end + 1, j, c] = np.interp(t_all, t_obs, obs_kps[:, j, c])
        for c in range(4):
            box_dense[f_start : f_end + 1, c] = np.interp(t_all, t_obs, obs_box[:, c])
        vis_mask[f_start : f_end + 1] = True

        # Smooth temporal trajectories cleanly with Savitzky-Golay
        span = f_end - f_start + 1
        win = min(11, span if span % 2 == 1 else span - 1)
        if win >= 5:
            for j in range(17):
                for c in range(2):
                    kps_dense[f_start : f_end + 1, j, c] = savgol_filter(kps_dense[f_start : f_end + 1, j, c], win, 2)
            for c in range(4):
                box_dense[f_start : f_end + 1, c] = savgol_filter(box_dense[f_start : f_end + 1, c], win, 2)

        # Estimate whether standing/walking vs seated/occluded lower body
        vis_kps = kps_dense[vis_mask]
        ankle_conf = float(np.mean(vis_kps[:, [KP_LANKLE, KP_RANKLE], 2]))
        knee_conf = float(np.mean(vis_kps[:, [KP_LKNEE, KP_RKNEE], 2]))
        sh_y = np.mean(vis_kps[:, [KP_LSHOULDER, KP_RSHOULDER], 1], axis=1)
        hip_y = np.mean(vis_kps[:, [KP_LHIP, KP_RHIP], 1], axis=1)
        ank_y = np.mean(vis_kps[:, [KP_LANKLE, KP_RANKLE], 1], axis=1)
        torso_px = np.maximum(12.0, np.abs(hip_y - sh_y))
        leg_ratio = float(np.median((ank_y - hip_y) / torso_px))
        # Motion range in screen space
        cx_arr = 0.5 * (box_dense[vis_mask, 0] + box_dense[vis_mask, 2])
        move_span_px = float(np.max(cx_arr) - np.min(cx_arr))
        is_seated = bool((ankle_conf < 0.55 and knee_conf < 0.62 and move_span_px < w * 0.14) or (leg_ratio < 0.85 and move_span_px < w * 0.14))

        role = SUBJECT_ROLE_CYCLE[idx % len(SUBJECT_ROLE_CYCLE)]
        dense_tracks.append({
            "track_index": idx + 1,
            "name": f"SUB_{idx+1:02d}_{role.replace('person_', 'Person').title()}",
            "semantic_role": role,
            "first_frame": int(f_start + 1),
            "last_frame": int(f_end + 1),
            "visible_frames": int(vis_mask.sum()),
            "is_seated": is_seated,
            "move_span_px": round(move_span_px, 1),
            "kps": kps_dense,
            "boxes": box_dense,
            "visible": vis_mask,
        })
    return dense_tracks


def lift_tracks_to_3d(
    tracks: List[Dict[str, Any]],
    width: int,
    height: int,
    focal_mm: float = 35.0,
    cam_height_m: float = 1.42,
    cam_pitch_deg: float = -3.0,
) -> List[Dict[str, Any]]:
    """Lift smoothed 2D COCO 17-joint tracks into metric 3D world space (Camera at (0,0,cam_h) looking +Y)."""
    f_px = (float(focal_mm) / 36.0) * float(width)
    cx, cy = width * 0.5, height * 0.5
    pitch_rad = math.radians(float(cam_pitch_deg))
    cp, sp = math.cos(pitch_rad), math.sin(pitch_rad)

    def _unproject(u: float, v: float, depth_y: float) -> Tuple[float, float, float]:
        # Camera coords: X right, Y forward (+depth), Z up
        xc = (u - cx) * depth_y / f_px
        zc = -(v - cy) * depth_y / f_px
        yc = depth_y
        # Rotate by camera pitch around X axis
        yw = yc * cp - zc * sp
        zw = yc * sp + zc * cp + cam_height_m
        return (xc, yw, zw)

    lifted = []
    for tr in tracks:
        kps = tr["kps"]
        boxes = tr["boxes"]
        vis = tr["visible"]
        n_frames = len(vis)
        seated = tr["is_seated"]

        # Robust torso-height anchored depth estimation (immune to legs cropping at bottom!)
        depths = np.full(n_frames, 5.0, dtype=np.float32)
        for f in range(n_frames):
            if not vis[f]:
                continue
            sh_c = 0.5 * (kps[f, KP_LSHOULDER, :2] + kps[f, KP_RSHOULDER, :2])
            hip_c = 0.5 * (kps[f, KP_LHIP, :2] + kps[f, KP_RHIP, :2])
            torso_px = float(np.linalg.norm(hip_c - sh_c))
            sh_w_px = float(np.linalg.norm(kps[f, KP_LSHOULDER, :2] - kps[f, KP_RSHOULDER, :2]))
            bh = float(boxes[f, 3] - boxes[f, 1])

            # Standard human torso = 0.50m, shoulder span = 0.42m, full height = 1.76m
            d_torso = (f_px * 0.50) / max(18.0, torso_px)
            if seated:
                # For seated/car-occluded subjects, anchor depth cleanly on shoulder width & upper-body box width
                bw = float(boxes[f, 2] - boxes[f, 0])
                d_sh = (f_px * 0.42) / max(18.0, max(sh_w_px, bw * 0.65))
                depths[f] = float(np.clip(d_sh, 2.5, 9.0))
            elif boxes[f, 3] < height * 0.96 and bh > torso_px * 2.2:
                d_full = (f_px * 1.72) / max(40.0, bh)
                depths[f] = float(np.clip(0.55 * d_torso + 0.45 * d_full, 1.5, 14.0))
            else:
                d_sh = (f_px * 0.40) / max(16.0, sh_w_px)
                depths[f] = float(np.clip(0.75 * d_torso + 0.25 * min(d_sh, d_torso * 1.5), 1.5, 14.0))

        # Smooth depth curve cleanly
        vis_idx = np.where(vis)[0]
        if len(vis_idx) >= 5:
            win = min(13, len(vis_idx) if len(vis_idx) % 2 == 1 else len(vis_idx) - 1)
            if win >= 5:
                depths[vis_idx] = savgol_filter(depths[vis_idx], win, 2)

        # Anchor character vertical plane cleanly: standing pelvis ~0.92m above ground Z=0, seated ~0.68m
        z_floor_shift = 0.0
        if len(vis_idx) > 0:
            raw_pelvis_zs = []
            for f in vis_idx:
                _, _, zh1 = _unproject(float(kps[f, KP_LHIP, 0]), float(kps[f, KP_LHIP, 1]), float(depths[f]))
                _, _, zh2 = _unproject(float(kps[f, KP_RHIP, 0]), float(kps[f, KP_RHIP, 1]), float(depths[f]))
                raw_pelvis_zs.append(0.5 * (zh1 + zh2))
            target_hip_z = 0.68 if seated else 0.92
            z_floor_shift = target_hip_z - float(np.median(raw_pelvis_zs))

        joint_frames = []
        for f in range(n_frames):
            if not vis[f]:
                joint_frames.append({"visible": False})
                continue
            d = float(depths[f])

            def _pt(kp_idx, dy_off=0.0):
                x, y, z = _unproject(float(kps[f, kp_idx, 0]), float(kps[f, kp_idx, 1]), d + dy_off)
                return [round(x, 4), round(y, 4), round(z + z_floor_shift, 4)]

            l_sh = _pt(KP_LSHOULDER)
            r_sh = _pt(KP_RSHOULDER)
            l_hi = _pt(KP_LHIP)
            r_hi = _pt(KP_RHIP)
            neck = [round(0.5 * (l_sh[i] + r_sh[i]), 4) for i in range(3)]
            pelvis = [round(0.5 * (l_hi[i] + r_hi[i]), 4) for i in range(3)]
            nose = _pt(KP_NOSE, dy_off=-0.10)
            head = [nose[0], nose[1], round(max(neck[2] + 0.16, nose[2] + 0.06), 4)]

            # Estimate body facing yaw from nose vs shoulder midpoint
            sh_mid_u = 0.5 * (float(kps[f, KP_LSHOULDER, 0]) + float(kps[f, KP_RSHOULDER, 0]))
            sh_span = max(10.0, abs(float(kps[f, KP_LSHOULDER, 0]) - float(kps[f, KP_RSHOULDER, 0])))
            nose_off = (float(kps[f, KP_NOSE, 0]) - sh_mid_u) / sh_span
            facing_rad = float(np.clip(-nose_off * 0.9, -1.2, 1.2))

            # Subtle gait depth offset on legs/arms for natural 3D volume
            joint_frames.append({
                "visible": True,
                "seated": seated,
                "depth_m": round(d, 3),
                "facing_rad": round(facing_rad, 3),
                "pelvis": pelvis,
                "neck": neck,
                "head": head,
                "l_shoulder": l_sh,
                "r_shoulder": r_sh,
                "l_elbow": _pt(KP_LELBOW, dy_off=-0.04),
                "r_elbow": _pt(KP_RELBOW, dy_off=-0.04),
                "l_wrist": _pt(KP_LWRIST, dy_off=-0.08),
                "r_wrist": _pt(KP_RWRIST, dy_off=-0.08),
                "l_hip": l_hi,
                "r_hip": r_hi,
                "l_knee": _pt(KP_LKNEE, dy_off=-0.05),
                "r_knee": _pt(KP_RKNEE, dy_off=-0.05),
                "l_ankle": _pt(KP_LANKLE),
                "r_ankle": _pt(KP_RANKLE),
            })

        # Compute summary stats for VLM prompt
        vis_j = [jf for jf in joint_frames if jf.get("visible")]
        start_p = vis_j[0]["pelvis"] if vis_j else [0, 4.0, 0.9]
        end_p = vis_j[-1]["pelvis"] if vis_j else [0, 4.0, 0.9]
        lifted.append({
            **{k: v for k, v in tr.items() if k not in ("kps", "boxes", "visible")},
            "level": "L2" if seated else "L3",
            "start_xyz": start_p,
            "end_xyz": end_p,
            "joint_frames": joint_frames,
        })
    return lifted


def build_annotated_contact_sheet(
    frames: np.ndarray,
    tracks: List[Dict[str, Any]],
    out_path: str,
) -> str:
    """Create a 2x2 annotated contact sheet showing tracked subjects for Gemini 3 VLM Scene Decomposition."""
    n, h, w, _ = frames.shape
    picks = [0, n // 3, (2 * n) // 3, max(0, n - 1)]
    tw, th = 480, max(240, int(round(480 * h / max(1, w))))
    sheet = Image.new("RGB", (tw * 2, th * 2), (16, 18, 22))
    draw = ImageDraw.Draw(sheet)
    sx, sy = tw / max(1, w), th / max(1, h)
    colors = [(60, 140, 255), (240, 75, 75), (60, 210, 120), (190, 95, 255)]

    for pi, fi in enumerate(picks):
        ox = (pi % 2) * tw
        oy = (pi // 2) * th
        tile = Image.fromarray(frames[fi]).resize((tw, th), Image.BILINEAR)
        sheet.paste(tile, (ox, oy))
        draw.rectangle([ox + 6, oy + 6, ox + 115, oy + 26], fill=(0, 0, 0))
        draw.text((ox + 12, oy + 10), f"Frame {fi+1}/{n}", fill=(255, 255, 255))
        for ti, tr in enumerate(tracks):
            if tr["visible"][fi]:
                bx = tr["boxes"][fi]
                c = colors[ti % len(colors)]
                x1, y1, x2, y2 = ox + bx[0] * sx, oy + bx[1] * sy, ox + bx[2] * sx, oy + bx[3] * sy
                draw.rectangle([x1, y1, x2, y2], outline=c, width=3)
                draw.rectangle([x1, max(oy, y1 - 16), x1 + 92, y1], fill=c)
                draw.text((x1 + 4, max(oy + 2, y1 - 14)), f"SUB_{ti+1:02d}", fill=(255, 255, 255))
    sheet.save(out_path, quality=88)
    return out_path


def analyze_reference_scene_vlm(
    contact_sheet_path: str,
    lifted_tracks: List[Dict[str, Any]],
    width: int,
    height: int,
    fps: int,
    num_frames: int,
) -> Dict[str, Any]:
    """Ask Gemini 3 Multimodal VLM to decompose scene spatial references, lighting & props in 3D meters."""
    track_summary = [
        {
            "name": t["name"],
            "semantic_role": t["semantic_role"],
            "is_seated": t["is_seated"],
            "start_xyz_m": t["start_xyz"],
            "end_xyz_m": t["end_xyz"],
        }
        for t in lifted_tracks
    ]
    prompt = f"""你是专业影视 Previs / Blender 白模视频复刻总监（严格遵循《白模视频复刻项目需求与验收标准 V1.0》）。
请观察这张参考视频 2x2 关键帧采样图（分辨率 {width}x{height}，共 {num_frames} 帧 @ {fps}fps），并结合已追踪到的人物 3D 空间坐标（相机位于原点 `(0, 0, cam_h)`，沿 `+Y` 方向前看，`+X` 为画面右侧，`+Z` 向上，地面 `Z=0`）：
已追踪人物轨迹：{json.dumps(track_summary, ensure_ascii=False)}

请输出严格 JSON，用于指导 Blender 搭建与参考画面 1:1 空间透视、纵深、遮挡、光照一致的简化白模场景：
{{
  "title_cn": "简短中文场景与动作标题（15字内）",
  "camera": {{
    "focal_mm": 35.0,
    "height_m": 1.42,
    "pitch_deg": -3.0,
    "motion_type": "static | pan | dolly | track"
  }},
  "sun": {{
    "elev_deg": 32.0,
    "azim_deg": 48.0,
    "energy": 4.2
  }},
  "subjects_meta": [
    {{
      "track_index": 1,
      "level": "L3",
      "handheld_prop": null,
      "role_desc_cn": "提公文包步行的男子"
    }}
  ],
  "scene_elements": [
    {{
      "type": "garage_row | convertible | tree | wall | door | fence | table | chair | box | cylinder",
      "name": "REF_Convertible",
      "semantic_role": "vehicle | wall | door | tree | fence | table | chair | prop | dark_interior",
      "loc": [0.0, 5.2, 0.0],
      "size": [4.0, 1.8, 1.2],
      "rot_z_deg": -20.0,
      "bays": 4,
      "open_bay": 0,
      "height": 4.6
    }}
  ]
}}

要求：
1. `scene_elements` 只建影响空间透视、遮挡、交互与参照比例的关键物体（例如车库建筑 `garage_row`、敞篷车/汽车 `convertible`、背景围墙 `fence`、树 `tree`、墙体 `wall`、桌子 `table`、门 `door`），严格按参考图左右位置 (`X`) 与前后纵深 (`Y > 2.2m`) 对齐，严禁挡住相机 (`Y < 1.8m`)！
2. 如果人物手提公文包/文件夹/袋子，`handheld_prop` 填 `"briefcase"`；否则 `null`。
3. 根据画面阴影朝向准确估计 `sun.elev_deg` 与 `sun.azim_deg`。
4. 只返回合法 JSON。"""

    for try_temp in (0.2, 0.1):
        try:
            res = call_gemini(prompt, image_paths=[contact_sheet_path], expect_json=True, temperature=try_temp, timeout=60)
            if isinstance(res, dict) and "scene_elements" in res:
                return res
        except Exception as exc:
            print(f"[VIDEO2CLAY_VLM_WARN] attempt failed: {exc}")

    # Safe open-horizon fallback if VLM offline (never place a blocking white wall in front of tracks!)
    return {
        "title_cn": "实拍人物动作白模复刻",
        "camera": {"focal_mm": 35.0, "height_m": 1.42, "pitch_deg": -3.0, "motion_type": "static"},
        "sun": {"elev_deg": 34.0, "azim_deg": 45.0, "energy": 4.2},
        "subjects_meta": [
            {"track_index": t["track_index"], "level": t["level"], "handheld_prop": None, "role_desc_cn": t["name"]}
            for t in lifted_tracks
        ],
        "scene_elements": [
            {"type": "fence", "name": "ENV_FarHorizonFence", "semantic_role": "fence", "loc": [0.0, 24.0, 1.1], "size": [36.0, 0.25, 2.2], "rot_z_deg": 0.0},
        ],
    }


def generate_replication_scene_code(
    out_dir: str,
    blueprint: Dict[str, Any],
    lifted_tracks: List[Dict[str, Any]],
    shot_cuts: List[int],
) -> str:
    """Write tracked_pose_3d.json + clean human-editable ai_scene_code.py for Blender execution."""
    pose_path = os.path.join(out_dir, "tracked_pose_3d.json")
    with open(pose_path, "w", encoding="utf-8") as fp:
        json.dump(
            {
                "blueprint": blueprint,
                "shot_cuts": shot_cuts,
                "tracks": lifted_tracks,
            },
            fp,
            ensure_ascii=False,
            indent=2,
        )

    code = f'''"""Auto-generated Editable Blender Whitebox Replication Script (Spec V1.0).
Collections: 01_Camera / 02_Subjects / 03_Scene_Refs / 04_Lights
"""
import json
import math
import os


def build_scene(sdk):
    data_path = {json.dumps(pose_path)}
    with open(data_path, "r", encoding="utf-8") as fp:
        payload = json.load(fp)
    bp = payload.get("blueprint", {{}})
    tracks = payload.get("tracks", [])
    shot_cuts = payload.get("shot_cuts", [1])

    # 1. Timeline Shot Cut Markers (Spec Section 4.1)
    for si, cf in enumerate(shot_cuts, 1):
        sdk.add_shot_marker(f"Shot_{{si:02d}}", int(cf))

    # 2. Ground Plane (Ochre semantic ground in Whitebox mode)
    g_mat = sdk.mat("ENV_GroundMat", (0.36, 0.37, 0.38), metallic=0.0, roughness=0.88)
    ground = sdk.box("ENV_Ground", (0.0, 12.0, -0.05), (48.0, 48.0, 0.10), g_mat, bevel=0.0)
    sdk.tag_semantic(ground, "ground", "03_Scene_Refs")

    # 3. Spatial Reference & Occlusion Elements (Spec Section 2)
    elems = bp.get("scene_elements", [])
    for idx, el in enumerate(elems):
        etype = str(el.get("type", "box")).lower()
        name = str(el.get("name") or f"REF_Obj_{{idx+1:02d}}")
        role = str(el.get("semantic_role") or "wall")
        loc = tuple(float(v) for v in (el.get("loc") or [0.0, 6.0, 0.0])[:3])
        size = tuple(float(v) for v in (el.get("size") or [2.0, 2.0, 2.0])[:3])
        rot_z = float(el.get("rot_z_deg", 0.0))

        # Safety guard: never place massive architecture closer than 1.6m to camera origin
        if loc[1] < 1.6 and etype in ("garage_row", "wall", "fence"):
            loc = (loc[0], 3.5, loc[2])

        if etype == "garage_row":
            sdk.build_semantic_garage_row(
                name=name, loc=(loc[0], loc[1], 0.0), rot_z_deg=rot_z,
                bays=int(el.get("bays", 4)), open_bay=int(el.get("open_bay", 0)),
            )
        elif etype in ("convertible", "sedan", "car", "vehicle"):
            sdk.build_semantic_convertible(name=name, loc=(loc[0], loc[1], 0.0), rot_z_deg=rot_z)
        elif etype == "tree":
            sdk.build_semantic_tree(name=name, loc=(loc[0], loc[1], 0.0), height=float(el.get("height", 4.6)), seed=idx + 7)
        elif etype == "cylinder":
            m = sdk.mat(f"{{name}}_M", (0.55, 0.55, 0.56), roughness=0.75)
            o = sdk.cylinder(name, (loc[0], loc[1], max(size[2] * 0.5, loc[2])), max(0.08, size[0] * 0.5), max(0.2, size[2]), m)
            sdk.tag_semantic(o, role, "03_Scene_Refs")
        else:
            m = sdk.mat(f"{{name}}_M", (0.62, 0.62, 0.64), roughness=0.78)
            cz = loc[2] if loc[2] > 0.05 else size[2] * 0.5
            o = sdk.box(name, (loc[0], loc[1], cz), size, m, rot=(0.0, 0.0, math.radians(rot_z)), bevel=0.02)
            sdk.tag_semantic(o, role, "03_Scene_Refs")

    # 4. Tracked Articulated Human Subjects (L0/L1/L2/L3 + Dual Flush Orientation Stripes!)
    meta_map = {{int(m.get("track_index", 0)): m for m in bp.get("subjects_meta", []) if isinstance(m, dict)}}
    for tr in tracks:
        ti = int(tr.get("track_index", 1))
        sm = meta_map.get(ti, {{}})
        lvl = str(sm.get("level") or tr.get("level") or "L3").upper()
        prop = sm.get("handheld_prop")
        rig = sdk.build_semantic_human(
            name=tr.get("name", f"SUB_{{ti:02d}}"),
            semantic_role=tr.get("semantic_role", "person_blue"),
            level=lvl,
            height=1.76,
            loc=(0.0, 4.0, 0.0),
            handheld_prop=prop,
        )
        rig.drive_from_3d_joints(tr.get("joint_frames", []))

    # 5. Calibrated Reference Camera at (0, 0, cam_h) looking +Y
    cam = bp.get("camera", {{}})
    cam_h = max(0.85, min(3.5, float(cam.get("height_m", 1.42))))
    focal = max(18.0, min(85.0, float(cam.get("focal_mm", 35.0))))
    pitch_rad = math.radians(float(cam.get("pitch_deg", -3.0)))
    aim_y = 8.0
    aim_z = cam_h + math.tan(pitch_rad) * aim_y
    sdk.set_camera_keyframes(
        lambda t: (0.0, 0.0, cam_h),
        lambda t: (0.0, aim_y, aim_z),
        lambda t: focal,
    )

    sdk.write_delivery_notes(
        f"AURA Studio Route-2 Whitebox Video Replication\\n"
        f"Title: {{bp.get('title_cn', '')}}\\n"
        f"Camera: focal={{focal}}mm height={{cam_h}}m pitch={{cam.get('pitch_deg', -3.0)}}deg\\n"
        f"Shot Cuts: {{shot_cuts}}\\n"
        f"Tracked Subjects: {{len(tracks)}}\\n"
        f"Spec Compliance: Whitebox Video Replication V1.0 (L0-L3 + Dual Flush Orientation Stripes)\\n"
    )
'''
    code_path = os.path.join(out_dir, "ai_scene_code.py")
    with open(code_path, "w", encoding="utf-8") as fp:
        fp.write(code)
    return code_path
