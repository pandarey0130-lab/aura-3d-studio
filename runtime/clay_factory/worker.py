"""Scalable Multi-Process / Distributed Worker Runner.

Can run 1-N parallel processes on local Mac/4090 workstation OR across 16+ cloud GPU nodes
sharing the same DB/NAS/OSS mount.
"""
import json
import os
import socket
import subprocess
import time
from concurrent.futures import ProcessPoolExecutor
from typing import Optional

from .auto_qa_gate import build_vertical_hud, run_six_gate_qa
from .config import find_blender, find_ffmpeg
from .queue_db import claim_next_job, get_existing_dhashes, update_job_result

RENDER_SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "blender_worker_render.py")


def execute_single_job(job: dict, worker_id: str) -> dict:
    t0 = time.time()
    job_id = job["job_id"]
    out_dir = job["output_dir"]
    os.makedirs(out_dir, exist_ok=True)
    recipe_path = os.path.join(out_dir, "recipe.json")
    with open(recipe_path, "w", encoding="utf-8") as f:
        json.dump(job["recipe"], f, ensure_ascii=False, indent=2)

    blender_bin = find_blender()
    ffmpeg_bin = find_ffmpeg()

    try:
        cmd = [
            blender_bin, "-b", "--factory-startup",
            "--python", RENDER_SCRIPT,
            "--", "--recipe", recipe_path, "--out-dir", out_dir, "--ffmpeg", ffmpeg_bin,
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
        if res.returncode != 0:
            raise RuntimeError(f"Blender failed (rc={res.returncode}): {res.stderr[-600:]}")

        # Build vertical HUD for rapid human QA
        build_vertical_hud(job_id, out_dir, fps=job["recipe"]["fps"])

        # Run 6-Gate automated QA
        existing = get_existing_dhashes(exclude_job_id=job_id)
        passed, qa_report, dhash_sig = run_six_gate_qa(job_id, out_dir, existing)
        elapsed = round(time.time() - t0, 2)

        if passed:
            update_job_result(job_id, "AUTO_QA_PASS", qa_report=qa_report, dhash_sig=dhash_sig, render_sec=elapsed)
            print(f"[{worker_id}] PASS  {job_id}  ({elapsed}s | recall={qa_report['gates']['G3_boundary_alignment']['recall_2px']:.1%})")
            return {"job_id": job_id, "status": "AUTO_QA_PASS", "elapsed": elapsed}
        else:
            next_status = "PENDING" if job["attempts"] < job["max_retries"] else "AUTO_QA_FAIL"
            update_job_result(job_id, next_status, qa_report=qa_report, dhash_sig=dhash_sig, render_sec=elapsed, error_message="Failed Auto QA Gate")
            print(f"[{worker_id}] QA_FAIL {job_id} -> {next_status} ({elapsed}s)")
            return {"job_id": job_id, "status": next_status, "elapsed": elapsed}

    except Exception as exc:
        elapsed = round(time.time() - t0, 2)
        next_status = "PENDING" if job["attempts"] < job["max_retries"] else "FAILED"
        update_job_result(job_id, next_status, render_sec=elapsed, error_message=str(exc)[:800])
        print(f"[{worker_id}] ERROR {job_id} -> {next_status}: {exc}")
        return {"job_id": job_id, "status": next_status, "elapsed": elapsed}


def _worker_loop(worker_idx: int, batch_name: Optional[str], max_jobs: int):
    host = socket.gethostname().split(".")[0]
    worker_id = f"{host}-W{worker_idx}"
    done = 0
    while max_jobs <= 0 or done < max_jobs:
        job = claim_next_job(worker_id=worker_id, batch_name=batch_name)
        if not job:
            break
        execute_single_job(job, worker_id)
        done += 1
    return done


def run_worker_pool(workers: int = 1, batch_name: Optional[str] = None, max_jobs_per_worker: int = 0) -> int:
    if workers <= 1:
        return _worker_loop(1, batch_name, max_jobs_per_worker)
    total = 0
    with ProcessPoolExecutor(max_workers=workers) as ex:
        futs = [ex.submit(_worker_loop, i + 1, batch_name, max_jobs_per_worker) for i in range(workers)]
        for f in futs:
            total += f.result()
    return total
