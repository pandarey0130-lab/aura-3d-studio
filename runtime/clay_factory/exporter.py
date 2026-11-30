"""Client Delivery Batch Exporter (Packages APPROVED World-Model + Clay Jobs)."""
import csv
import json
import os
import shutil
import time
import zipfile
from typing import Any, Dict, Optional

from .config import EXPORTS_DIR
from .queue_db import list_jobs


def export_approved_batch(batch_name: Optional[str] = None, make_zip: bool = True) -> Dict[str, Any]:
    approved = list_jobs(status="APPROVED", batch_name=batch_name, limit=100000)
    if not approved:
        return {"ok": False, "count": 0, "message": "No APPROVED jobs found to export."}

    tag = batch_name or "ALL_APPROVED"
    ts = time.strftime("%Y%m%d_%H%M%S")
    export_name = f"DELIVERY_{tag}_{ts}"
    export_dir = os.path.join(EXPORTS_DIR, export_name)
    samples_dir = os.path.join(export_dir, "samples")
    os.makedirs(samples_dir, exist_ok=True)

    qa_summary = []
    license_summary = []
    csv_path = os.path.join(export_dir, "manifest.csv")

    with open(csv_path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow([
            "job_id", "batch_name", "tier", "archetype", "subject", "scene",
            "camera_mode", "lighting", "palette", "resolution", "fps", "frames",
            "boundary_recall_2px", "delta_frames", "license_tag", "sample_dir"
        ])
        for j in approved:
            src_dir = j["output_dir"]
            dst_dir = os.path.join(samples_dir, j["job_id"])
            os.makedirs(dst_dir, exist_ok=True)
            for fn in sorted(os.listdir(src_dir)):
                if fn.startswith(".") or fn.startswith("_tmp") or fn == "recipe.json":
                    continue
                src_f = os.path.join(src_dir, fn)
                if os.path.isfile(src_f):
                    shutil.copy2(src_f, os.path.join(dst_dir, fn))

            r = j["recipe"]
            qa = j["qa_report"] or {}
            gates = qa.get("gates", {})
            w.writerow([
                j["job_id"], j["batch_name"], j["tier"], j["archetype"],
                r["subject_cn"], r["scene_cn"], r["camera_mode"],
                r["lighting"]["name"], r["palette"]["name"],
                f"{r['width']}x{r['height']}", r["fps"], r["frames"],
                gates.get("G3_boundary_alignment", {}).get("recall_2px", ""),
                gates.get("G2_time_sync", {}).get("delta_frames", ""),
                r.get("license_tag", "CUSTOM_OWNED"),
                f"samples/{j['job_id']}/",
            ])
            qa_summary.append(qa)
            license_summary.append({
                "job_id": j["job_id"],
                "asset_id": r["asset_id"],
                "license_tag": r["license_tag"],
                "ai_generated_target": False,
            })

    with open(os.path.join(export_dir, "QA_REPORT.json"), "w", encoding="utf-8") as fp:
        json.dump({"exported_at": ts, "count": len(approved), "samples": qa_summary}, fp, ensure_ascii=False, indent=2)
    with open(os.path.join(export_dir, "LICENSE_MANIFEST.json"), "w", encoding="utf-8") as fp:
        json.dump({"exported_at": ts, "count": len(approved), "records": license_summary}, fp, ensure_ascii=False, indent=2)

    zip_path = None
    if make_zip:
        zip_path = export_dir + ".zip"
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
            for root, dirs, files in os.walk(export_dir):
                dirs.sort()
                for fn in sorted(files):
                    full_p = os.path.join(root, fn)
                    zf.write(full_p, os.path.relpath(full_p, EXPORTS_DIR))
        with zipfile.ZipFile(zip_path, "r") as zf:
            assert zf.testzip() is None

    return {
        "ok": True,
        "count": len(approved),
        "export_dir": export_dir,
        "zip_path": zip_path,
        "message": f"Exported {len(approved)} APPROVED samples -> {zip_path or export_dir}",
    }
