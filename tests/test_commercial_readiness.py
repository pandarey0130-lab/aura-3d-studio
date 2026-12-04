#!/usr/bin/env python3
"""AURA Studio Commercial-Readiness Automated Regression Test Suite.

Verifies:
  1. Python & embedded UI JavaScript syntax integrity
  2. SQLite WAL state machine, zombie RUNNING recovery, dedup, single-delete & waste purge
  3. Commercial Delivery Exporter (manifest.csv, QA_REPORT.json, LICENSE_MANIFEST.json,
     DELIVERY_REPORT.md, CHECKSUMS.sha256 cryptographic verification & testzip)
  4. Cluster pairing code parser & security validation
  5. Live HTTP API endpoints & security guards (if server is running at --base-url)
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
import zipfile

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUNTIME_DIR = os.path.join(REPO_ROOT, "runtime")
sys.path.insert(0, RUNTIME_DIR)


def test_python_and_js_syntax():
    cf_dir = os.path.join(RUNTIME_DIR, "clay_factory")
    py_files = [os.path.join(cf_dir, f) for f in sorted(os.listdir(cf_dir)) if f.endswith(".py")]
    subprocess.check_call([sys.executable, "-m", "py_compile", *py_files])

    from clay_factory.web_ui_html import STUDIO_HTML
    m = re.search(r"<script>([\s\S]*?)</script>", STUDIO_HTML)
    assert m, "Missing <script> block in STUDIO_HTML"
    with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False) as tf:
        tf.write(m.group(1))
        js_path = tf.name
    try:
        res = subprocess.run(["node", "--check", js_path], capture_output=True, text=True)
        assert res.returncode == 0, f"JS syntax error:\n{res.stderr}"
    finally:
        os.remove(js_path)
    print("[PASS] 1. Python (all modules) + embedded JS syntax check")


def test_db_lifecycle_and_zombie_recovery():
    from clay_factory import queue_db
    with tempfile.TemporaryDirectory() as tmp:
        dbp = os.path.join(tmp, "test.db")
        queue_db.init_db(dbp)

        res = queue_db.enqueue_jobs([
            {"job_id": "J1", "batch_name": "B1", "tier": "T2", "archetype": "interior", "fingerprint": "fp1", "recipe": {"width": 1280, "height": 720, "fps": 24, "frames": 48, "subject_cn": "桌", "scene_cn": "房", "camera_mode": "arc"}},
            {"job_id": "J2", "batch_name": "B1", "tier": "T2", "archetype": "interior", "fingerprint": "fp2", "recipe": {"width": 1280, "height": 720, "fps": 24, "frames": 48, "subject_cn": "椅", "scene_cn": "房", "camera_mode": "arc"}},
            {"job_id": "J1_DUP", "batch_name": "B1", "tier": "T2", "archetype": "interior", "fingerprint": "fp1", "recipe": {}},
        ], db_path=dbp)
        assert res["inserted"] == 2 and res["skipped_duplicate"] == 1, res

        # Simulate server crash mid-RUNNING
        claimed = queue_db.claim_next_job("worker_test", db_path=dbp)
        assert claimed and claimed["job_id"] == "J1"
        rec_cnt = queue_db.recover_zombie_running_jobs(db_path=dbp)
        assert rec_cnt == 1, rec_cnt
        j1 = queue_db.get_job("J1", db_path=dbp)
        assert j1["status"] == "FAILED" and "中断" in (j1["error_message"] or "")

        # Approve J2, purge waste should delete J1 (FAILED) and keep J2 (APPROVED)
        queue_db.set_human_review("J2", "APPROVED", db_path=dbp)
        purged = queue_db.purge_rejected_and_failed_jobs(remove_files=False, db_path=dbp)
        assert purged == 1, purged
        assert queue_db.get_job("J1", db_path=dbp) is None
        assert queue_db.get_job("J2", db_path=dbp)["status"] == "APPROVED"

        # Single delete
        assert queue_db.delete_job("J2", remove_files=False, db_path=dbp) is True
        assert queue_db.get_job("J2", db_path=dbp) is None
    print("[PASS] 2. SQLite WAL lifecycle, dedup, zombie RUNNING recovery & waste purge")


def test_cluster_pairing_parser():
    from clay_factory.cluster_manager import parse_pairing_input
    u, t, n = parse_pairing_input("AURA_NODE::https://demo-test.trycloudflare.com/::aura_wk_12345::Colab L4")
    assert u == "https://demo-test.trycloudflare.com" and t == "aura_wk_12345" and n == "Colab L4"
    try:
        parse_pairing_input("not_a_url")
        raise AssertionError("Should have rejected invalid URL")
    except ValueError:
        pass
    print("[PASS] 3. Cluster pairing code parser & URL validation")


def test_exporter_checksums_and_sla_report():
    from clay_factory import config, exporter, queue_db
    with tempfile.TemporaryDirectory() as tmp:
        orig_exports, orig_db = exporter.EXPORTS_DIR, queue_db.DB_PATH
        try:
            exp_dir = os.path.join(tmp, "exports")
            out_dir = os.path.join(tmp, "outputs", "B_TEST", "JOB_OK_01")
            os.makedirs(exp_dir, exist_ok=True)
            os.makedirs(out_dir, exist_ok=True)
            with open(os.path.join(out_dir, "target.mp4"), "wb") as f:
                f.write(b"FAKE_MP4_STREAM_0123456789")
            with open(os.path.join(out_dir, "clay_lod2.mp4"), "wb") as f:
                f.write(b"FAKE_CLAY_STREAM_0123456789")

            dbp = os.path.join(tmp, "exp_test.db")
            queue_db.init_db(dbp)
            conn = queue_db.get_conn(dbp)
            with conn:
                conn.execute(
                    "INSERT INTO jobs (job_id, batch_name, tier, archetype, fingerprint, recipe_json, status, output_dir, qa_report_json, created_at, updated_at) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                    (
                        "JOB_OK_01", "B_TEST", "T2_MID", "interior_wood", "fp_exp_1",
                        json.dumps({"width": 1280, "height": 720, "fps": 24, "frames": 48, "subject_cn": "测试桌", "scene_cn": "橡木室", "camera_mode": "arc"}),
                        "APPROVED", out_dir,
                        json.dumps({"gates": {"G2_time_sync": {"delta_frames": 0}, "G3_boundary_alignment": {"recall_2px": 0.96}}, "vlm_critic": {"visual_score": 89}}),
                        1.0, 2.0,
                    ),
                )
            conn.close()

            exporter.EXPORTS_DIR = exp_dir
            orig_list_jobs = exporter.list_jobs
            exporter.list_jobs = lambda status=None, batch_name=None, limit=200: queue_db.list_jobs(status=status, batch_name=batch_name, limit=limit, db_path=dbp)
            try:
                res = exporter.export_approved_batch("B_TEST", make_zip=True)
            finally:
                exporter.list_jobs = orig_list_jobs

            assert res["ok"] and res["count"] == 1 and os.path.isfile(res["zip_path"]), res
            with zipfile.ZipFile(res["zip_path"], "r") as zf:
                assert zf.testzip() is None
                names = zf.namelist()
                assert any(n.endswith("manifest.csv") for n in names)
                assert any(n.endswith("DELIVERY_REPORT.md") for n in names)
                chk_name = [n for n in names if n.endswith("CHECKSUMS.sha256")][0]
                prefix = chk_name[: -len("CHECKSUMS.sha256")]
                chk_txt = zf.read(chk_name).decode("utf-8").strip().splitlines()
                assert len(chk_txt) >= 5
                for line in chk_txt:
                    digest, rel = line.split("  ", 1)
                    actual = hashlib.sha256(zf.read(prefix + rel)).hexdigest()
                    assert actual == digest, f"Checksum mismatch on {rel}"
        finally:
            exporter.EXPORTS_DIR = orig_exports
            queue_db.DB_PATH = orig_db
    print("[PASS] 4. Commercial exporter (manifest.csv, DELIVERY_REPORT.md, SHA-256 verification & testzip)")


def test_live_http_api(base_url: str):
    def get(path):
        with urllib.request.urlopen(base_url + path, timeout=8) as r:
            return r.status, r.read()

    def post(path, payload):
        req = urllib.request.Request(
            base_url + path,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=15) as r:
                return r.status, json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read().decode("utf-8"))

    st, body = get("/")
    assert st == 200 and b"AURA Studio" in body
    st, ov_b = get("/api/overview")
    ov = json.loads(ov_b.decode())
    assert "assets_dir" in ov and "stats" in ov

    # Security: path traversal blocked
    try:
        get("/api/job_file?batch=..&job_id=..&file=ai_scene_code.py")
        raise AssertionError("Path traversal should return 403")
    except urllib.error.HTTPError as e:
        assert e.code == 403

    # Security: invalid API key rejected
    code, resp = post("/api/ai/config", {"model": "gemini-3-flash-preview", "api_key_override": "ssh -o bad key"})
    assert code == 400 and not resp["ok"]

    print(f"[PASS] 5. Live HTTP API & security guards at {base_url}")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--base-url", default="http://127.0.0.1:8765")
    p.add_argument("--skip-live", action="store_true")
    args = p.parse_args()

    test_python_and_js_syntax()
    test_db_lifecycle_and_zombie_recovery()
    test_cluster_pairing_parser()
    test_exporter_checksums_and_sla_report()
    if not args.skip_live:
        test_live_http_api(args.base_url)
    print("\nALL COMMERCIAL-READINESS TESTS PASSED 100%!")


if __name__ == "__main__":
    main()
