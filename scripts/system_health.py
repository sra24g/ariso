"""AR-ISO v4.0 2D Motion Graphics System Health Check."""
from __future__ import annotations

import json
import os
import platform
import shutil
import sys
from pathlib import Path

import psutil

ROOT = Path(__file__).resolve().parent.parent


def _cs_skill_exists() -> bool:
    env_path = os.environ.get("CS_SKILL_PATH")
    candidates = [Path(env_path)] if env_path else []
    candidates.append(Path.home() / ".gemini" / "config" / "plugins" / "cs" / "skills" / "cs" / "SKILL.md")
    return any(p.exists() for p in candidates)


def _remotion_refs_exist() -> bool:
    return (Path.home() / ".gemini" / "config" / "skills" / "remotion-video" / "references").is_dir()


def _chrome_exists() -> bool:
    for p in (
        Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
        Path(r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"),
        Path.home() / "AppData/Local/Google/Chrome/Application/chrome.exe",
        Path("/usr/bin/google-chrome"),
        Path("/usr/bin/chromium"),
    ):
        if p.exists():
            return True
    return shutil.which("google-chrome") is not None or shutil.which("chromium") is not None


def check_health() -> dict:
    vm = psutil.virtual_memory()
    disk = shutil.disk_usage(str(ROOT))
    cpu_pct = psutil.cpu_percent(interval=0.2)
    ram_free_gb = round(vm.available / (1024 ** 3), 2)
    disk_free_gb = round(disk.free / (1024 ** 3), 2)

    warnings = []
    if ram_free_gb < 1.5:
        warnings.append(f"LOW_RAM: Only {ram_free_gb} GB free.")
    if disk_free_gb < 5.0:
        warnings.append(f"LOW_DISK: Only {disk_free_gb} GB free on C:.")

    checks = {
        "python_ok": sys.version_info >= (3, 10),
        "node_ok": shutil.which("node") is not None,
        "git_ok": shutil.which("git") is not None,
        "ffmpeg_ok": shutil.which("ffmpeg") is not None,
        "ffprobe_ok": shutil.which("ffprobe") is not None,
        "chrome_ok": _chrome_exists(),
        "youtube_seo_writer_ok": all(
            (ROOT / "dependencies" / "youtube-seo-writer" / f).is_file()
            for f in ("SKILL.md", "references/human-voice.md", "references/hooks-and-script.md",
                      "references/algorithm.md", "references/diagnose.md",
                      "references/title-and-metadata.md", "scripts/validate.py")
        ),
        "script_writing_pro_ok": (ROOT / "script-writing-pro-short-video-hooks-and-voiceovers.md").is_file(),
        "master_skill_ok": (ROOT / "SKILL.md").exists(),
        "cs_skill_ok": _cs_skill_exists(),
        "hyperframes_runner_ok": (ROOT / "engines" / "hyperframes" / "render_html_video.py").exists(),
        "remotion_refs_ok": _remotion_refs_exist(),
        "motion_rules_ok": (ROOT / "engines" / "remotion" / "motion_design_source.md").exists(),
        "subtitle_sync_ok": (ROOT / "core" / "subtitle_sync.py").exists(),
        "bangla_fonts_ok": (
            (ROOT / "assets" / "fonts" / "HindSiliguri-Bold.ttf").exists()
            and (ROOT / "assets" / "fonts" / "NotoSansBengali.ttf").exists()
        ),
        "gsap_local_ok": (ROOT / "assets" / "vendor" / "gsap.min.js").exists(),
        "colab_notebook_ok": (ROOT / "colab" / "ar_iso_motion_graphics.ipynb").exists(),
        "reference_workflow_ok": (ROOT / "workflows" / "analyze-video-metadata-and-scene-cuts.md").exists(),
        "all_4_templates_ok": all(
            (ROOT / "templates" / m / "index.html").exists()
            for m in ("saas-ui", "dark-tech", "vector-documentary", "bangla-explainer")
        ),
        "studio4_ok": all((ROOT / p).is_file() for p in ["core/studio4.py","templates/studio4/index.html","config/styles.json","newstyles.md"]),
    }

    return {
        "architecture": "AR-ISO v4.0 (2D Motion Graphics)",
        "status": "HEALTHY" if all(checks.values()) and not warnings else "WARNING",
        "platform": platform.platform(),
        "cpu_percent": cpu_pct,
        "ram_total_gb": round(vm.total / (1024 ** 3), 2),
        "ram_free_gb": ram_free_gb,
        "disk_free_gb": disk_free_gb,
        "checks": checks,
        "warnings": warnings,
    }


if __name__ == "__main__":
    print(json.dumps(check_health(), indent=2))
