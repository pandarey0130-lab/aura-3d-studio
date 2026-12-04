"""Official PolyHaven CC0 1.0 Public Domain Asset Browser & Batch Importer for AURA Studio.

Provides:
  - Live search across PolyHaven's full 1,200+ CC0 catalog (500+ PBR 3D models & 700+ HDRIs)
    with in-memory caching, category/keyword filtering, and official thumbnails.
  - Parallel batch downloader (.gltf + .bin + PBR textures / .hdr) into `assets/models/` and `assets/hdri/`.
  - One-click multi-domain scene expansion packs (industrial, interior, outdoor_urban, nature).
  - Automatic SQLite `assets` registration with verifiable CC0 1.0 provenance URLs.
"""
import json
import os
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from typing import Any, Dict, List, Optional, Tuple

from .asset_registry import register_assets
from .config import ASSETS_DIR
from .net_utils import open_url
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

# One-click curated CC0 expansion packs matched dynamically against PolyHaven live catalog
SCENE_PACK_SPECS: Dict[str, Dict[str, Any]] = {
    "industrial": {
        "title": "工业车间与机械道具包",
        "model_categories": ["industrial", "tools", "appliances"],
        "hdri_categories": ["indoor", "industrial", "urban"],
        "model_count": 6,
        "hdri_count": 2,
    },
    "interior": {
        "title": "现代室内与家居软装包",
        "model_categories": ["furniture", "lighting", "decor", "seating"],
        "hdri_categories": ["indoor", "studio"],
        "model_count": 6,
        "hdri_count": 2,
    },
    "outdoor_urban": {
        "title": "城市街景与户外设施包",
        "model_categories": ["urban", "street", "props", "vehicles", "architecture"],
        "hdri_categories": ["urban", "outdoor", "night"],
        "model_count": 6,
        "hdri_count": 2,
    },
    "nature": {
        "title": "自然生态与岩石植物包",
        "model_categories": ["nature", "plants", "rocks", "trees"],
        "hdri_categories": ["nature", "skies", "sunrise-sunset"],
        "model_count": 6,
        "hdri_count": 2,
    },
}

_CATALOG_CACHE: Dict[str, Tuple[float, Dict[str, Any]]] = {}
_CATALOG_TTL_SEC = 600.0


def _http_get_json(url: str, timeout: int = 18) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": "AURA-Studio-WorldModel/1.1"})
    with open_url(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _download_file(url: str, dest: str, timeout: int = 60) -> int:
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    if os.path.isfile(dest) and os.path.getsize(dest) > 128:
        return os.path.getsize(dest)
    req = urllib.request.Request(url, headers={"User-Agent": "AURA-Studio-WorldModel/1.1"})
    tmp = dest + ".part"
    with open_url(req, timeout=timeout) as resp, open(tmp, "wb") as out:
        while True:
            chunk = resp.read(256 * 1024)
            if not chunk:
                break
            out.write(chunk)
    os.replace(tmp, dest)
    return os.path.getsize(dest)


def _get_polyhaven_catalog(asset_type: str = "models") -> Dict[str, Any]:
    t = "hdris" if asset_type in ("hdris", "hdri", "hdri_sky") else "models"
    now = time.time()
    cached = _CATALOG_CACHE.get(t)
    if cached and (now - cached[0]) < _CATALOG_TTL_SEC:
        return cached[1]
    data = _http_get_json(f"https://api.polyhaven.com/assets?t={t}", timeout=20)
    _CATALOG_CACHE[t] = (now, data)
    return data


def _installed_slug_set() -> set:
    conn = get_conn()
    rows = conn.execute("SELECT asset_id, file_path FROM assets").fetchall()
    conn.close()
    slugs = set()
    for r in rows:
        aid = (r["asset_id"] or "").lower()
        fp = (r["file_path"] or "").lower()
        for prefix in ("ph_model_", "ph_hdri_", "local_"):
            if aid.startswith(prefix):
                slugs.add(aid[len(prefix):])
        bn = os.path.basename(fp)
        stem = os.path.splitext(bn)[0]
        for suf in ("_1k", "_2k", "_4k"):
            if stem.endswith(suf):
                stem = stem[:-len(suf)]
        if stem:
            slugs.add(stem)
    return slugs


def search_polyhaven_catalog(
    asset_type: str = "models",
    query: str = "",
    category: str = "",
    limit: int = 36,
) -> Dict[str, Any]:
    t = "hdris" if asset_type in ("hdris", "hdri", "hdri_sky") else "models"
    catalog = _get_polyhaven_catalog(t)
    installed = _installed_slug_set()

    q = (query or "").strip().lower()
    cat = (category or "").strip().lower()
    cat_counts: Dict[str, int] = {}
    matched: List[Dict[str, Any]] = []

    for slug, info in catalog.items():
        if not isinstance(info, dict):
            continue
        cats = [str(c).lower() for c in (info.get("categories") or [])]
        tags = [str(x).lower() for x in (info.get("tags") or [])]
        for c in cats:
            cat_counts[c] = cat_counts.get(c, 0) + 1

        if cat and cat not in cats:
            continue
        name = str(info.get("name") or slug)
        if q:
            hay = " ".join([slug.lower(), name.lower()] + cats + tags)
            if not all(tok in hay for tok in q.split()):
                continue

        is_inst = (slug.lower() in installed) or (slug.lower().replace("-", "_") in installed)
        matched.append({
            "slug": slug,
            "name": name,
            "asset_type": t,
            "categories": cats[:4],
            "tags": tags[:5],
            "downloads": int(info.get("download_count") or 0),
            "thumb": f"https://cdn.polyhaven.com/asset_img/thumbs/{slug}.png?height=180",
            "page_url": f"https://polyhaven.com/a/{slug}",
            "installed": is_inst,
        })

    matched.sort(key=lambda x: (-x["downloads"], x["slug"]))
    top_cats = sorted(cat_counts.items(), key=lambda kv: -kv[1])[:18]
    return {
        "ok": True,
        "asset_type": t,
        "catalog_total": len(catalog),
        "matched_total": len(matched),
        "categories": [{"name": k, "count": v} for k, v in top_cats],
        "items": matched[: max(1, min(100, int(limit)))],
        "packs": [
            {"id": pid, "title": spec["title"], "desc": f"{spec['model_count']} 模型 + {spec['hdri_count']} HDRI"}
            for pid, spec in SCENE_PACK_SPECS.items()
        ],
    }


def _install_one_item(item: Dict[str, Any], resolution: str = "1k") -> Tuple[Optional[dict], Optional[str], Optional[str]]:
    slug = str(item["slug"]).strip()
    atype = "hdris" if item.get("asset_type") in ("hdris", "hdri", "hdri_sky") else "models"
    display_name = str(item.get("name") or slug)
    res = resolution if resolution in ("1k", "2k") else "1k"

    hdri_dir = os.path.join(ASSETS_DIR, "hdri")
    model_dir = os.path.join(ASSETS_DIR, "models")
    os.makedirs(hdri_dir, exist_ok=True)
    os.makedirs(model_dir, exist_ok=True)

    try:
        meta = _http_get_json(f"https://api.polyhaven.com/files/{slug}", timeout=20)
        if atype == "hdris":
            hdri_node = meta.get("hdri", {})
            h_info = (hdri_node.get(res, {}) or hdri_node.get("1k", {}) or hdri_node.get("2k", {})).get("hdr")
            if not h_info or not h_info.get("url"):
                return None, None, f"HDRI {slug}: missing .hdr url"
            dest = os.path.join(hdri_dir, f"{slug}_{res}.hdr")
            sz = _download_file(h_info["url"], dest)
            aid = f"PH_HDRI_{slug.upper()}"
            rec = {
                "asset_id": aid,
                "category": "hdri_sky",
                "name": f"{display_name} (HDRI {res.upper()})",
                "file_path": dest,
                "license_tag": "CC0",
                "license_proof": f"PolyHaven Official CC0 1.0 (https://polyhaven.com/a/{slug}) · {round(sz / 1048576, 2)} MB",
                "allow_redistribute_source": 1,
            }
            return rec, f"{slug}_{res}.hdr", None
        else:
            gltf_node = meta.get("gltf", {})
            g_info = (gltf_node.get(res, {}) or gltf_node.get("1k", {}) or gltf_node.get("2k", {})).get("gltf")
            if not g_info or not g_info.get("url"):
                return None, None, f"Model {slug}: missing gltf url"
            mdir = os.path.join(model_dir, slug)
            os.makedirs(mdir, exist_ok=True)
            gltf_dest = os.path.join(mdir, f"{slug}_{res}.gltf")
            total_bytes = _download_file(g_info["url"], gltf_dest)
            for rel_path, inc in (g_info.get("include") or {}).items():
                if inc.get("url"):
                    inc_dest = os.path.join(mdir, rel_path)
                    total_bytes += _download_file(inc["url"], inc_dest)
            aid = f"PH_MODEL_{slug.upper()}"
            rec = {
                "asset_id": aid,
                "category": "3d_model",
                "name": f"{display_name} (PBR GLTF)",
                "file_path": gltf_dest,
                "license_tag": "CC0",
                "license_proof": f"PolyHaven Official CC0 1.0 (https://polyhaven.com/a/{slug}) · {round(total_bytes / 1048576, 2)} MB",
                "allow_redistribute_source": 1,
            }
            return rec, f"{slug}_{res}.gltf", None
    except Exception as exc:
        return None, None, f"{slug}: {exc}"


def install_polyhaven_assets(items: List[Dict[str, Any]], resolution: str = "1k") -> Dict[str, Any]:
    """Download a list of PolyHaven CC0 models/HDRIs in parallel and register into SQLite."""
    if not items:
        return {"ok": False, "error": "未指定要下载的资产项"}

    conn = get_conn()
    existing = [dict(r) for r in conn.execute("SELECT * FROM assets").fetchall()]
    conn.close()
    by_id = {a["asset_id"]: a for a in existing}

    downloaded: List[str] = []
    errors: List[str] = []

    with ThreadPoolExecutor(max_workers=min(4, len(items))) as ex:
        futs = [ex.submit(_install_one_item, it, resolution) for it in items]
        for fut in futs:
            rec, fname, err = fut.result()
            if rec:
                by_id[rec["asset_id"]] = rec
            if fname:
                downloaded.append(fname)
            if err:
                errors.append(err)

    all_assets = list(by_id.values())
    register_assets(all_assets)
    return {
        "ok": len(downloaded) > 0,
        "downloaded": downloaded,
        "downloaded_count": len(downloaded),
        "total_assets": len(all_assets),
        "errors": errors,
        "installed_items": [{"slug": it["slug"], "asset_type": it.get("asset_type", "models"), "name": it.get("name", it["slug"])} for it in items],
    }


def install_scene_pack(pack_id: str, resolution: str = "1k") -> Dict[str, Any]:
    """Dynamically pick top-downloaded uninstalled CC0 models & HDRIs for a scene domain and install them."""
    spec = SCENE_PACK_SPECS.get(pack_id)
    if not spec:
        return {"ok": False, "error": f"未知场景资产包：{pack_id}"}

    installed = _installed_slug_set()
    picked: List[Dict[str, Any]] = []

    # Pick models
    m_cat = _get_polyhaven_catalog("models")
    m_cands = []
    want_mc = set(spec["model_categories"])
    for slug, info in m_cat.items():
        if not isinstance(info, dict):
            continue
        if slug.lower() in installed:
            continue
        cats = {str(c).lower() for c in (info.get("categories") or [])}
        if cats & want_mc:
            m_cands.append((int(info.get("download_count") or 0), slug, str(info.get("name") or slug)))
    m_cands.sort(key=lambda x: -x[0])
    for _, slug, name in m_cands[: spec["model_count"]]:
        picked.append({"slug": slug, "asset_type": "models", "name": name})

    # Pick HDRIs
    h_cat = _get_polyhaven_catalog("hdris")
    h_cands = []
    want_hc = set(spec["hdri_categories"])
    for slug, info in h_cat.items():
        if not isinstance(info, dict):
            continue
        if slug.lower() in installed:
            continue
        cats = {str(c).lower() for c in (info.get("categories") or [])}
        if cats & want_hc:
            h_cands.append((int(info.get("download_count") or 0), slug, str(info.get("name") or slug)))
    h_cands.sort(key=lambda x: -x[0])
    for _, slug, name in h_cands[: spec["hdri_count"]]:
        picked.append({"slug": slug, "asset_type": "hdris", "name": name})

    if not picked:
        return {"ok": True, "downloaded": [], "downloaded_count": 0, "total_assets": len(installed), "errors": [], "message": f"{spec['title']} 内热门资产已全部入库"}

    res = install_polyhaven_assets(picked, resolution=resolution)
    res["pack_id"] = pack_id
    res["pack_title"] = spec["title"]
    return res


def fetch_polyhaven_starter_pack() -> Dict:
    """Download curated starter CC0 HDRIs and PBR 3D models and register them into SQLite."""
    items = (
        [{"slug": s, "asset_type": "hdris", "name": n} for s, n, _ in CURATED_HDRIS]
        + [{"slug": s, "asset_type": "models", "name": n} for s, n, _ in CURATED_MODELS]
    )
    return install_polyhaven_assets(items, resolution="1k")
