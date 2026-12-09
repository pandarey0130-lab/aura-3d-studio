"""Multi-Node Master-Worker Compute Cluster Manager for AURA Studio.

Allows a single Local Master console (e.g. macOS Apple Silicon at http://127.0.0.1:8765)
to monitor, dispatch 6-Agent jobs to, stop, and pull finished 6-channel artifacts from
any number of remote GPU workers (Google Colab T4/L4/A100, AutoDL, RunPod, Linux RTX servers).
"""
import io
import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from typing import Any, Dict, List, Optional, Tuple

from .config import OUTPUTS_DIR
from .llm_client import RUNTIME_AI_CONFIG, get_api_keys
from .net_utils import open_url
from .queue_db import get_conn

CLUSTER_SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS compute_nodes (
    node_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    url TEXT NOT NULL,
    token TEXT NOT NULL DEFAULT '',
    created_at REAL NOT NULL
);
"""


def init_cluster_db() -> None:
    conn = get_conn()
    with conn:
        conn.executescript(CLUSTER_SCHEMA_SQL)
    conn.close()


def list_remote_nodes() -> List[Dict[str, Any]]:
    init_cluster_db()
    conn = get_conn()
    rows = conn.execute("SELECT node_id, name, url, token, created_at FROM compute_nodes ORDER BY created_at ASC").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def remove_remote_node(node_id: str) -> Dict[str, Any]:
    init_cluster_db()
    conn = get_conn()
    with conn:
        cur = conn.execute("DELETE FROM compute_nodes WHERE node_id = ?", (node_id,))
    conn.close()
    return {"ok": cur.rowcount > 0, "deleted": cur.rowcount}


def parse_pairing_input(pairing_code: str = "", url: str = "", token: str = "", name: str = "") -> Tuple[str, str, str]:
    raw = (pairing_code or "").strip()
    if raw.startswith("AURA_NODE::"):
        parts = raw.split("::")
        if len(parts) >= 3:
            url = parts[1].strip()
            token = parts[2].strip()
            if len(parts) >= 4 and not name:
                name = parts[3].strip()
    elif raw and not url:
        # Allow pasting bare URL or "URL TOKEN"
        toks = raw.split()
        url = toks[0].strip()
        if len(toks) >= 2 and not token:
            token = toks[1].strip()
    url = url.rstrip("/")
    if not url.startswith(("http://", "https://")):
        raise ValueError("节点地址必须以 http:// 或 https:// 开头（或直接粘贴 AURA_NODE::... 配对码）")
    return url, token.strip(), name.strip()


def _http_json(
    url: str,
    token: str = "",
    method: str = "GET",
    payload: Optional[dict] = None,
    timeout: float = 5.0,
) -> Any:
    headers = {"User-Agent": "AURA-Studio-Master/1.0"}
    if token:
        headers["X-Aura-Token"] = token
    data = None
    if payload is not None:
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    with open_url(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _http_bytes(url: str, token: str = "", timeout: float = 120.0) -> bytes:
    headers = {"User-Agent": "AURA-Studio-Master/1.0"}
    if token:
        headers["X-Aura-Token"] = token
    req = urllib.request.Request(url, headers=headers, method="GET")
    with open_url(req, timeout=timeout) as resp:
        return resp.read()


def sync_ai_key_to_remote(url: str, token: str) -> bool:
    keys = get_api_keys()
    if not keys:
        return False
    try:
        _http_json(
            f"{url}/api/ai/config",
            token=token,
            method="POST",
            payload={
                "model": RUNTIME_AI_CONFIG.get("model", "gemini-3-flash-preview"),
                "api_key_override": keys[0],
            },
            timeout=6.0,
        )
        return True
    except Exception:
        return False


def add_or_update_remote_node(pairing_code: str = "", url: str = "", token: str = "", name: str = "") -> Dict[str, Any]:
    init_cluster_db()
    clean_url, clean_tok, clean_name = parse_pairing_input(pairing_code, url, token, name)

    # Probe remote node live before saving
    t0 = time.time()
    try:
        tele = _http_json(f"{clean_url}/api/telemetry", token=clean_tok, timeout=8.0)
    except urllib.error.HTTPError as e:
        if e.code in (401, 403):
            return {"ok": False, "error": "配对 Token 校验失败（401），请检查 Colab 输出的完整配对码。"}
        return {"ok": False, "error": f"远程节点返回 HTTP {e.code}，请确认 Colab Cell 已处于运行状态。"}
    except Exception as e:
        return {"ok": False, "error": f"无法连接到远程节点：{e}"}
    latency_ms = round((time.time() - t0) * 1000)

    gpu_name = (tele.get("gpu") or {}).get("name") or tele.get("chip") or "Cloud GPU"
    host = tele.get("hostname") or "remote"
    auto_name = clean_name or (f"Colab · {gpu_name}" if tele.get("is_colab") else f"远程节点 · {gpu_name}")
    slug = re.sub(r"[^a-zA-Z0-9_]+", "_", f"{'colab' if tele.get('is_colab') else 'node'}_{host[:8]}").lower().strip("_")
    node_id = slug or f"remote_{int(time.time())}"

    conn = get_conn()
    with conn:
        # Avoid duplicate same URL
        conn.execute("DELETE FROM compute_nodes WHERE url = ?", (clean_url,))
        conn.execute(
            "INSERT OR REPLACE INTO compute_nodes (node_id, name, url, token, created_at) VALUES (?, ?, ?, ?, ?)",
            (node_id, auto_name, clean_url, clean_tok, time.time()),
        )
    conn.close()

    key_synced = sync_ai_key_to_remote(clean_url, clean_tok)
    return {
        "ok": True,
        "node_id": node_id,
        "name": auto_name,
        "url": clean_url,
        "latency_ms": latency_ms,
        "key_synced": key_synced,
        "telemetry": tele,
    }


_REMOTE_CACHE: Dict[str, tuple] = {}


def _poll_one_remote(node: Dict[str, Any]) -> Dict[str, Any]:
    nid = node["node_id"]
    now = time.time()
    cached = _REMOTE_CACHE.get(nid)
    if cached and (now - cached[0]) < 8.0 and cached[1].get("online"):
        return cached[1]

    url = node["url"].rstrip("/")
    tok = node.get("token", "")
    base = {
        "node_id": nid,
        "name": node["name"],
        "url": url,
        "is_local": False,
        "online": False,
        "latency_ms": None,
        "telemetry": None,
        "agents": None,
        "stats": None,
        "error": "",
    }
    t0 = time.time()
    try:
        with ThreadPoolExecutor(max_workers=3) as ex:
            f_tele = ex.submit(_http_json, f"{url}/api/telemetry", tok, "GET", None, 12.0)
            f_ag = ex.submit(_http_json, f"{url}/api/agents/state", tok, "GET", None, 12.0)
            f_ov = ex.submit(_http_json, f"{url}/api/overview", tok, "GET", None, 12.0)
            tele = f_tele.result()
            agents = f_ag.result()
            ov = f_ov.result()
        base["online"] = True
        base["latency_ms"] = round((time.time() - t0) * 1000)
        base["telemetry"] = tele
        base["agents"] = {
            "running": agents.get("running", False),
            "agent_states": agents.get("agent_states", {}),
            "agents_meta": agents.get("agents_meta", []),
            "events": (agents.get("events") or [])[-20:],
            "ai_status": agents.get("ai_status"),
            "latest_job": agents.get("latest_job"),
            "render_progress": agents.get("render_progress"),
        }
        base["stats"] = ov.get("stats")
        base["asset_count"] = ov.get("asset_count", 0)
        _REMOTE_CACHE[nid] = (time.time(), base)
    except Exception as e:
        # Keep brief stale-while-revalidate grace (20s) on transient cross-region hiccups
        if cached and (now - cached[0]) < 20.0 and cached[1].get("online"):
            return cached[1]
        base["error"] = str(e)[:140]
    return base


def get_cluster_snapshot(local_telemetry: dict, local_agents: dict, local_overview: dict) -> Dict[str, Any]:
    local_node = {
        "node_id": "local",
        "name": f"本地主机 · {local_telemetry.get('chip', 'Local')}",
        "url": "http://127.0.0.1:8765",
        "is_local": True,
        "online": True,
        "latency_ms": 0,
        "telemetry": local_telemetry,
        "agents": {
            "running": local_agents.get("running", False),
            "agent_states": local_agents.get("agent_states", {}),
            "agents_meta": local_agents.get("agents_meta", []),
            "events": (local_agents.get("events") or [])[-20:],
            "ai_status": local_agents.get("ai_status"),
            "latest_job": local_agents.get("latest_job"),
            "render_progress": local_agents.get("render_progress"),
        },
        "stats": local_overview.get("stats"),
        "asset_count": local_overview.get("asset_count", 0),
        "error": "",
    }
    remotes = list_remote_nodes()
    remote_snaps: List[Dict[str, Any]] = []
    if remotes:
        with ThreadPoolExecutor(max_workers=min(6, len(remotes))) as ex:
            remote_snaps = list(ex.map(_poll_one_remote, remotes))
    nodes = [local_node] + remote_snaps
    online_gpu_nodes = [
        n for n in remote_snaps
        if n["online"] and (n.get("telemetry") or {}).get("gpu")
    ]
    return {
        "nodes": nodes,
        "total_nodes": len(nodes),
        "online_nodes": sum(1 for n in nodes if n["online"]),
        "remote_gpu_online": len(online_gpu_nodes),
        "ts": time.strftime("%H:%M:%S"),
    }


def get_remote_node(node_id: str) -> Optional[Dict[str, Any]]:
    for n in list_remote_nodes():
        if n["node_id"] == node_id:
            return n
    return None


def dispatch_to_remote(node_id: str, payload: dict) -> Dict[str, Any]:
    node = get_remote_node(node_id)
    if not node:
        return {"ok": False, "error": f"未找到远程节点 {node_id}"}
    url = node["url"].rstrip("/")
    tok = node.get("token", "")
    # Auto-sync local GEMINI_API_KEY + model over HTTPS TLS so user never has to paste key in Colab
    sync_ai_key_to_remote(url, tok)
    fwd = dict(payload)
    fwd.pop("target_node", None)
    try:
        res = _http_json(f"{url}/api/agents/launch", token=tok, method="POST", payload=fwd, timeout=20.0)
        res["dispatched_node"] = node["name"]
        res["node_id"] = node_id
        return res
    except Exception as e:
        return {"ok": False, "error": f"下发至远程节点失败：{e}"}


def stop_remote(node_id: str) -> Dict[str, Any]:
    node = get_remote_node(node_id)
    if not node:
        return {"ok": False, "error": f"未找到远程节点 {node_id}"}
    try:
        return _http_json(f"{node['url'].rstrip('/')}/api/agents/stop", token=node.get("token", ""), method="POST", payload={}, timeout=12.0)
    except Exception as e:
        return {"ok": False, "error": f"远程中止失败：{e}"}


def sync_polyhaven_items_to_remotes(items: List[Dict[str, Any]], resolution: str = "1k") -> List[Dict[str, Any]]:
    """Ask every paired remote GPU node to pull the exact same PolyHaven CC0 items directly from CDN."""
    remotes = list_remote_nodes()
    if not remotes or not items:
        return []

    def _sync_one(node: Dict[str, Any]) -> Dict[str, Any]:
        try:
            r = _http_json(
                f"{node['url'].rstrip('/')}/api/assets/polyhaven/install",
                token=node.get("token", ""),
                method="POST",
                payload={"items": items, "resolution": resolution, "sync_remotes": False},
                timeout=90.0,
            )
            return {"node_id": node["node_id"], "name": node["name"], "ok": bool(r.get("ok")), "downloaded": r.get("downloaded_count", 0)}
        except Exception as e:
            return {"node_id": node["node_id"], "name": node["name"], "ok": False, "error": str(e)[:100]}

    with ThreadPoolExecutor(max_workers=min(4, len(remotes))) as ex:
        return list(ex.map(_sync_one, remotes))


def build_job_zip_bytes(batch_name: str, job_id: str) -> Tuple[bytes, dict]:
    conn = get_conn()
    row = conn.execute("SELECT * FROM jobs WHERE job_id = ?", (job_id,)).fetchone()
    conn.close()
    if not row:
        raise FileNotFoundError(f"Job not found: {job_id}")
    meta = dict(row)
    job_dir = meta.get("output_dir") or os.path.join(OUTPUTS_DIR, batch_name, job_id)
    if not os.path.isdir(job_dir):
        raise FileNotFoundError(f"Job output dir missing: {job_dir}")

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("__job_meta__.json", json.dumps(meta, ensure_ascii=False, indent=2))
        for root, _, files in os.walk(job_dir):
            for fn in sorted(files):
                if fn.startswith("."):
                    continue
                fp = os.path.join(root, fn)
                rel = os.path.relpath(fp, job_dir)
                zf.write(fp, rel)
    return buf.getvalue(), meta


def pull_job_from_remote(node_id: str, batch_name: str, job_id: str) -> Dict[str, Any]:
    node = get_remote_node(node_id)
    if not node:
        return {"ok": False, "error": f"未找到远程节点 {node_id}"}
    url = node["url"].rstrip("/")
    tok = node.get("token", "")
    qs = urllib.parse.urlencode({"batch": batch_name, "job_id": job_id})
    raw = _http_bytes(f"{url}/api/worker/job_bundle?{qs}", token=tok, timeout=180.0)

    local_dir = os.path.join(OUTPUTS_DIR, batch_name, job_id)
    os.makedirs(local_dir, exist_ok=True)

    meta = None
    extracted = 0
    with zipfile.ZipFile(io.BytesIO(raw), "r") as zf:
        for info in zf.infolist():
            if info.filename == "__job_meta__.json":
                meta = json.loads(zf.read(info.filename).decode("utf-8"))
                continue
            if ".." in info.filename or info.filename.startswith("/"):
                continue
            target = os.path.join(local_dir, info.filename)
            os.makedirs(os.path.dirname(target), exist_ok=True)
            if not info.is_dir():
                with zf.open(info) as src, open(target, "wb") as dst:
                    dst.write(src.read())
                extracted += 1

    if not meta:
        return {"ok": False, "error": "远程样本包缺少元数据 __job_meta__.json"}

    now = time.time()
    conn = get_conn()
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
                meta["job_id"],
                meta["batch_name"],
                meta.get("tier", "T2_MID"),
                meta.get("archetype", "ai_custom"),
                meta.get("fingerprint") or f"remote_{node_id}_{meta['job_id']}",
                meta["recipe_json"],
                meta.get("status", "AUTO_QA_PASS"),
                f"{node['name']} (已拉取本地)",
                meta.get("attempts", 1),
                meta.get("max_retries", 2),
                local_dir,
                meta.get("qa_report_json"),
                meta.get("dhash_sig"),
                meta.get("human_reviewer"),
                meta.get("reject_reason"),
                meta.get("error_message"),
                meta.get("render_sec", 0.0),
                meta.get("created_at", now),
                now,
            ),
        )
    conn.close()
    return {
        "ok": True,
        "job_id": meta["job_id"],
        "batch_name": meta["batch_name"],
        "local_dir": local_dir,
        "files_extracted": extracted,
        "size_mb": round(len(raw) / (1024 * 1024), 2),
    }
