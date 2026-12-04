"""SQLite WAL Production State Database (Zero Fake Data, Full Persistence).

Tables:
  - jobs         : Production jobs across PENDING / RUNNING / AUTO_QA_PASS / APPROVED / AUTO_QA_FAIL / REJECTED_HUMAN / FAILED
  - assets       : Copyright-verified local 3D models (.glb/.fbx/.obj/.blend) & HDRIs (.hdr/.exr)
  - agent_events : Persistent 6-Agent execution, thought, code, vision-QA & self-healing audit log
"""
import json
import os
import shutil
import sqlite3
import time
from typing import Any, Dict, List, Optional

from .config import DATA_DIR, DB_PATH, EXPORTS_DIR, LOGS_DIR, OUTPUTS_DIR

SCHEMA_SQL = """
PRAGMA journal_mode=WAL;
PRAGMA synchronous=NORMAL;
PRAGMA busy_timeout=10000;

CREATE TABLE IF NOT EXISTS jobs (
    job_id TEXT PRIMARY KEY,
    batch_name TEXT NOT NULL,
    tier TEXT NOT NULL,
    archetype TEXT NOT NULL,
    fingerprint TEXT UNIQUE NOT NULL,
    recipe_json TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'PENDING',
    worker_id TEXT,
    attempts INTEGER NOT NULL DEFAULT 0,
    max_retries INTEGER NOT NULL DEFAULT 2,
    output_dir TEXT,
    qa_report_json TEXT,
    dhash_sig TEXT,
    human_reviewer TEXT,
    reject_reason TEXT,
    error_message TEXT,
    render_sec REAL DEFAULT 0.0,
    created_at REAL NOT NULL,
    updated_at REAL NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_jobs_status ON jobs(status, created_at);
CREATE INDEX IF NOT EXISTS idx_jobs_batch ON jobs(batch_name, status);

CREATE TABLE IF NOT EXISTS assets (
    asset_id TEXT PRIMARY KEY,
    category TEXT NOT NULL,
    name TEXT NOT NULL,
    file_path TEXT NOT NULL,
    license_tag TEXT NOT NULL,
    license_proof TEXT,
    allow_redistribute_source INTEGER NOT NULL DEFAULT 0,
    created_at REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS agent_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ts TEXT NOT NULL,
    agent_id TEXT NOT NULL,
    kind TEXT NOT NULL,
    title TEXT NOT NULL,
    content TEXT NOT NULL,
    job_id TEXT DEFAULT '',
    created_at REAL NOT NULL
);
"""


def ensure_dirs() -> None:
    for d in [DATA_DIR, OUTPUTS_DIR, EXPORTS_DIR, LOGS_DIR]:
        os.makedirs(d, exist_ok=True)


def get_conn(db_path: str = DB_PATH) -> sqlite3.Connection:
    ensure_dirs()
    conn = sqlite3.connect(db_path, timeout=30.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA busy_timeout=10000;")
    return conn


def init_db(db_path: str = DB_PATH) -> None:
    conn = get_conn(db_path)
    with conn:
        conn.executescript(SCHEMA_SQL)
    conn.close()


def recover_zombie_running_jobs(db_path: str = DB_PATH) -> int:
    """Reset any jobs stranded in RUNNING state after a crash or server restart."""
    conn = get_conn(db_path)
    with conn:
        cur = conn.execute(
            """
            UPDATE jobs
            SET status='FAILED',
                error_message='上次渲染因服务重启中断，可点击「AI 自动运行 / 修复」重新执行',
                updated_at=?
            WHERE status='RUNNING'
            """,
            (time.time(),),
        )
        cnt = cur.rowcount
    conn.close()
    return cnt


def purge_rejected_and_failed_jobs(remove_files: bool = True, db_path: str = DB_PATH) -> int:
    """One-click commercial cleanup of REJECTED_HUMAN / FAILED / AUTO_QA_FAIL waste clips."""
    conn = get_conn(db_path)
    rows = conn.execute(
        "SELECT job_id, output_dir FROM jobs WHERE status IN ('REJECTED_HUMAN', 'FAILED', 'AUTO_QA_FAIL')"
    ).fetchall()
    with conn:
        cur = conn.execute("DELETE FROM jobs WHERE status IN ('REJECTED_HUMAN', 'FAILED', 'AUTO_QA_FAIL')")
        cnt = cur.rowcount
    conn.close()
    if remove_files:
        for r in rows:
            od = r["output_dir"] or ""
            if od and os.path.isdir(od):
                shutil.rmtree(od, ignore_errors=True)
    return cnt


def insert_agent_event(agent_id: str, kind: str, title: str, content: str, job_id: str = "", db_path: str = DB_PATH) -> Dict[str, Any]:
    ts = time.strftime("%H:%M:%S")
    now = time.time()
    conn = get_conn(db_path)
    with conn:
        cur = conn.execute(
            "INSERT INTO agent_events (ts, agent_id, kind, title, content, job_id, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (ts, agent_id, kind, title, content, job_id, now),
        )
        ev_id = cur.lastrowid
    conn.close()
    return {"id": ev_id, "ts": ts, "agent_id": agent_id, "kind": kind, "title": title, "content": content, "job_id": job_id}


def load_recent_agent_events(limit: int = 80, db_path: str = DB_PATH) -> List[Dict[str, Any]]:
    conn = get_conn(db_path)
    rows = conn.execute(
        "SELECT id, ts, agent_id, kind, title, content, job_id FROM agent_events ORDER BY id DESC LIMIT ?",
        (limit,),
    ).fetchall()
    conn.close()
    return [dict(r) for r in reversed(rows)]


def enqueue_jobs(jobs: List[Dict[str, Any]], db_path: str = DB_PATH) -> Dict[str, int]:
    conn = get_conn(db_path)
    now = time.time()
    inserted, skipped = 0, 0
    with conn:
        for j in jobs:
            try:
                conn.execute(
                    """
                    INSERT INTO jobs (
                        job_id, batch_name, tier, archetype, fingerprint,
                        recipe_json, status, output_dir, created_at, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, 'PENDING', ?, ?, ?)
                    """,
                    (
                        j["job_id"],
                        j["batch_name"],
                        j["tier"],
                        j["archetype"],
                        j["fingerprint"],
                        json.dumps(j["recipe"], ensure_ascii=False),
                        os.path.join(OUTPUTS_DIR, j["batch_name"], j["job_id"]),
                        now,
                        now,
                    ),
                )
                inserted += 1
            except sqlite3.IntegrityError:
                skipped += 1
    conn.close()
    return {"inserted": inserted, "skipped_duplicate": skipped}


def delete_batch(batch_name: str, remove_files: bool = False, db_path: str = DB_PATH) -> int:
    conn = get_conn(db_path)
    with conn:
        cur = conn.execute("DELETE FROM jobs WHERE batch_name=?", (batch_name,))
        deleted = cur.rowcount
    conn.close()
    if remove_files:
        bdir = os.path.join(OUTPUTS_DIR, batch_name)
        if os.path.isdir(bdir):
            shutil.rmtree(bdir, ignore_errors=True)
    return deleted


def delete_job(job_id: str, remove_files: bool = True, db_path: str = DB_PATH) -> bool:
    conn = get_conn(db_path)
    row = conn.execute("SELECT output_dir FROM jobs WHERE job_id=?", (job_id,)).fetchone()
    with conn:
        cur = conn.execute("DELETE FROM jobs WHERE job_id=?", (job_id,))
    conn.close()
    if remove_files and row and row["output_dir"] and os.path.isdir(row["output_dir"]):
        shutil.rmtree(row["output_dir"], ignore_errors=True)
    return cur.rowcount > 0


def delete_asset(asset_id: str, db_path: str = DB_PATH) -> bool:
    conn = get_conn(db_path)
    with conn:
        cur = conn.execute("DELETE FROM assets WHERE asset_id=?", (asset_id,))
    conn.close()
    return cur.rowcount > 0


def get_job(job_id: str, db_path: str = DB_PATH) -> Optional[Dict[str, Any]]:
    conn = get_conn(db_path)
    row = conn.execute("SELECT * FROM jobs WHERE job_id=?", (job_id,)).fetchone()
    conn.close()
    if not row:
        return None
    d = dict(row)
    d["recipe"] = json.loads(d["recipe_json"])
    d["qa_report"] = json.loads(d["qa_report_json"]) if d["qa_report_json"] else None
    return d


def claim_next_job(worker_id: str, batch_name: Optional[str] = None, db_path: str = DB_PATH) -> Optional[Dict[str, Any]]:
    conn = get_conn(db_path)
    now = time.time()
    try:
        conn.execute("BEGIN IMMEDIATE")
        if batch_name:
            row = conn.execute(
                "SELECT * FROM jobs WHERE status='PENDING' AND batch_name=? ORDER BY created_at ASC LIMIT 1",
                (batch_name,),
            ).fetchone()
        else:
            row = conn.execute(
                "SELECT * FROM jobs WHERE status='PENDING' ORDER BY created_at ASC LIMIT 1"
            ).fetchone()
        if not row:
            conn.execute("COMMIT")
            return None
        conn.execute(
            "UPDATE jobs SET status='RUNNING', worker_id=?, attempts=attempts+1, updated_at=? WHERE job_id=?",
            (worker_id, now, row["job_id"]),
        )
        conn.execute("COMMIT")
        d = dict(row)
        d["recipe"] = json.loads(d["recipe_json"])
        d["attempts"] = row["attempts"] + 1
        return d
    except Exception:
        conn.execute("ROLLBACK")
        raise
    finally:
        conn.close()


def update_job_result(
    job_id: str,
    status: str,
    qa_report: Optional[Dict[str, Any]] = None,
    dhash_sig: Optional[str] = None,
    render_sec: float = 0.0,
    error_message: Optional[str] = None,
    db_path: str = DB_PATH,
) -> None:
    conn = get_conn(db_path)
    with conn:
        conn.execute(
            """
            UPDATE jobs
            SET status=?, qa_report_json=?, dhash_sig=?, render_sec=?, error_message=?, updated_at=?
            WHERE job_id=?
            """,
            (
                status,
                json.dumps(qa_report, ensure_ascii=False) if qa_report is not None else None,
                dhash_sig,
                render_sec,
                error_message,
                time.time(),
                job_id,
            ),
        )
    conn.close()


def set_human_review(
    job_id: str,
    decision: str,
    reviewer: str = "qa_lead",
    reject_reason: str = "",
    db_path: str = DB_PATH,
) -> None:
    assert decision in ("APPROVED", "REJECTED_HUMAN", "PENDING")
    conn = get_conn(db_path)
    with conn:
        conn.execute(
            "UPDATE jobs SET status=?, human_reviewer=?, reject_reason=?, updated_at=? WHERE job_id=?",
            (decision, reviewer, reject_reason, time.time(), job_id),
        )
    conn.close()


def get_existing_dhashes(exclude_job_id: str, db_path: str = DB_PATH) -> List[Dict[str, str]]:
    conn = get_conn(db_path)
    rows = conn.execute(
        "SELECT job_id, dhash_sig FROM jobs WHERE dhash_sig IS NOT NULL AND job_id != ? AND status IN ('AUTO_QA_PASS', 'APPROVED')",
        (exclude_job_id,),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_stats(batch_name: Optional[str] = None, db_path: str = DB_PATH) -> Dict[str, Any]:
    conn = get_conn(db_path)
    where = "WHERE batch_name=?" if batch_name else ""
    params = (batch_name,) if batch_name else ()
    rows = conn.execute(f"SELECT status, COUNT(*) as cnt FROM jobs {where} GROUP BY status", params).fetchall()
    counts = {r["status"]: r["cnt"] for r in rows}
    avg_row = conn.execute(
        f"SELECT AVG(render_sec) as avg_sec, SUM(render_sec) as total_sec FROM jobs {where} {'AND' if where else 'WHERE'} render_sec > 0",
        params,
    ).fetchone()
    total = sum(counts.values())
    conn.close()
    passed_auto = counts.get("AUTO_QA_PASS", 0) + counts.get("APPROVED", 0) + counts.get("REJECTED_HUMAN", 0)
    failed_auto = counts.get("AUTO_QA_FAIL", 0) + counts.get("FAILED", 0)
    auto_yield = (passed_auto / (passed_auto + failed_auto) * 100.0) if (passed_auto + failed_auto) else 0.0
    return {
        "total": total,
        "counts": counts,
        "auto_qa_yield_pct": round(auto_yield, 1),
        "avg_render_sec": round(avg_row["avg_sec"] or 0.0, 2),
        "total_render_sec": round(avg_row["total_sec"] or 0.0, 2),
    }


def list_jobs(status: Optional[str] = None, batch_name: Optional[str] = None, limit: int = 200, db_path: str = DB_PATH) -> List[Dict[str, Any]]:
    conn = get_conn(db_path)
    clauses, params = [], []
    if status:
        clauses.append("status=?")
        params.append(status)
    if batch_name:
        clauses.append("batch_name=?")
        params.append(batch_name)
    where = ("WHERE " + " AND ".join(clauses)) if clauses else ""
    rows = conn.execute(
        f"SELECT * FROM jobs {where} ORDER BY updated_at DESC LIMIT ?",
        tuple(params) + (limit,),
    ).fetchall()
    conn.close()
    res = []
    for r in rows:
        d = dict(r)
        d["recipe"] = json.loads(d["recipe_json"])
        d["qa_report"] = json.loads(d["qa_report_json"]) if d["qa_report_json"] else None
        res.append(d)
    return res
