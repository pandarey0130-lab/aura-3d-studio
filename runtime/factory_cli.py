#!/usr/bin/env python3
"""Unified CLI for the 10,000-Sample World-Model & 3D Clay Data Factory."""
import argparse
import json
import sys

from clay_factory.asset_registry import init_default_registry
from clay_factory.exporter import export_approved_batch
from clay_factory.queue_db import enqueue_jobs, get_stats, init_db, list_jobs, set_human_review
from clay_factory.recipe_generator import generate_batch_jobs
from clay_factory.review_server import start_review_server
from clay_factory.worker import run_worker_pool


def main():
    p = argparse.ArgumentParser(description="World-Model & 3D Clay Data Factory CLI (v1.0)")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("init", help="Initialize SQLite WAL queue & compliance asset registry")

    p_plan = sub.add_parser("plan", help="Generate N unique combinatorial jobs into the queue")
    p_plan.add_argument("--batch", required=True, help="Batch name, e.g. WM_BATCH_001")
    p_plan.add_argument("--count", type=int, default=100, help="Number of samples (supports 10000+)")
    p_plan.add_argument("--resolution", default="1280x720")
    p_plan.add_argument("--fps", type=int, default=24)
    p_plan.add_argument("--duration", type=float, default=4.0)
    p_plan.add_argument("--engine", default="BLENDER_EEVEE", choices=["BLENDER_EEVEE", "CYCLES"])
    p_plan.add_argument("--no-multi-lod", action="store_true")
    p_plan.add_argument("--no-world-gt", action="store_true")
    p_plan.add_argument("--seed", type=int, default=20261127)

    p_run = sub.add_parser("run", help="Launch worker pool to render + build HUD + run 6-gate QA")
    p_run.add_argument("--batch", default=None)
    p_run.add_argument("--workers", type=int, default=1)
    p_run.add_argument("--max-jobs", type=int, default=0, help="Max jobs per worker (0=until empty)")

    p_stat = sub.add_parser("status", help="Show live factory KPIs & throughput stats")
    p_stat.add_argument("--batch", default=None)

    p_rev = sub.add_parser("review", help="Launch local Web QA Dashboard (http://127.0.0.1:8765)")
    p_rev.add_argument("--host", default="127.0.0.1")
    p_rev.add_argument("--port", type=int, default=8765)

    p_app = sub.add_parser("approve-pass", help="Batch-approve AUTO_QA_PASS jobs for a batch (for testing)")
    p_app.add_argument("--batch", required=True)
    p_app.add_argument("--reviewer", default="auto_smoke_test")

    p_exp = sub.add_parser("export", help="Export all APPROVED jobs into verified client ZIP")
    p_exp.add_argument("--batch", default=None)

    args = p.parse_args()

    if args.cmd == "init":
        init_db()
        n = init_default_registry()
        print(f"[INIT] Database initialized. Compliance-verified assets registered: {n}")

    elif args.cmd == "plan":
        init_db()
        jobs = generate_batch_jobs(
            batch_name=args.batch,
            count=args.count,
            resolution=args.resolution,
            fps=args.fps,
            duration_sec=args.duration,
            engine=args.engine,
            include_multi_lod=not args.no_multi_lod,
            include_world_gt=not args.no_world_gt,
            seed=args.seed,
        )
        res = enqueue_jobs(jobs)
        print(f"[PLAN] Batch '{args.batch}': generated {len(jobs)} unique recipes -> {res}")

    elif args.cmd == "run":
        done = run_worker_pool(workers=args.workers, batch_name=args.batch, max_jobs_per_worker=args.max_jobs)
        print(f"[RUN] Worker pool finished {done} jobs.")
        print(json.dumps(get_stats(args.batch), ensure_ascii=False, indent=2))

    elif args.cmd == "status":
        print(json.dumps(get_stats(args.batch), ensure_ascii=False, indent=2))

    elif args.cmd == "review":
        start_review_server(host=args.host, port=args.port)

    elif args.cmd == "approve-pass":
        rows = list_jobs(status="AUTO_QA_PASS", batch_name=args.batch, limit=100000)
        for r in rows:
            set_human_review(r["job_id"], "APPROVED", reviewer=args.reviewer)
        print(f"[APPROVE] Approved {len(rows)} AUTO_QA_PASS jobs in batch '{args.batch}'.")

    elif args.cmd == "export":
        res = export_approved_batch(batch_name=args.batch)
        print(json.dumps(res, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
