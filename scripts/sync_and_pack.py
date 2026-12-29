#!/usr/bin/env python3
"""
Visual Studio Plugin Maintainer Tool:
1. Syncs core/visual-craft/{references,templates,scripts} into packages/agy and packages/dsh.
2. Validates JSON manifests (plugin.json / package.json) and scans for accidental personal paths.
3. Builds clean, ready-to-upload GitHub Release ZIP bundles in dist/:
   - dist/visual-studio-agy-v<version>.zip
   - dist/visual-studio-dsh-v<version>.zip
"""

import json
import shutil
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CORE = ROOT / "core" / "visual-craft"
PKG_AGY = ROOT / "packages" / "agy"
PKG_DSH = ROOT / "packages" / "dsh"
DIST = ROOT / "dist"

FORBIDDEN_SUBSTRINGS = [
    "邵晨曦",
    "D:\\Gemini workspace",
    "D:/Gemini workspace",
    "C:\\Users\\",
]

SKIP_NAMES = {"__pycache__", ".DS_Store", "Thumbs.db", "node_modules"}


def sync_tree(src: Path, dst: Path):
    dst.mkdir(parents=True, exist_ok=True)
    for item in src.iterdir():
        if item.name in SKIP_NAMES or item.suffix == ".pyc":
            continue
        target = dst / item.name
        if item.is_dir():
            sync_tree(item, target)
        else:
            shutil.copy2(item, target)


def scan_privacy(base_dir: Path):
    hits = []
    text_exts = {".md", ".json", ".py", ".js", ".ts", ".html", ".yml", ".yaml", ".txt", ".svg"}
    for path in base_dir.rglob("*"):
        if not path.is_file() or any(p in SKIP_NAMES for p in path.parts):
            continue
        if path.suffix.lower() not in text_exts:
            continue
        content = path.read_text(encoding="utf-8", errors="ignore")
        for bad in FORBIDDEN_SUBSTRINGS:
            if bad in content:
                hits.append((str(path.relative_to(ROOT)), bad))
    return hits


def zip_dir(src_dir: Path, zip_path: Path, top_prefix: str = ""):
    zip_path.parent.mkdir(parents=True, exist_ok=True)
    count = 0
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for path in sorted(src_dir.rglob("*")):
            if not path.is_file() or any(p in SKIP_NAMES for p in path.parts) or path.suffix == ".pyc":
                continue
            rel = path.relative_to(src_dir).as_posix()
            arcname = f"{top_prefix}/{rel}" if top_prefix else rel
            zf.write(path, arcname)
            count += 1
    return count


def main():
    # 1. Sync shared core into both packages
    for pkg in (PKG_AGY, PKG_DSH):
        dst_skill = pkg / "skills" / "visual-craft"
        for sub in ("references", "templates", "scripts"):
            sync_tree(CORE / sub, dst_skill / sub)

    # 2. Validate manifests
    agy_manifest = json.loads((PKG_AGY / "plugin.json").read_text(encoding="utf-8"))
    dsh_manifest = json.loads((PKG_DSH / "package.json").read_text(encoding="utf-8"))
    version = agy_manifest["version"]
    assert dsh_manifest["version"] == version, f"Version mismatch: agy={version}, dsh={dsh_manifest['version']}"

    allowed_agy_keys = {
        "name", "displayName", "version", "description", "logo",
        "suggestedPrompts", "author", "homepage", "repository", "disabled",
    }
    extra_keys = set(agy_manifest.keys()) - allowed_agy_keys
    assert not extra_keys, f"Unexpected keys in packages/agy/plugin.json: {extra_keys}"
    assert (PKG_AGY / agy_manifest["logo"]).exists(), f"Missing AGY logo: {agy_manifest['logo']}"

    # 3. Privacy & hardcoded personal-path scan across entire repo (excluding this script)
    hits = [h for h in scan_privacy(ROOT / "core") + scan_privacy(ROOT / "packages")]
    if hits:
        print("PRIVACY_CHECK_FAILED:", hits, file=sys.stderr)
        sys.exit(1)

    # 4. Build Release ZIPs
    agy_zip = DIST / f"visual-studio-agy-v{version}.zip"
    dsh_zip = DIST / f"visual-studio-dsh-v{version}.zip"
    n_agy = zip_dir(PKG_AGY, agy_zip, top_prefix="visual-studio")
    n_dsh = zip_dir(PKG_DSH, dsh_zip, top_prefix="dsh-visual-studio")

    print(json.dumps({
        "status": "ok",
        "version": version,
        "privacy_leaks": 0,
        "agy_zip": str(agy_zip),
        "agy_files": n_agy,
        "agy_bytes": agy_zip.stat().st_size,
        "dsh_zip": str(dsh_zip),
        "dsh_files": n_dsh,
        "dsh_bytes": dsh_zip.stat().st_size,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
