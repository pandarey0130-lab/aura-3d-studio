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
        scope = f"批次「{batch_name}」" if batch_name else "当前数据库"
        return {"ok": False, "count": 0, "message": f"{scope}暂无已人工通过（APPROVED）的样本，请先在「审片工作台」通过至少 1 条后再导出。"}

    tag = batch_name or "ALL_APPROVED"
    ts = time.strftime("%Y%m%d_%H%M%S")
    export_name = f"DELIVERY_{tag}_{ts}"
    export_dir = os.path.join(EXPORTS_DIR, export_name)
    samples_dir = os.path.join(export_dir, "samples")
    os.makedirs(samples_dir, exist_ok=True)

    qa_summary = []
    license_summary = []
    exported_count = 0
    csv_path = os.path.join(export_dir, "manifest.csv")

    with open(csv_path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow([
            "job_id", "batch_name", "tier", "archetype", "subject", "scene",
            "camera_mode", "lighting", "palette", "resolution", "fps", "frames",
            "boundary_recall_2px", "delta_frames", "license_tag", "sample_dir"
        ])
        for j in approved:
            src_dir = j.get("output_dir") or ""
            if not os.path.isdir(src_dir):
                continue
            dst_dir = os.path.join(samples_dir, j["job_id"])
            os.makedirs(dst_dir, exist_ok=True)
            for fn in sorted(os.listdir(src_dir)):
                if fn.startswith(".") or fn.startswith("_tmp") or fn == "recipe.json":
                    continue
                src_f = os.path.join(src_dir, fn)
                if os.path.isfile(src_f):
                    shutil.copy2(src_f, os.path.join(dst_dir, fn))

            r = j.get("recipe") or {}
            qa = j.get("qa_report") or {}
            gates = qa.get("gates") or {}
            lighting_name = (r.get("lighting") or {}).get("name", "-") if isinstance(r.get("lighting"), dict) else str(r.get("lighting") or "-")
            palette_name = (r.get("palette") or {}).get("name", "-") if isinstance(r.get("palette"), dict) else str(r.get("palette") or "-")
            lic_tag = r.get("license_tag", "CC0")
            w.writerow([
                j["job_id"], j["batch_name"], j.get("tier", "T2_MID"), j.get("archetype", "ai_custom"),
                r.get("subject_cn", ""), r.get("scene_cn", ""), r.get("camera_mode", ""),
                lighting_name, palette_name,
                f"{r.get('width', 1280)}x{r.get('height', 720)}", r.get("fps", 24), r.get("frames", 48),
                (gates.get("G3_boundary_alignment") or {}).get("recall_2px", ""),
                (gates.get("G2_time_sync") or {}).get("delta_frames", ""),
                lic_tag,
                f"samples/{j['job_id']}/",
            ])
            qa_summary.append(qa)
            license_summary.append({
                "job_id": j["job_id"],
                "asset_id": r.get("asset_id", "CC0_ASSET_COMPOSITION"),
                "license_tag": lic_tag,
                "ai_generated_target": False,
            })
            exported_count += 1

    if exported_count == 0:
        shutil.rmtree(export_dir, ignore_errors=True)
        return {"ok": False, "count": 0, "message": "已通过样本的输出目录不存在，无法打包导出。"}

    with open(os.path.join(export_dir, "QA_REPORT.json"), "w", encoding="utf-8") as fp:
        json.dump({"exported_at": ts, "count": exported_count, "samples": qa_summary}, fp, ensure_ascii=False, indent=2)
    with open(os.path.join(export_dir, "LICENSE_MANIFEST.json"), "w", encoding="utf-8") as fp:
        json.dump({"exported_at": ts, "count": exported_count, "records": license_summary}, fp, ensure_ascii=False, indent=2)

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
        shutil.rmtree(export_dir, ignore_errors=True)

    return {
        "ok": True,
        "count": exported_count,
        "export_dir": export_dir,
        "zip_path": zip_path,
        "message": f"导出成功：共打包 {exported_count} 条已通过样本 -> {os.path.basename(zip_path or export_dir)}",
    }
