"""Stratified Combinatorial Recipe Generator for 10,000+ Unique World-Model Samples.

Guarantees:
  - Deterministic seeded diversity across archetypes, camera modes, lighting/weather
    (Domain Randomization), speed profiles, and physical parameters.
  - Zero duplicate fingerprints across the entire 10,000-sample batch.
"""
import hashlib
import random
from typing import Any, Dict, List

ARCHETYPES = [
    {
        "archetype": "urban_vehicle_world",
        "asset_id": "PROC_URBAN_SEDAN_V1",
        "subject": "地面载具（城市轿车）",
        "scene": "城市街道与建筑群",
        "cameras": ["tracking_side", "chase_dolly", "elevated_orbit", "front_pullback"],
        "tier": "B1",
    },
    {
        "archetype": "physics_domino_world",
        "asset_id": "PROC_DOMINO_DESK_V1",
        "subject": "日常物体与刚体连锁物理（滚球+多米诺）",
        "scene": "工作桌面交互场景",
        "cameras": ["top_dolly_pan", "low_angle_track", "arc_orbit", "dolly_zoom"],
        "tier": "B1",
    },
    {
        "archetype": "orbit_drone_plaza",
        "asset_id": "PROC_DRONE_PLAZA_V1",
        "subject": "飞行载具（巡航无人机+中心能量塔）",
        "scene": "巨型拱门柱廊广场",
        "cameras": ["fpv_arch_orbit", "crane_ascend", "low_banked_loop", "dolly_zoom"],
        "tier": "B2",
    },
    {
        "archetype": "articulated_arm_world",
        "asset_id": "PROC_ROBOT_ARM_V1",
        "subject": "精密机械装置（六轴工业机械臂抓取搬运）",
        "scene": "工业自动化实验台",
        "cameras": ["orbit_inspect", "low_hero_dolly", "cut_two_shot", "overhead_sweep"],
        "tier": "B2",
    },
]

LIGHTING_PRESETS = [
    {"name": "golden_hour", "sun_elev_deg": 14, "sun_rgb": [1.0, 0.72, 0.42], "bg_rgb": [0.16, 0.12, 0.10], "sun_energy": 5.5},
    {"name": "crisp_noon", "sun_elev_deg": 56, "sun_rgb": [1.0, 0.98, 0.94], "bg_rgb": [0.28, 0.36, 0.48], "sun_energy": 6.5},
    {"name": "overcast_soft", "sun_elev_deg": 40, "sun_rgb": [0.88, 0.93, 1.0], "bg_rgb": [0.32, 0.35, 0.38], "sun_energy": 3.4},
    {"name": "cyber_dusk", "sun_elev_deg": 9, "sun_rgb": [0.42, 0.78, 1.0], "bg_rgb": [0.05, 0.08, 0.14], "sun_energy": 4.2},
    {"name": "warm_studio", "sun_elev_deg": 32, "sun_rgb": [1.0, 0.88, 0.74], "bg_rgb": [0.14, 0.14, 0.16], "sun_energy": 4.8},
]

PALETTE_PRESETS = [
    {"name": "cobalt_steel", "hero_rgb": [0.14, 0.32, 0.68], "accent_rgb": [0.92, 0.45, 0.12], "env_rgb": [0.24, 0.27, 0.31]},
    {"name": "crimson_carbon", "hero_rgb": [0.68, 0.12, 0.16], "accent_rgb": [0.95, 0.78, 0.22], "env_rgb": [0.20, 0.20, 0.22]},
    {"name": "emerald_brass", "hero_rgb": [0.12, 0.48, 0.38], "accent_rgb": [0.84, 0.64, 0.24], "env_rgb": [0.26, 0.24, 0.21]},
    {"name": "sandstone_gold", "hero_rgb": [0.76, 0.62, 0.42], "accent_rgb": [0.15, 0.68, 0.95], "env_rgb": [0.34, 0.29, 0.23]},
    {"name": "titanium_cyan", "hero_rgb": [0.22, 0.25, 0.30], "accent_rgb": [0.05, 0.85, 0.98], "env_rgb": [0.12, 0.14, 0.18]},
]


def generate_batch_jobs(
    batch_name: str,
    count: int = 10,
    resolution: str = "1280x720",
    fps: int = 24,
    duration_sec: float = 4.0,
    engine: str = "BLENDER_EEVEE",
    include_multi_lod: bool = True,
    include_world_gt: bool = True,
    seed: int = 20261127,
) -> List[Dict[str, Any]]:
    rng = random.Random(seed)
    w, h = [int(x) for x in resolution.lower().split("x")]
    frames = int(round(duration_sec * fps))

    jobs: List[Dict[str, Any]] = []
    seen_fp = set()
    idx = 0
    attempt = 0

    while len(jobs) < count:
        attempt += 1
        arch = ARCHETYPES[idx % len(ARCHETYPES)]
        cam = arch["cameras"][(idx // len(ARCHETYPES) + rng.randint(0, 3)) % len(arch["cameras"])]
        light = LIGHTING_PRESETS[rng.randrange(len(LIGHTING_PRESETS))]
        palette = PALETTE_PRESETS[rng.randrange(len(PALETTE_PRESETS))]

        # Continuous physical & layout variation (ensures 10,000+ unique non-repeating combinations)
        motion_speed = round(rng.uniform(0.75, 1.35), 3)
        layout_seed = rng.randint(10000, 999999)
        cam_azimuth_deg = round(rng.uniform(-40.0, 40.0), 1)
        cam_height_bias = round(rng.uniform(-0.35, 0.55), 2)
        focal_mm = rng.choice([24, 28, 35, 42, 50])
        scale_jitter = round(rng.uniform(0.88, 1.16), 3)

        fp_raw = (
            f"{arch['archetype']}|{cam}|{light['name']}|{palette['name']}|"
            f"{motion_speed}|{layout_seed}|{cam_azimuth_deg}|{focal_mm}"
        )
        fp = hashlib.sha1(fp_raw.encode("utf-8")).hexdigest()[:16]
        if fp in seen_fp:
            continue
        seen_fp.add(fp)

        idx += 1
        job_id = f"{batch_name}_{idx:05d}"
        recipe = {
            "job_id": job_id,
            "batch_name": batch_name,
            "archetype": arch["archetype"],
            "asset_id": arch["asset_id"],
            "subject_cn": arch["subject"],
            "scene_cn": arch["scene"],
            "camera_mode": cam,
            "lighting": light,
            "palette": palette,
            "width": w,
            "height": h,
            "fps": fps,
            "frames": frames,
            "duration_sec": duration_sec,
            "engine": engine,
            "include_multi_lod": include_multi_lod,
            "include_world_gt": include_world_gt,
            "params": {
                "motion_speed": motion_speed,
                "layout_seed": layout_seed,
                "cam_azimuth_deg": cam_azimuth_deg,
                "cam_height_bias": cam_height_bias,
                "focal_mm": focal_mm,
                "scale_jitter": scale_jitter,
            },
            "license_tag": "CUSTOM_OWNED",
        }
        jobs.append(
            {
                "job_id": job_id,
                "batch_name": batch_name,
                "tier": arch["tier"],
                "archetype": arch["archetype"],
                "fingerprint": fp,
                "recipe": recipe,
            }
        )
    return jobs
