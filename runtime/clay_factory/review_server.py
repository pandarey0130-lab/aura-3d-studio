"""AURA Studio Production OS Backend Server (100% Real Telemetry, Real Assets, Real 6-Agent AI)."""
import json
import os
import shutil
import subprocess
import time
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Optional

from .agent_orchestrator import (
    AGENT_HUB,
    launch_mission_async,
    launch_video_replication_async,
    process_batch_async,
    revise_job_async,
    run_existing_job_async,
    stop_mission,
)
from .asset_registry import register_assets
from .cluster_manager import (
    add_or_update_remote_node,
    build_job_zip_bytes,
    dispatch_to_remote,
    get_cluster_snapshot,
    init_cluster_db,
    list_remote_nodes,
    pull_job_from_remote,
    remove_remote_node,
    stop_remote,
    sync_polyhaven_items_to_remotes,
)
from .colab_sync import get_sync_state, start_sync_async
from .config import ASSETS_DIR, EXPORTS_DIR, OUTPUTS_DIR, find_blender
from .exporter import export_approved_batch
from .llm_client import RUNTIME_AI_CONFIG, get_ai_status
from .polyhaven_fetcher import (
    fetch_polyhaven_starter_pack,
    install_polyhaven_assets,
    install_scene_pack,
    search_polyhaven_catalog,
)
from .queue_db import (
    delete_asset,
    delete_batch,
    delete_job,
    get_conn,
    get_job,
    get_stats,
    init_db,
    list_jobs,
    purge_rejected_and_failed_jobs,
    recover_zombie_running_jobs,
    set_human_review,
)
from .web_ui_html import STUDIO_HTML

VIDEO_PRIORITY = [
    "deliverable_triscreen.mp4",
    "compare_pair_vertical.mp4",
    "semantic_proxy.mp4",
    "target.mp4",
    "clay_lod2.mp4",
    "compare_clay_vertical.mp4",
    "compare_hud_vertical.mp4",
    "clay_lod0_box.mp4",
    "aux_depth.mp4",
    "aux_normal.mp4",
]

SCAN_EXTS = {
    ".glb": "3d_model",
    ".gltf": "3d_model",
    ".fbx": "3d_model",
    ".obj": "3d_model",
    ".blend": "3d_scene",
    ".hdr": "hdri_sky",
    ".exr": "hdri_sky",
}


def _attach_videos(job: dict) -> dict:
    od = job.get("output_dir") or ""
    avail = [fn for fn in VIDEO_PRIORITY if od and os.path.isfile(os.path.join(od, fn))]
    job["available_videos"] = avail
    job["playable"] = len(avail) > 0
    job["has_blend"] = bool(od and any(
        fn.endswith(".blend") for fn in (os.listdir(od) if os.path.isdir(od) else [])
    ))
    size_b = 0
    if od and os.path.isdir(od):
        try:
            for fn in os.listdir(od):
                if fn.startswith(".") or fn.startswith("_"):
                    continue
                fp = os.path.join(od, fn)
                if os.path.isfile(fp):
                    size_b += os.path.getsize(fp)
        except Exception:
            pass
    job["total_size_mb"] = round(size_b / (1024 * 1024), 2)
    r = job.get("recipe") or {}
    if not r and job.get("recipe_json"):
        try:
            r = json.loads(job["recipe_json"])
            job["recipe"] = r
        except Exception:
            r = {}
    qa = job.get("qa_report")
    if not qa and job.get("qa_report_json"):
        try:
            qa = json.loads(job["qa_report_json"])
            job["qa_report"] = qa
        except Exception:
            qa = None
    title = (
        r.get("title_cn")
        or r.get("title_zh")
        or r.get("title")
        or r.get("subject_cn")
        or job.get("archetype")
        or job.get("job_id")
    )
    job["display_title"] = str(title)
    desc_parts = []
    if r.get("scene_cn"):
        desc_parts.append(str(r["scene_cn"]))
    if r.get("camera_mode") or r.get("camera_motion"):
        desc_parts.append(str(r.get("camera_mode") or r.get("camera_motion")))
    if r.get("resolution"):
        desc_parts.append(str(r["resolution"]))
    elif r.get("width") and r.get("height"):
        desc_parts.append(f"{r['width']}x{r['height']}")
    job["display_desc"] = " · ".join(desc_parts) if desc_parts else str(job.get("batch_name") or "")
    vlm = (qa or {}).get("vlm_critic") if isinstance(qa, dict) else None
    score = None
    if isinstance(vlm, dict) and vlm.get("visual_score") is not None:
        score = vlm.get("visual_score")
    elif isinstance(qa, dict) and (qa.get("vlm_score") is not None or qa.get("score") is not None):
        score = qa.get("vlm_score") if qa.get("vlm_score") is not None else qa.get("score")
    job["display_score"] = score
    return job


def _build_pipeline_payload() -> dict:
    def _ts(v):
        try:
            return float(v or 0)
        except Exception:
            return 0.0

    all_rows = [_attach_videos(j) for j in list_jobs(status=None, batch_name=None, limit=500)]
    all_rows.sort(key=lambda j: -_ts(j.get("updated_at")))

    producing = [j for j in all_rows if j["status"] in ("RUNNING", "PENDING")]
    producing.sort(key=lambda j: (0 if j["status"] == "RUNNING" else 1, -_ts(j.get("updated_at"))))

    # Pending review: ONLY items that actually have playable video files on disk!
    pending_review = [
        j for j in all_rows
        if j["status"] in ("AUTO_QA_PASS", "AUTO_QA_FAIL") and j.get("playable")
    ]
    pending_review.sort(key=lambda j: (0 if j["status"] == "AUTO_QA_PASS" else 1, -_ts(j.get("updated_at"))))

    approved = [j for j in all_rows if j["status"] == "APPROVED" and j.get("playable")]
    approved.sort(key=lambda j: -_ts(j.get("updated_at")))

    rejected = [
        j for j in all_rows
        if j["status"] in ("REJECTED_HUMAN", "FAILED")
        or (j["status"] in ("AUTO_QA_PASS", "AUTO_QA_FAIL", "APPROVED") and not j.get("playable"))
    ]
    rejected.sort(key=lambda j: -_ts(j.get("updated_at")))

    return {
        "counts": {
            "producing": len(producing),
            "running": sum(1 for j in producing if j["status"] == "RUNNING"),
            "pending": sum(1 for j in producing if j["status"] == "PENDING"),
            "pending_review": len(pending_review),
            "approved": len(approved),
            "rejected": len(rejected),
            "total": len(all_rows),
        },
        "producing": producing,
        "pending_review": pending_review,
        "approved": approved,
        "rejected": rejected,
        "sync_state": get_sync_state(),
        "outputs_dir": OUTPUTS_DIR,
        "exports_dir": EXPORTS_DIR,
        "server_time": time.strftime("%H:%M:%S"),
    }


def _build_client_job_zip(job_id: str):
    import io
    import zipfile
    jrec = get_job(job_id)
    if not jrec:
        raise FileNotFoundError(f"找不到任务 {job_id}")
    od = jrec.get("output_dir") or ""
    if not os.path.isdir(od):
        raise FileNotFoundError(f"本地目录不存在：{od}")
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_STORED) as zf:
        for fn in sorted(os.listdir(od)):
            if fn.startswith(".") or fn.startswith("_"):
                continue
            fp = os.path.join(od, fn)
            if os.path.isfile(fp):
                zf.write(fp, f"{job_id}/{fn}")
    return buf.getvalue(), f"{job_id}_CLIENT_DELIVERY.zip"


_CACHED_BLENDER_VER: Optional[str] = None


def _get_blender_version() -> str:
    global _CACHED_BLENDER_VER
    if _CACHED_BLENDER_VER is not None:
        return _CACHED_BLENDER_VER
    try:
        out = subprocess.check_output([find_blender(), "--version"], text=True, timeout=4, stderr=subprocess.DEVNULL)
        first = (out.strip().splitlines() or ["Blender"])[0].strip()
        _CACHED_BLENDER_VER = first
    except Exception:
        _CACHED_BLENDER_VER = "Blender (未就绪)"
    return _CACHED_BLENDER_VER


def _get_nvidia_gpu() -> Optional[dict]:
    if not shutil.which("nvidia-smi"):
        return None
    try:
        out = subprocess.check_output(
            [
                "nvidia-smi",
                "--query-gpu=name,utilization.gpu,memory.used,memory.total,temperature.gpu,power.draw,power.limit,driver_version",
                "--format=csv,noheader,nounits",
            ],
            text=True,
            timeout=3,
            stderr=subprocess.DEVNULL,
        ).strip()
        if not out:
            return None
        parts = [p.strip() for p in out.splitlines()[0].split(",")]
        if len(parts) < 7:
            return None

        def _f(v: str) -> float:
            try:
                return float(v)
            except Exception:
                return 0.0

        vram_used = _f(parts[2])
        vram_total = _f(parts[3])
        return {
            "name": parts[0],
            "util_pct": round(_f(parts[1]), 1),
            "vram_used_mb": round(vram_used),
            "vram_total_mb": round(vram_total),
            "vram_used_gb": round(vram_used / 1024.0, 2),
            "vram_total_gb": round(vram_total / 1024.0, 1),
            "vram_pct": round((vram_used / vram_total * 100.0) if vram_total > 0 else 0.0, 1),
            "temp_c": round(_f(parts[4])),
            "power_w": round(_f(parts[5]), 1),
            "power_limit_w": round(_f(parts[6]), 1),
            "driver": parts[7] if len(parts) > 7 else "",
            "backend": "Cycles OptiX / CUDA",
        }
    except Exception:
        return None


def _get_active_blender_workers() -> list:
    workers = []
    try:
        out = subprocess.check_output(
            ["ps", "-eo", "pid,pcpu,pmem,etime,comm"],
            text=True,
            timeout=2,
            stderr=subprocess.DEVNULL,
        )
        for line in out.splitlines()[1:]:
            cols = line.strip().split(None, 4)
            if len(cols) >= 5 and "blender" in cols[4].lower():
                workers.append({
                    "pid": int(cols[0]),
                    "cpu_pct": float(cols[1]),
                    "mem_pct": float(cols[2]),
                    "elapsed": cols[3],
                    "comm": cols[4],
                })
    except Exception:
        pass
    return workers


_TELEMETRY_CACHE: dict = {"ts": 0.0, "data": None}


def get_real_telemetry() -> dict:
    now = time.time()
    if _TELEMETRY_CACHE["data"] is not None and (now - _TELEMETRY_CACHE["ts"]) < 4.5:
        cached = dict(_TELEMETRY_CACHE["data"])
        cached["server_time"] = time.strftime("%H:%M:%S")
        return cached
    import platform
    import socket

    sys_name = platform.system()
    is_colab = bool(os.environ.get("COLAB_RELEASE_TAG") or os.environ.get("COLAB_GPU") or os.path.isdir("/content/sample_data"))
    cpu_cores = os.cpu_count() or 1
    chip = platform.processor() or platform.machine()
    ram_total_gb = 0.0
    ram_used_gb = 0.0

    if sys_name == "Darwin":
        try:
            chip = subprocess.check_output(["sysctl", "-n", "machdep.cpu.brand_string"], text=True, timeout=2).strip()
            total_bytes = int(subprocess.check_output(["sysctl", "-n", "hw.memsize"], text=True, timeout=2).strip())
            ram_total_gb = round(total_bytes / (1024 ** 3), 1)
            vm = subprocess.check_output(["vm_stat"], text=True, timeout=2)
            page_size = 16384
            for ln in vm.splitlines():
                if "page size of" in ln:
                    page_size = int(ln.split("page size of")[1].split("bytes")[0].strip())
                    break
            pages = {}
            for ln in vm.splitlines():
                if ":" in ln:
                    k, v = ln.split(":", 1)
                    v = v.strip().rstrip(".")
                    if v.isdigit():
                        pages[k.strip()] = int(v)
            used_pages = (
                pages.get("Pages active", 0)
                + pages.get("Pages wired down", 0)
                + pages.get("Pages occupied by compressor", 0)
            )
            ram_used_gb = round((used_pages * page_size) / (1024 ** 3), 1)
        except Exception:
            pass
    else:
        try:
            if os.path.isfile("/proc/cpuinfo"):
                with open("/proc/cpuinfo", "r", encoding="utf-8", errors="ignore") as f:
                    for ln in f:
                        if ln.lower().startswith("model name"):
                            chip = ln.split(":", 1)[1].strip()
                            break
            if os.path.isfile("/proc/meminfo"):
                mem = {}
                with open("/proc/meminfo", "r", encoding="utf-8", errors="ignore") as f:
                    for ln in f:
                        if ":" in ln:
                            k, v = ln.split(":", 1)
                            tok = v.strip().split()
                            if tok and tok[0].isdigit():
                                mem[k.strip()] = int(tok[0])  # kB
                tot_kb = mem.get("MemTotal", 0)
                avail_kb = mem.get("MemAvailable", mem.get("MemFree", 0))
                if tot_kb > 0:
                    ram_total_gb = round(tot_kb / (1024 ** 2), 1)
                    ram_used_gb = round((tot_kb - avail_kb) / (1024 ** 2), 1)
        except Exception:
            pass

    gpu = _get_nvidia_gpu()
    if gpu is None and sys_name == "Darwin":
        gpu = {
            "name": f"{chip} GPU",
            "util_pct": None,
            "vram_used_mb": None,
            "vram_total_mb": None,
            "vram_used_gb": ram_used_gb,
            "vram_total_gb": ram_total_gb,
            "vram_pct": round((ram_used_gb / ram_total_gb * 100.0) if ram_total_gb > 0 else 0.0, 1),
            "temp_c": None,
            "power_w": None,
            "power_limit_w": None,
            "driver": "Apple Unified Memory",
            "backend": "Apple Metal / EEVEE",
        }

    usage = shutil.disk_usage(OUTPUTS_DIR if os.path.exists(OUTPUTS_DIR) else "/")
    disk_total_gb = round(usage.total / (1024 ** 3), 1)
    disk_free_gb = round(usage.free / (1024 ** 3), 1)
    disk_used_gb = round(usage.used / (1024 ** 3), 1)
    disk_pct = round((usage.used / usage.total * 100.0) if usage.total > 0 else 0.0, 1)
    ram_pct = round((ram_used_gb / ram_total_gb * 100.0) if ram_total_gb > 0 else 0.0, 1)

    if hasattr(os, "getloadavg"):
        l1, l5, l15 = os.getloadavg()
        load_1m = f"{l1:.2f}"
        load_5m = f"{l5:.2f}"
        cpu_util_est = min(100.0, round((l1 / max(1, cpu_cores)) * 100.0, 1))
    else:
        load_1m, load_5m, cpu_util_est = "-", "-", 0.0

    workers = _get_active_blender_workers()
    default_engine = os.environ.get("AURA_DEFAULT_ENGINE") or ("CYCLES" if (gpu and sys_name != "Darwin") else "BLENDER_EEVEE")
    env_label = "Google Colab NVIDIA GPU" if (is_colab and gpu) else ("Google Colab Linux" if is_colab else ("macOS 本地工作站" if sys_name == "Darwin" else "Linux 渲染节点"))

    res = {
        "env_label": env_label,
        "is_colab": is_colab,
        "hostname": socket.gethostname(),
        "os_name": f"{sys_name} {platform.machine()}",
        "chip": gpu["name"] if (gpu and sys_name != "Darwin") else chip,
        "cpu_model": chip,
        "cpu_cores": cpu_cores,
        "cpu_util_est": cpu_util_est,
        "ram_gb": round(ram_total_gb),
        "ram_total_gb": ram_total_gb,
        "ram_used_gb": ram_used_gb,
        "ram_pct": ram_pct,
        "gpu": gpu,
        "disk_free_gb": disk_free_gb,
        "disk_used_gb": disk_used_gb,
        "disk_total_gb": disk_total_gb,
        "disk_pct": disk_pct,
        "output_dir": OUTPUTS_DIR,
        "load_1m": load_1m,
        "load_5m": load_5m,
        "blender_version": _get_blender_version(),
        "default_engine": default_engine,
        "blender_active": len(workers) > 0,
        "blender_workers": workers,
        "server_time": time.strftime("%H:%M:%S"),
    }
    _TELEMETRY_CACHE["ts"] = time.time()
    _TELEMETRY_CACHE["data"] = res
    return res


def get_latest_rendered_job() -> Optional[dict]:
    conn = get_conn()
    row = conn.execute(
        "SELECT * FROM jobs WHERE status IN ('AUTO_QA_PASS','APPROVED','AUTO_QA_FAIL','REJECTED_HUMAN') ORDER BY updated_at DESC LIMIT 1"
    ).fetchone()
    conn.close()
    if not row:
        return None
    d = dict(row)
    d["recipe"] = json.loads(d["recipe_json"])
    d["qa_report"] = json.loads(d["qa_report_json"]) if d["qa_report_json"] else None
    return _attach_videos(d)


def get_batch_breakdown():
    conn = get_conn()
    rows = conn.execute(
        """
        SELECT batch_name,
               COUNT(*) as total,
               SUM(CASE WHEN status='PENDING' THEN 1 ELSE 0 END) as pending,
               SUM(CASE WHEN status='RUNNING' THEN 1 ELSE 0 END) as running,
               SUM(CASE WHEN status='AUTO_QA_PASS' THEN 1 ELSE 0 END) as auto_pass,
               SUM(CASE WHEN status='APPROVED' THEN 1 ELSE 0 END) as approved,
               SUM(CASE WHEN status IN ('AUTO_QA_FAIL','FAILED','REJECTED_HUMAN') THEN 1 ELSE 0 END) as failed
        FROM jobs
        GROUP BY batch_name
        ORDER BY MAX(updated_at) DESC
        """
    ).fetchall()
    asset_cnt = conn.execute("SELECT COUNT(*) as c FROM assets").fetchone()["c"]
    conn.close()
    return [dict(r) for r in rows], asset_cnt


def scan_directory_assets(directory: str, license_tag: str) -> dict:
    if not os.path.isdir(directory):
        return {"ok": False, "error": f"目录不存在：{directory}"}
    conn = get_conn()
    existing = [dict(r) for r in conn.execute("SELECT * FROM assets").fetchall()]
    conn.close()
    by_path = {a["file_path"] for a in existing}
    added = 0
    for root, _, files in os.walk(directory):
        for fn in sorted(files):
            if fn.startswith("."):
                continue
            ext = os.path.splitext(fn)[1].lower()
            if ext not in SCAN_EXTS:
                continue
            fp = os.path.join(root, fn)
            if fp in by_path:
                continue
            stem = os.path.splitext(fn)[0].upper().replace(" ", "_")[:36]
            existing.append({
                "asset_id": f"LOCAL_{stem}",
                "category": SCAN_EXTS[ext],
                "name": fn,
                "file_path": fp,
                "license_tag": license_tag,
                "license_proof": f"本地目录扫描入库 ({round(os.path.getsize(fp)/1048576, 2)} MB)",
                "allow_redistribute_source": 1 if license_tag in ("CC0", "CUSTOM_OWNED") else 0,
            })
            by_path.add(fp)
            added += 1
    if added > 0:
        register_assets(existing)
    return {"ok": True, "added": added, "total": len(existing)}


class StudioHandler(BaseHTTPRequestHandler):
    def _send_json(self, obj, code=200):
        raw = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def _serve_file(self, fpath: str, content_type: str, download_name: Optional[str] = None):
        if not os.path.isfile(fpath):
            self.send_error(404)
            return
        st = os.stat(fpath)
        file_size = st.st_size
        etag = f'"{int(st.st_mtime)}-{file_size}"'
        if not download_name and self.headers.get("If-None-Match") == etag and not self.headers.get("Range"):
            self.send_response(304)
            self.send_header("ETag", etag)
            self.send_header("Cache-Control", "public, max-age=300")
            self.end_headers()
            return
        range_hdr = self.headers.get("Range")
        try:
            if range_hdr and range_hdr.startswith("bytes="):
                parts = range_hdr.replace("bytes=", "").split("-")
                start = int(parts[0]) if parts[0] else 0
                end = int(parts[1]) if len(parts) > 1 and parts[1] else file_size - 1
                end = min(end, file_size - 1)
                if start >= file_size or start > end:
                    self.send_response(416)
                    self.send_header("Content-Range", f"bytes */{file_size}")
                    self.end_headers()
                    return
                length = end - start + 1
                self.send_response(206)
                self.send_header("Content-Type", content_type)
                self.send_header("Accept-Ranges", "bytes")
                self.send_header("Cache-Control", "public, max-age=300")
                self.send_header("ETag", etag)
                self.send_header("Content-Range", f"bytes {start}-{end}/{file_size}")
                self.send_header("Content-Length", str(length))
                self.end_headers()
                with open(fpath, "rb") as fp:
                    fp.seek(start)
                    rem = length
                    while rem > 0:
                        chunk = fp.read(min(512 * 1024, rem))
                        if not chunk:
                            break
                        self.wfile.write(chunk)
                        rem -= len(chunk)
            else:
                self.send_response(200)
                self.send_header("Content-Type", content_type)
                self.send_header("Accept-Ranges", "bytes")
                self.send_header("Cache-Control", "public, max-age=300")
                self.send_header("ETag", etag)
                self.send_header("Content-Length", str(file_size))
                if download_name:
                    self.send_header("Content-Disposition", f'attachment; filename="{urllib.parse.quote(download_name)}"')
                self.end_headers()
                with open(fpath, "rb") as fp:
                    while True:
                        chunk = fp.read(512 * 1024)
                        if not chunk:
                            break
                        self.wfile.write(chunk)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def _check_worker_auth(self, qs: dict) -> bool:
        expected = os.environ.get("AURA_WORKER_TOKEN", "").strip()
        if not expected:
            return True
        host_hdr = (self.headers.get("Host") or "").lower()
        is_tunnel = bool(
            self.headers.get("CF-Connecting-IP")
            or "trycloudflare.com" in host_hdr
            or "ngrok" in host_hdr
        )
        if not is_tunnel:
            return True
        provided = (self.headers.get("X-Aura-Token") or (qs.get("token") or [""])[0]).strip()
        if provided != expected:
            self._send_json({"ok": False, "error": "Unauthorized worker token"}, code=401)
            return False
        return True

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        qs = urllib.parse.parse_qs(parsed.query)
        if not self._check_worker_auth(qs):
            return

        if parsed.path == "/":
            raw = STUDIO_HTML.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        elif parsed.path == "/api/telemetry":
            self._send_json(get_real_telemetry())

        elif parsed.path == "/api/cluster/status":
            snap_ag = AGENT_HUB.snapshot()
            snap_ag["ai_status"] = get_ai_status()
            snap_ag["latest_job"] = get_latest_rendered_job()
            batches, asset_cnt = get_batch_breakdown()
            ov = {"stats": get_stats(), "batches": batches, "asset_count": asset_cnt}
            self._send_json(get_cluster_snapshot(get_real_telemetry(), snap_ag, ov))

        elif parsed.path == "/api/worker/job_bundle":
            b = (qs.get("batch") or [""])[0]
            jid = (qs.get("job_id") or [""])[0]
            if any(".." in x or "/" in x for x in (b, jid)) or not jid:
                self._send_json({"ok": False, "error": "Invalid job"}, code=400)
                return
            try:
                raw_zip, _ = build_job_zip_bytes(b, jid)
                self.send_response(200)
                self.send_header("Content-Type", "application/zip")
                self.send_header("Content-Length", str(len(raw_zip)))
                self.end_headers()
                self.wfile.write(raw_zip)
            except Exception as e:
                self._send_json({"ok": False, "error": str(e)}, code=404)

        elif parsed.path == "/api/agents/state":
            snap = AGENT_HUB.snapshot()
            snap["ai_status"] = get_ai_status()
            snap["latest_job"] = get_latest_rendered_job()
            self._send_json(snap)

        elif parsed.path == "/api/overview":
            batches, asset_cnt = get_batch_breakdown()
            self._send_json({"stats": get_stats(), "batches": batches, "asset_count": asset_cnt, "assets_dir": ASSETS_DIR})

        elif parsed.path == "/api/pipeline":
            self._send_json(_build_pipeline_payload())

        elif parsed.path == "/api/cluster/sync_state":
            self._send_json(get_sync_state())

        elif parsed.path == "/api/export/job_zip":
            jid = (qs.get("job_id") or [""])[0]
            if not jid or ".." in jid or "/" in jid:
                self._send_json({"ok": False, "error": "Invalid job_id"}, code=400)
                return
            try:
                raw_zip, dl_name = _build_client_job_zip(jid)
                self.send_response(200)
                self.send_header("Content-Type", "application/zip")
                self.send_header("Content-Disposition", f'attachment; filename="{urllib.parse.quote(dl_name)}"')
                self.send_header("Content-Length", str(len(raw_zip)))
                self.end_headers()
                self.wfile.write(raw_zip)
            except Exception as e:
                self._send_json({"ok": False, "error": str(e)}, code=404)

        elif parsed.path == "/api/jobs":
            st = (qs.get("status") or ["ALL"])[0]
            b = (qs.get("batch") or [""])[0] or None
            def _ts_num(v):
                try:
                    return float(v or 0)
                except Exception:
                    return 0.0
            if st == "NEEDS_REVIEW":
                rows = list_jobs(status=None, batch_name=b, limit=200)
                rows = [j for j in rows if j["status"] in ("AUTO_QA_PASS", "AUTO_QA_FAIL")]
                rows.sort(key=lambda j: (0 if j["status"] == "AUTO_QA_PASS" else 1, -_ts_num(j.get("updated_at"))))
            elif st == "ALL":
                rows = list_jobs(status=None, batch_name=b, limit=200)
                rank = {"AUTO_QA_PASS": 0, "AUTO_QA_FAIL": 1, "APPROVED": 2, "REJECTED_HUMAN": 3, "PENDING": 4, "FAILED": 5}
                rows.sort(key=lambda j: (rank.get(j["status"], 9), -_ts_num(j.get("updated_at"))))
            else:
                rows = list_jobs(status=st, batch_name=b, limit=200)
            self._send_json([_attach_videos(j) for j in rows])

        elif parsed.path == "/api/job_file":
            b = (qs.get("batch") or [""])[0]
            jid = (qs.get("job_id") or [""])[0]
            fn = (qs.get("file") or [""])[0]
            if any(".." in x or "/" in x for x in (b, jid, fn)) or fn not in (
                "ai_scene_code.py", "description.json", "qa_report.json",
                "WHITEBOX_ACCEPTANCE_CHECKLIST.md", "skeleton_4d.json",
            ):
                self._send_json({"ok": False, "error": "Forbidden file"}, code=403)
                return
            jrec = get_job(jid) if jid else None
            base_dir = (jrec.get("output_dir") if jrec else None) or os.path.join(OUTPUTS_DIR, b, jid)
            fp = os.path.join(base_dir, fn)
            if not os.path.isfile(fp):
                self._send_json({"ok": False, "error": "Not found"})
                return
            with open(fp, "r", encoding="utf-8") as f:
                self._send_json({"ok": True, "content": f.read()})

        elif parsed.path == "/api/assets":
            conn = get_conn()
            rows = []
            for r in conn.execute("SELECT * FROM assets ORDER BY created_at DESC").fetchall():
                d = dict(r)
                fp = d.get("file_path") or ""
                d["file_exists"] = fp.startswith("builtin://") or os.path.isfile(fp)
                rows.append(d)
            conn.close()
            self._send_json(rows)

        elif parsed.path == "/api/assets/polyhaven/search":
            atype = (qs.get("type") or ["models"])[0]
            q = (qs.get("q") or [""])[0]
            cat = (qs.get("cat") or [""])[0]
            lim = int((qs.get("limit") or ["36"])[0])
            try:
                self._send_json(search_polyhaven_catalog(asset_type=atype, query=q, category=cat, limit=lim))
            except Exception as e:
                self._send_json({"ok": False, "error": f"查询 PolyHaven 目录失败：{e}"}, code=502)

        elif parsed.path == "/api/exports":
            os.makedirs(EXPORTS_DIR, exist_ok=True)
            items = []
            for fn in sorted(os.listdir(EXPORTS_DIR), reverse=True):
                if fn.endswith(".zip"):
                    fp = os.path.join(EXPORTS_DIR, fn)
                    items.append({
                        "name": fn,
                        "size_mb": round(os.path.getsize(fp) / (1024 * 1024), 2),
                        "mtime": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(os.path.getmtime(fp))),
                    })
            self._send_json(items)

        elif parsed.path.startswith("/video/"):
            parts = [urllib.parse.unquote(p) for p in parsed.path.split("/")[2:]]
            if len(parts) != 3 or any(".." in p or "/" in p for p in parts):
                self.send_error(403)
                return
            b, jid, fn = parts
            jrec = get_job(jid) if jid else None
            base_dir = (jrec.get("output_dir") if jrec and jrec.get("output_dir") else None) or os.path.join(OUTPUTS_DIR, b, jid)
            fpath = os.path.join(base_dir, fn)
            if not os.path.isfile(fpath):
                fpath = os.path.join(OUTPUTS_DIR, b, jid, fn)
            self._serve_file(fpath, "video/mp4")

        elif parsed.path.startswith("/download/"):
            fn = urllib.parse.unquote(parsed.path[len("/download/"):])
            if ".." in fn or "/" in fn or not fn.endswith(".zip"):
                self.send_error(403)
                return
            self._serve_file(os.path.join(EXPORTS_DIR, fn), "application/zip", download_name=fn)

        else:
            self.send_error(404)

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        qs = urllib.parse.parse_qs(parsed.query)
        if not self._check_worker_auth(qs):
            return
        length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(length).decode("utf-8") if length > 0 else "{}"
        payload = json.loads(body) if body else {}

        try:
            if parsed.path == "/api/agents/launch":
                target_node = (payload.get("target_node") or "local").strip()
                if target_node == "auto":
                    # Auto-pick an online idle remote GPU worker if available, else local
                    snap_ag = AGENT_HUB.snapshot()
                    snap_ag["ai_status"] = get_ai_status()
                    snap_ag["latest_job"] = get_latest_rendered_job()
                    batches, asset_cnt = get_batch_breakdown()
                    cl = get_cluster_snapshot(get_real_telemetry(), snap_ag, {"stats": get_stats(), "batches": batches, "asset_count": asset_cnt})
                    picked = "local"
                    for n in cl["nodes"]:
                        if not n["is_local"] and n["online"] and not (n.get("agents") or {}).get("running"):
                            picked = n["node_id"]
                            break
                    target_node = picked

                if target_node != "local":
                    res = dispatch_to_remote(target_node, payload)
                    if res.get("ok"):
                        AGENT_HUB.log(
                            "director_agent",
                            "info",
                            f"已通过总控调度至远程节点 · {res.get('dispatched_node', target_node)}",
                            f"指令：{payload.get('brief', '')[:120]}\n批次：{payload.get('batch_name')} | 画幅：{payload.get('resolution')} | 时长：{payload.get('duration_sec')}s | 引擎：{payload.get('engine')}",
                        )
                    self._send_json(res)
                    return

                req_eng = payload.get("engine") or os.environ.get("AURA_DEFAULT_ENGINE", "BLENDER_EEVEE")
                if os.environ.get("AURA_DEFAULT_ENGINE") == "CYCLES" and not os.environ.get("DISPLAY"):
                    req_eng = "CYCLES"
                res = launch_mission_async(
                    brief=payload["brief"],
                    batch_name=payload.get("batch_name", "WM_AI_STUDIO"),
                    count=int(payload.get("count", 1)),
                    resolution=payload.get("resolution", "640x360"),
                    duration_sec=float(payload.get("duration_sec", 1.5)),
                    engine=req_eng,
                    preferred_hdri_id=payload.get("preferred_hdri_id", "AUTO"),
                    master_scene_id=payload.get("master_scene_id", "AUTO"),
                )
                self._send_json(res)

            elif parsed.path == "/api/video2clay/run":
                import base64 as _b64
                src_path = (payload.get("video_path") or "").strip()
                if not src_path and payload.get("data_b64"):
                    up_dir = os.path.join(OUTPUTS_DIR, "_ref_uploads")
                    os.makedirs(up_dir, exist_ok=True)
                    raw_fn = os.path.basename(payload.get("filename") or "ref_video.mp4")
                    safe_fn = "".join(c if c.isalnum() or c in "._-" else "_" for c in raw_fn)
                    if not safe_fn.lower().endswith((".mp4", ".mov", ".mkv", ".webm")):
                        safe_fn += ".mp4"
                    src_path = os.path.join(up_dir, f"{int(time.time())}_{safe_fn}")
                    with open(src_path, "wb") as wf:
                        wf.write(_b64.b64decode(payload["data_b64"]))
                if not src_path or not os.path.isfile(src_path):
                    self._send_json({"ok": False, "error": "请上传参考视频（.mp4/.mov）或提供有效的本地视频绝对路径"}, code=400)
                    return
                res = launch_video_replication_async(
                    video_path=src_path,
                    batch_name=(payload.get("batch_name") or "WB_VIDEO_REPLIC").strip(),
                    fps=max(12, min(30, int(payload.get("fps", 24)))),
                    max_width=max(480, min(1280, int(payload.get("max_width", 960)))),
                    max_duration_sec=max(1.5, min(12.0, float(payload.get("max_duration_sec", 5.0)))),
                    crop_top_half=bool(payload.get("crop_top_half", False)),
                    engine=(payload.get("engine") or "BLENDER_EEVEE").strip(),
                )
                self._send_json(res)

            elif parsed.path == "/api/cluster/add":
                res = add_or_update_remote_node(
                    pairing_code=payload.get("pairing_code", ""),
                    url=payload.get("url", ""),
                    token=payload.get("token", ""),
                    name=payload.get("name", ""),
                )
                self._send_json(res)

            elif parsed.path == "/api/cluster/remove":
                self._send_json(remove_remote_node(payload["node_id"]))

            elif parsed.path == "/api/cluster/stop":
                nid = payload.get("node_id", "local")
                self._send_json(stop_mission() if nid == "local" else stop_remote(nid))

            elif parsed.path == "/api/cluster/pull_job":
                res = pull_job_from_remote(
                    node_id=payload["node_id"],
                    batch_name=payload["batch_name"],
                    job_id=payload["job_id"],
                )
                if res.get("ok"):
                    AGENT_HUB.log(
                        "annotator_agent",
                        "info",
                        f"已从云端拉取成片到本地 SSD · {res['job_id']}",
                        f"共提取 {res['files_extracted']} 个文件（{res['size_mb']} MB）→ {res['local_dir']}",
                        job_id=res["job_id"],
                    )
                self._send_json(res)

            elif parsed.path == "/api/agents/stop":
                self._send_json(stop_mission())

            elif parsed.path == "/api/jobs/revise":
                self._send_json(revise_job_async(payload["job_id"], payload["feedback"]))

            elif parsed.path == "/api/jobs/run":
                self._send_json(run_existing_job_async(payload["job_id"]))

            elif parsed.path == "/api/batches/process":
                self._send_json(process_batch_async(payload.get("batch_name") or None, include_failed=bool(payload.get("include_failed", True))))

            elif parsed.path == "/api/assets/fetch_cc0":
                self._send_json(fetch_polyhaven_starter_pack())

            elif parsed.path == "/api/assets/polyhaven/install":
                res_q = payload.get("resolution", "1k")
                if payload.get("pack"):
                    out = install_scene_pack(payload["pack"], resolution=res_q)
                else:
                    out = install_polyhaven_assets(payload.get("items") or [], resolution=res_q)
                if out.get("ok") and payload.get("sync_remotes") and out.get("installed_items"):
                    out["remote_sync"] = sync_polyhaven_items_to_remotes(out["installed_items"], resolution=res_q)
                self._send_json(out)

            elif parsed.path == "/api/assets/upload":
                import base64
                fname = os.path.basename((payload.get("filename") or "").strip())
                ext = os.path.splitext(fname)[1].lower()
                if not fname or ext not in SCAN_EXTS:
                    self._send_json({"ok": False, "error": f"不支持的格式：{ext}，支持 {', '.join(sorted(SCAN_EXTS))}"}, code=400)
                    return
                lic = payload.get("license_tag", "CUSTOM_OWNED")
                raw = base64.b64decode(payload["data_b64"])
                sub = "hdri" if SCAN_EXTS[ext] == "hdri_sky" else "custom_models"
                dest_dir = os.path.join(ASSETS_DIR, sub)
                os.makedirs(dest_dir, exist_ok=True)
                dest = os.path.join(dest_dir, fname)
                with open(dest, "wb") as f:
                    f.write(raw)
                scan_res = scan_directory_assets(dest_dir, lic)
                scan_res["saved_path"] = dest
                scan_res["size_mb"] = round(len(raw) / (1024 * 1024), 2)
                self._send_json(scan_res)

            elif parsed.path == "/api/ai/config":
                if payload.get("api_key_override") is not None:
                    raw_k = str(payload.get("api_key_override") or "").strip()
                    if raw_k:
                        if any(ch.isspace() or ord(ch) < 32 for ch in raw_k) or len(raw_k) < 20:
                            self._send_json({"ok": False, "error": "密钥格式无效：不能包含空格、换行或命令行文本，请粘贴纯 Gemini API Key。"}, code=400)
                            return
                        RUNTIME_AI_CONFIG["api_key_override"] = raw_k
                if payload.get("model"):
                    RUNTIME_AI_CONFIG["model"] = payload["model"]
                    RUNTIME_AI_CONFIG["vision_model"] = payload["model"]
                self._send_json({"ok": True, "ai_status": get_ai_status()})

            elif parsed.path == "/api/jobs/delete":
                ok = delete_job(payload["job_id"], remove_files=bool(payload.get("remove_files", True)))
                self._send_json({"ok": ok})

            elif parsed.path == "/api/jobs/purge_waste":
                cnt = purge_rejected_and_failed_jobs(remove_files=True)
                self._send_json({"ok": True, "deleted": cnt})

            elif parsed.path == "/api/assets/delete":
                ok = delete_asset(payload["asset_id"])
                self._send_json({"ok": ok})

            elif parsed.path == "/api/review":
                jid = (payload.get("job_id") or "").strip()
                dec = (payload.get("decision") or "").strip()
                if not jid or dec not in ("APPROVED", "REJECTED_HUMAN", "AUTO_QA_PASS", "PENDING"):
                    self._send_json({"ok": False, "error": f"无效的审核参数：{jid} / {dec}"}, code=400)
                    return
                if dec == "AUTO_QA_PASS":
                    conn = get_conn()
                    with conn:
                        conn.execute(
                            "UPDATE jobs SET status='AUTO_QA_PASS', human_reviewer=NULL, reject_reason='', updated_at=? WHERE job_id=?",
                            (time.time(), jid),
                        )
                    conn.close()
                else:
                    set_human_review(
                        job_id=jid,
                        decision=dec,
                        reject_reason=payload.get("reject_reason", ""),
                    )
                jrec = get_job(jid)
                self._send_json({
                    "ok": True,
                    "job_id": jid,
                    "decision": dec,
                    "new_status": jrec["status"] if jrec else dec,
                    "counts": _build_pipeline_payload()["counts"],
                })

            elif parsed.path == "/api/open_folder":
                import platform as _plat
                target = ""
                if payload.get("job_id"):
                    jrec = get_job(payload["job_id"])
                    if jrec and jrec.get("output_dir") and os.path.isdir(jrec["output_dir"]):
                        target = jrec["output_dir"]
                elif payload.get("export_file"):
                    fn = os.path.basename(payload["export_file"])
                    fp = os.path.join(EXPORTS_DIR, fn)
                    if os.path.isfile(fp):
                        target = fp
                elif payload.get("scope") == "exports":
                    os.makedirs(EXPORTS_DIR, exist_ok=True)
                    target = EXPORTS_DIR
                elif payload.get("scope") == "outputs":
                    os.makedirs(OUTPUTS_DIR, exist_ok=True)
                    target = OUTPUTS_DIR
                if not target or not os.path.exists(target):
                    self._send_json({"ok": False, "error": "目标文件夹不存在"}, code=404)
                    return
                if _plat.system() == "Darwin":
                    if os.path.isfile(target):
                        subprocess.Popen(["open", "-R", target])
                    else:
                        subprocess.Popen(["open", target])
                    self._send_json({"ok": True, "path": target})
                else:
                    self._send_json({"ok": True, "path": target, "note": "请在文件管理器中打开此路径"})

            elif parsed.path == "/api/cluster/sync_all":
                nid = (payload.get("node_id") or "").strip()
                if not nid:
                    remotes = list_remote_nodes()
                    nid = remotes[-1]["node_id"] if remotes else ""
                if not nid:
                    self._send_json({"ok": False, "error": "尚未绑定远程 Colab GPU 节点"}, code=400)
                    return
                self._send_json(start_sync_async(nid))

            elif parsed.path == "/api/assets/scan":
                self._send_json(scan_directory_assets(payload.get("directory", ASSETS_DIR), payload.get("license_tag", "CC0")))

            elif parsed.path == "/api/batches/delete":
                n = delete_batch(payload["batch_name"], remove_files=bool(payload.get("remove_files", False)))
                self._send_json({"ok": True, "deleted": n})

            elif parsed.path == "/api/export":
                self._send_json(export_approved_batch(batch_name=payload.get("batch_name")))

            else:
                self.send_error(404)
        except Exception as exc:
            self._send_json({"ok": False, "error": str(exc)}, code=400)

    def log_message(self, fmt, *args):
        return


class _ReuseThreadingHTTPServer(ThreadingHTTPServer):
    allow_reuse_address = True


_ACTIVE_HTTP_SERVER: Optional[ThreadingHTTPServer] = None


def stop_review_server():
    global _ACTIVE_HTTP_SERVER
    if _ACTIVE_HTTP_SERVER is not None:
        try:
            _ACTIVE_HTTP_SERVER.shutdown()
            _ACTIVE_HTTP_SERVER.server_close()
        except Exception:
            pass
        _ACTIVE_HTTP_SERVER = None


def start_review_server(host: str = "127.0.0.1", port: int = 8765):
    global _ACTIVE_HTTP_SERVER
    from .asset_registry import init_default_registry
    stop_review_server()
    init_db()
    recovered = recover_zombie_running_jobs()
    if recovered:
        print(f"[AURA Studio] Recovered {recovered} zombie RUNNING job(s) -> FAILED", flush=True)
    init_cluster_db()
    os.makedirs(ASSETS_DIR, exist_ok=True)
    # Auto-register starter & bundled CC0 3D models / HDRIs on first boot on any machine
    conn = get_conn()
    cnt = conn.execute("SELECT COUNT(*) as c FROM assets").fetchone()["c"]
    conn.close()
    if cnt == 0:
        init_default_registry()
    scan_directory_assets(ASSETS_DIR, "CC0")
    srv = _ReuseThreadingHTTPServer((host, port), StudioHandler)
    _ACTIVE_HTTP_SERVER = srv
    print(f"[AURA Studio] Apple-Pro Production OS running at http://{host}:{port}", flush=True)
    srv.serve_forever()
