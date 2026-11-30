"""Cross-platform configuration (macOS Apple Silicon + Linux Cloud RTX 4090/5090)."""
import os
import shutil

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.environ.get("AURA_DATA_DIR") or os.path.join(ROOT_DIR, "workspace_data")
DB_PATH = os.path.join(DATA_DIR, "factory_state.db")
ASSETS_DIR = os.environ.get("AURA_ASSETS_DIR") or os.path.join(ROOT_DIR, "assets")
OUTPUTS_DIR = os.path.join(DATA_DIR, "outputs")
EXPORTS_DIR = os.path.join(DATA_DIR, "exports")
LOGS_DIR = os.path.join(DATA_DIR, "logs")


def find_blender() -> str:
    env_bin = os.environ.get("BLENDER_BIN")
    if env_bin and os.path.isfile(env_bin):
        return env_bin
    candidates = [
        "/Applications/Blender.app/Contents/MacOS/Blender",
        shutil.which("blender") or "",
        "/usr/local/bin/blender",
        "/usr/bin/blender",
    ]
    for c in candidates:
        if c and os.path.isfile(c):
            return c
    raise FileNotFoundError("Blender executable not found. Set BLENDER_BIN env var.")


def find_ffmpeg() -> str:
    for c in [os.environ.get("FFMPEG_BIN", ""), "/opt/homebrew/bin/ffmpeg", shutil.which("ffmpeg") or "", "/usr/bin/ffmpeg"]:
        if c and os.path.isfile(c):
            return c
    raise FileNotFoundError("ffmpeg not found.")


def find_ffprobe() -> str:
    for c in [os.environ.get("FFPROBE_BIN", ""), "/opt/homebrew/bin/ffprobe", shutil.which("ffprobe") or "", "/usr/bin/ffprobe"]:
        if c and os.path.isfile(c):
            return c
    raise FileNotFoundError("ffprobe not found.")


# QA Gate Default Thresholds (World-Model & Clay Delivery SLA)
QA_THRESHOLDS = {
    "max_frame_diff": 0,
    "max_duration_diff_sec": 0.01,
    "min_boundary_recall_fine": 0.65,
    "min_boundary_recall_coarse": 0.50,
    "min_motion_energy": 0.35,      # rejects frozen/static renders
    "max_dhash_similarity": 0.92,   # rejects near-duplicate clips across batch
    "max_missing_blend_files": 0,
}

# Allowed Copyright License Tags (Strict Compliance Blocker)
ALLOWED_LICENSES = {"CC0", "CUSTOM_OWNED", "COMMERCIAL_TRAIN_LICENSED"}
