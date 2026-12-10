"""Fast Parallel Colab -> Local SSD Video & Metadata Sync Engine."""
import json
import os
import threading
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Any, Dict, List, Optional

from .config import OUTPUTS_DIR
from .net_utils import open_url
from .queue_db import get_conn

SYNC_VIDEOS = [
    "compare_pair_vertical.mp4",
    "target.mp4",
    "semantic_proxy.mp4",
    "clay_lod2.mp4",
    "aux_depth.mp4",
    "aux_normal.mp4",
]
SYNC_JSONS = ["qa_report.json", "description.json", "WHITEBOX_ACCEPTANCE_CHECKLIST.md"]

_SYNC_STATE: Dict[str, Any] = {
    "running": False,
    "node_id": "",
    "node_name": "",
    "total": 0,
    "done": 0,
    "synced_new": 0,
    "skipped": 0,
    "failed": 0,
    "current_job": "",
    "message": "待命",
    "updated_at": 0.0,
}
_SYNC_LOCK = threading.Lock()


def get_sync_state() -> Dict[str, Any]:
    with _SYNC_LOCK:
        return dict(_SYNC_STATE)


def _download_file(url: str, dest: str, token: str = "", timeout: float = 25.0) -> bool:
    if os.path.isfile(dest) and os.path.getsize(dest) > 4096:
        return True
    headers = {"User-Agent": "AURA-Studio-Sync/1.0"}
    if token:
        headers["X-Aura-Token"] = token
    req = urllib.request.Request(url, headers=headers, method="GET")
    try:
        with open_url(req, timeout=timeout) as resp:
            raw = resp.read()
        if len(raw) < 128:
            return False
        tmp = dest + ".tmp"
        with open(tmp, "wb") as f:
            f.write(raw)
        os.replace(tmp, dest)
        return True
    except Exception:
        return False


def _sync_single_job(node_url: str, node_name: str, token: str, job: dict) -> Dict[str, Any]:
    jid = job["job_id"]
    bname = job["batch_name"]
    avail = job.get("available_videos") or SYNC_VIDEOS
    wanted = [fn for fn in SYNC_VIDEOS if fn in avail]
    if not wanted:
        wanted = list(avail[:4])

    local_dir = os.path.join(OUTPUTS_DIR, bname, jid)
    # Check if already completely synced locally
    already_all = bool(wanted) and os.path.isdir(local_dir) and all(
        os.path.isfile(os.path.join(local_dir, fn)) and os.path.getsize(os.path.join(local_dir, fn)) > 4096
        for fn in wanted
    )
    ok_vids = 0
    if not already_all:
        for fn in wanted:
            vurl = f"{node_url}/video/{urllib.parse.quote(bname)}/{urllib.parse.quote(jid)}/{urllib.parse.quote(fn)}"
            os.makedirs(local_dir, exist_ok=True)
            if _download_file(vurl, os.path.join(local_dir, fn), token=token, timeout=60.0):
                ok_vids += 1
        if ok_vids == 0:
            try:
                if os.path.isdir(local_dir) and not os.listdir(local_dir):
                    os.rmdir(local_dir)
            except Exception:
                pass
            return {"ok": False, "job_id": jid, "skipped": False}
        # Pull lightweight metadata JSONs too (best effort)
        for fn in SYNC_JSONS:
            dst = os.path.join(local_dir, fn)
            if os.path.isfile(dst):
                continue
            furl = f"{node_url}/api/job_file?{urllib.parse.urlencode({'batch': bname, 'job_id': jid, 'file': fn})}"
            try:
                headers = {"User-Agent": "AURA-Studio-Sync/1.0"}
                if token:
                    headers["X-Aura-Token"] = token
                with open_url(urllib.request.Request(furl, headers=headers), timeout=15.0) as resp:
                    d = json.loads(resp.read().decode("utf-8"))
                if d.get("ok") and d.get("content"):
                    with open(dst, "w", encoding="utf-8") as wf:
                        wf.write(d["content"])
            except Exception:
                pass
    else:
        ok_vids = len(wanted)

    if ok_vids == 0:
        return {"ok": False, "job_id": jid, "skipped": False}

    # Upsert into local SQLite WITHOUT overwriting local APPROVED/REJECTED_HUMAN decisions!
    now = time.time()
    conn = get_conn()
    try:
        existing = conn.execute("SELECT status, human_reviewer, reject_reason FROM jobs WHERE job_id = ?", (jid,)).fetchone()
        keep_status = existing["status"] if (existing and existing["status"] in ("APPROVED", "REJECTED_HUMAN")) else job.get("status", "AUTO_QA_PASS")
        keep_rev = existing["human_reviewer"] if existing else job.get("human_reviewer")
        keep_rej = existing["reject_reason"] if existing else job.get("reject_reason")
        recipe_json = job.get("recipe_json") or json.dumps(job.get("recipe") or {}, ensure_ascii=False)
        qa_json = job.get("qa_report_json") or (json.dumps(job.get("qa_report"), ensure_ascii=False) if job.get("qa_report") else None)
        with conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO jobs (
                    job_id, batch_name, tier, archetype, fingerprint, recipe_json, status,
                    worker_id, attempts, max_retries, output_dir, qa_report_json, dhash_sig,
                    human_reviewer, reject_reason, error_message, render_sec, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    jid,
                    bname,
                    job.get("tier", "T2_MID"),
                    job.get("archetype", "mocap_human"),
                    job.get("fingerprint") or f"colab_{jid}",
                    recipe_json,
                    keep_status,
                    f"{node_name} (已同步本地)",
                    int(job.get("attempts") or 1),
                    int(job.get("max_retries") or 2),
                    local_dir,
                    qa_json,
                    job.get("dhash_sig"),
                    keep_rev,
                    keep_rej,
                    job.get("error_message") or "",
                    float(job.get("render_sec") or 0.0),
                    float(job.get("created_at") or now),
                    float(job.get("updated_at") or now),
                ),
            )
    finally:
        conn.close()
    return {"ok": True, "job_id": jid, "skipped": already_all, "videos": ok_vids}


def sync_node_passed_jobs(node_id: str, max_workers: int = 2, include_fail: bool = False) -> Dict[str, Any]:
    from .cluster_manager import _http_json, get_remote_node
    node = get_remote_node(node_id)
    if not node:
        return {"ok": False, "error": f"未找到远程节点 {node_id}"}
    url = node["url"].rstrip("/")
    tok = node.get("token", "")
    name = node.get("name") or node_id

    with _SYNC_LOCK:
        _SYNC_STATE.update({
            "running": True,
            "node_id": node_id,
            "node_name": name,
            "total": 0,
            "done": 0,
            "synced_new": 0,
            "skipped": 0,
            "failed": 0,
            "current_job": "",
            "message": f"正在连接 {name} 获取已完成作品列表...",
            "updated_at": time.time(),
        })

    try:
        jobs = _http_json(f"{url}/api/jobs?status=AUTO_QA_PASS", token=tok, timeout=30.0)
        if include_fail:
            jobs = jobs + _http_json(f"{url}/api/jobs?status=AUTO_QA_FAIL", token=tok, timeout=30.0)
    except Exception as e:
        with _SYNC_LOCK:
            _SYNC_STATE.update({"running": False, "message": f"连接 {name} 失败：{e}", "updated_at": time.time()})
        return {"ok": False, "error": str(e)}

    total = len(jobs)
    with _SYNC_LOCK:
        _SYNC_STATE.update({"total": total, "message": f"发现 {total} 条高分通过作品，正在并行拉取到本地硬盘..."})

    if total == 0:
        with _SYNC_LOCK:
            _SYNC_STATE.update({"running": False, "message": f"{name} 暂无新的通过作品"})
        return {"ok": True, "total": 0, "synced_new": 0, "skipped": 0, "failed": 0}

    synced_new = 0
    skipped = 0
    failed = 0
    done = 0
    with ThreadPoolExecutor(max_workers=max_workers) as ex:
        futs = {ex.submit(_sync_single_job, url, name, tok, j): j["job_id"] for j in jobs}
        for fut in as_completed(futs):
            jid = futs[fut]
            done += 1
            try:
                res = fut.result()
                if res.get("ok"):
                    if res.get("skipped"):
                        skipped += 1
                    else:
                        synced_new += 1
                else:
                    failed += 1
            except Exception:
                failed += 1
            with _SYNC_LOCK:
                _SYNC_STATE.update({
                    "done": done,
                    "synced_new": synced_new,
                    "skipped": skipped,
                    "failed": failed,
                    "current_job": jid,
                    "message": f"同步进度 {done}/{total}（新增 {synced_new} · 已存在 {skipped} · 失败 {failed}）",
                    "updated_at": time.time(),
                })

    with _SYNC_LOCK:
        _SYNC_STATE.update({
            "running": False,
            "message": f"同步完成！共 {total} 条（本次拉取 {synced_new} 条，已有 {skipped} 条，失败 {failed} 条）",
            "updated_at": time.time(),
        })
    return {"ok": True, "total": total, "synced_new": synced_new, "skipped": skipped, "failed": failed}


def start_sync_async(node_id: str) -> Dict[str, Any]:
    with _SYNC_LOCK:
        if _SYNC_STATE["running"]:
            return {"ok": True, "already_running": True, "state": dict(_SYNC_STATE)}
    t = threading.Thread(target=sync_node_passed_jobs, args=(node_id,), daemon=True)
    t.start()
    return {"ok": True, "started": True, "node_id": node_id}
