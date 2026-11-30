"""Copyright-Gated 3D Asset Registry.

Blocks any unlicensed / scraped / non-commercial asset from entering production.
Supports procedural generators AND external .glb / .fbx / .blend libraries
(e.g., PolyHaven CC0, AmbientCG, Mixamo, Objaverse-CC0, Studio-Owned).
"""
import json
import os
import time
from typing import Dict, List

from .config import ALLOWED_LICENSES, ASSETS_DIR
from .queue_db import get_conn

REGISTRY_JSON = os.path.join(ASSETS_DIR, "asset_registry.json")

DEFAULT_STARTER_ASSETS = [
    {
        "asset_id": "PROC_URBAN_SEDAN_V1",
        "category": "vehicle",
        "name": "Procedural Sedan + Urban Block",
        "file_path": "builtin://urban_vehicle_world",
        "license_tag": "CUSTOM_OWNED",
        "license_proof": "100% self-authored procedural Blender geometry",
        "allow_redistribute_source": 1,
    },
    {
        "asset_id": "PROC_DOMINO_DESK_V1",
        "category": "physics_interaction",
        "name": "Procedural Rigid-Body Domino Chain",
        "file_path": "builtin://physics_domino_world",
        "license_tag": "CUSTOM_OWNED",
        "license_proof": "100% self-authored procedural Blender geometry + Bullet bake",
        "allow_redistribute_source": 1,
    },
    {
        "asset_id": "PROC_DRONE_PLAZA_V1",
        "category": "drone",
        "name": "Procedural Hover Drone + Architectural Plaza",
        "file_path": "builtin://orbit_drone_plaza",
        "license_tag": "CUSTOM_OWNED",
        "license_proof": "100% self-authored procedural Blender geometry",
        "allow_redistribute_source": 1,
    },
    {
        "asset_id": "PROC_ROBOT_ARM_V1",
        "category": "machinery",
        "name": "Procedural Articulated 6-Axis Industrial Arm",
        "file_path": "builtin://articulated_arm_world",
        "license_tag": "CUSTOM_OWNED",
        "license_proof": "100% self-authored procedural Blender geometry",
        "allow_redistribute_source": 1,
    },
]


def register_assets(assets: List[Dict], db_path: str = None) -> int:
    os.makedirs(ASSETS_DIR, exist_ok=True)
    for a in assets:
        if a["license_tag"] not in ALLOWED_LICENSES:
            raise ValueError(
                f"COMPLIANCE BLOCK: Asset {a['asset_id']} has forbidden license '{a['license_tag']}'. "
                f"Allowed: {sorted(ALLOWED_LICENSES)}"
            )
    with open(REGISTRY_JSON, "w", encoding="utf-8") as f:
        json.dump(assets, f, ensure_ascii=False, indent=2)

    conn = get_conn() if db_path is None else get_conn(db_path)
    now = time.time()
    count = 0
    with conn:
        for a in assets:
            conn.execute(
                """
                INSERT OR REPLACE INTO assets (
                    asset_id, category, name, file_path, license_tag,
                    license_proof, allow_redistribute_source, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    a["asset_id"],
                    a["category"],
                    a["name"],
                    a["file_path"],
                    a["license_tag"],
                    a.get("license_proof", ""),
                    int(a.get("allow_redistribute_source", 0)),
                    now,
                ),
            )
            count += 1
    conn.close()
    return count


def init_default_registry() -> int:
    if os.path.isfile(REGISTRY_JSON):
        with open(REGISTRY_JSON, "r", encoding="utf-8") as f:
            existing = json.load(f)
        return register_assets(existing)
    return register_assets(DEFAULT_STARTER_ASSETS)
