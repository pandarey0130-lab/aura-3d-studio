"""Official PolyHaven CC0 1.0 Public Domain Asset Fetcher for AURA Studio.

Downloads real, 100% copyright-clean CC0 HDRIs (.hdr) and PBR 3D models (.gltf + textures)
into `assets/hdri/` and `assets/models/`, and registers them directly into SQLite `assets`
with verifiable provenance URLs.
"""
import json
import os
import urllib.request
from typing import Dict, List

from .asset_registry import register_assets
from .config import ASSETS_DIR
from .queue_db import get_conn

CURATED_HDRIS = [
    ("shanghai_bund", "上海外滩赛博暮光天空 (HDRI 1K)", "hdri_sky"),
    ("studio_small_09", "专业影棚柔光箱环境 (HDRI 1K)", "hdri_sky"),
    ("kloppenheim_06_puresky", "黄金时刻通透天空 (HDRI 1K)", "hdri_sky"),
    ("industrial_sunset_puresky", "工业日落暖调天空 (HDRI 1K)", "hdri_sky"),
]

CURATED_MODELS = [
    ("Camera_01", "复古精密电影摄影机 (PBR GLTF)", "3d_model"),
    ("Barrel_01", "工业金属圆桶道具 (PBR GLTF)", "3d_model"),
    ("ArmChair_01", "现代设计师扶手椅 (PBR GLTF)", "3d_model"),
    ("CashRegister_01", "精密机械收银机 (PBR GLTF)", "3d_model"),
]


def _http_get_json(url: str, timeout: int = 15) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": "AURA-Studio-WorldModel/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _download_file(url: str, dest: str, timeout: int = 45) -> int:
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    if os.path.isfile(dest) and os.path.getsize(dest) > 128:
        return os.path.getsize(dest)
    req = urllib.request.Request(url, headers={"User-Agent": "AURA-Studio-WorldModel/1.0"})
    tmp = dest + ".part"
    with urllib.request.urlopen(req, timeout=timeout) as resp, open(tmp, "wb") as out:
        while True:
            chunk = resp.read(256 * 1024)
            if not chunk:
                break
            out.write(chunk)
    os.replace(tmp, dest)
    return os.path.getsize(dest)


def fetch_polyhaven_starter_pack() -> Dict:
    """Download curated CC0 HDRIs and PBR 3D models and register them into SQLite."""
    hdri_dir = os.path.join(ASSETS_DIR, "hdri")
    model_dir = os.path.join(ASSETS_DIR, "models")
    os.makedirs(hdri_dir, exist_ok=True)
    os.makedirs(model_dir, exist_ok=True)

    conn = get_conn()
    existing = [dict(r) for r in conn.execute("SELECT * FROM assets").fetchall()]
    conn.close()
    by_id = {a["asset_id"]: a for a in existing}

    downloaded: List[str] = []
    errors: List[str] = []

    # 1. Fetch CC0 1K HDRIs
    for slug, cn_name, cat in CURATED_HDRIS:
        try:
            meta = _http_get_json(f"https://api.polyhaven.com/files/{slug}")
            h_info = (meta.get("hdri", {}).get("1k", {}) or meta.get("hdri", {}).get("2k", {})).get("hdr")
            if not h_info or not h_info.get("url"):
                errors.append(f"HDRI {slug}: missing url")
                continue
            dest = os.path.join(hdri_dir, f"{slug}_1k.hdr")
            existed = os.path.isfile(dest) and os.path.getsize(dest) > 1000
            sz = _download_file(h_info["url"], dest)
            aid = f"PH_HDRI_{slug.upper()}"
            by_id[aid] = {
                "asset_id": aid,
                "category": cat,
                "name": cn_name,
                "file_path": dest,
                "license_tag": "CC0",
                "license_proof": f"PolyHaven Official CC0 1.0 (https://polyhaven.com/a/{slug}) · {round(sz / 1048576, 2)} MB",
                "allow_redistribute_source": 1,
            }
            if not existed:
                downloaded.append(f"{slug}_1k.hdr")
        except Exception as exc:
            errors.append(f"HDRI {slug}: {exc}")

    # 2. Fetch CC0 1K PBR GLTF Models (with .bin + PBR textures)
    for slug, cn_name, cat in CURATED_MODELS:
        try:
            meta = _http_get_json(f"https://api.polyhaven.com/files/{slug}")
            g_info = (meta.get("gltf", {}).get("1k", {}) or {}).get("gltf")
            if not g_info or not g_info.get("url"):
                errors.append(f"Model {slug}: missing gltf 1k url")
                continue
            mdir = os.path.join(model_dir, slug)
            os.makedirs(mdir, exist_ok=True)
            gltf_dest = os.path.join(mdir, f"{slug}_1k.gltf")
            existed = os.path.isfile(gltf_dest) and os.path.getsize(gltf_dest) > 500
            total_bytes = _download_file(g_info["url"], gltf_dest)
            for rel_path, inc in (g_info.get("include") or {}).items():
                if inc.get("url"):
                    inc_dest = os.path.join(mdir, rel_path)
                    total_bytes += _download_file(inc["url"], inc_dest)
            aid = f"PH_MODEL_{slug.upper()}"
            by_id[aid] = {
                "asset_id": aid,
                "category": cat,
                "name": cn_name,
                "file_path": gltf_dest,
                "license_tag": "CC0",
                "license_proof": f"PolyHaven Official CC0 1.0 (https://polyhaven.com/a/{slug}) · {round(total_bytes / 1048576, 2)} MB",
                "allow_redistribute_source": 1,
            }
            if not existed:
                downloaded.append(f"{slug}_1k.gltf")
        except Exception as exc:
            errors.append(f"Model {slug}: {exc}")

    all_assets = list(by_id.values())
    register_assets(all_assets)
    return {
        "ok": True,
        "downloaded": downloaded,
        "downloaded_count": len(downloaded),
        "total_assets": len(all_assets),
        "errors": errors,
    }
