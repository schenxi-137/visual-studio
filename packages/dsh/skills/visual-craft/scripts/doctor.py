#!/usr/bin/env python3
"""
Visual Studio v3.1 - Cross-Platform Environment Doctor.
Verifies Python runtime, Playwright, Chrome/Edge/Chromium binary, Matplotlib,
Seaborn, NumPy, Pillow, PyMuPDF, and CJK fonts on Windows / macOS / Linux.
"""

import argparse
import importlib.util
import json
import os
import platform
import shutil
import sys


def detect_browser():
    env_browser = os.environ.get("VISUAL_STUDIO_BROWSER") or os.environ.get("CHROME_PATH")
    if env_browser and os.path.exists(env_browser):
        return env_browser

    system = platform.system()
    candidates = []
    if system == "Windows":
        local_app = os.environ.get("LOCALAPPDATA", "")
        candidates = [
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
            os.path.join(local_app, r"Google\Chrome\Application\chrome.exe") if local_app else "",
            r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        ]
    elif system == "Darwin":
        candidates = [
            "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
            "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
            "/Applications/Chromium.app/Contents/MacOS/Chromium",
            "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
        ]
    else:
        for cmd in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "microsoft-edge"):
            found = shutil.which(cmd)
            if found:
                return found
        candidates = [
            "/usr/bin/google-chrome",
            "/usr/bin/chromium",
            "/usr/bin/chromium-browser",
        ]

    for path in candidates:
        if path and os.path.exists(path):
            return path
    return None


def detect_cjk_fonts():
    if not importlib.util.find_spec("matplotlib"):
        return []
    try:
        import matplotlib.font_manager as fm
        installed = {f.name for f in fm.fontManager.ttflist}
        preferred = [
            "Microsoft YaHei",
            "PingFang SC",
            "Source Han Sans CN",
            "Noto Sans CJK SC",
            "Noto Sans SC",
            "WenQuanYi Micro Hei",
            "DengXian",
            "SimHei",
            "SimSun",
        ]
        return [name for name in preferred if name in installed]
    except Exception:
        return []


def run_doctor():
    required_pkgs = ["playwright", "matplotlib", "numpy", "PIL"]
    optional_pkgs = ["seaborn", "pymupdf", "fitz", "scipy"]

    pkg_status = {}
    for p in required_pkgs + optional_pkgs:
        pkg_status[p] = importlib.util.find_spec(p) is not None

    has_pymupdf = pkg_status["pymupdf"] or pkg_status["fitz"]
    browser = detect_browser()
    cjk_fonts = detect_cjk_fonts()

    missing_required = [p for p in required_pkgs if not pkg_status[p]]
    warnings = []
    if not browser:
        warnings.append("No system Chrome/Edge/Chromium detected; Playwright bundled Chromium will be used if installed (`playwright install chromium`).")
    if not has_pymupdf:
        warnings.append("PyMuPDF (`pymupdf`) not installed: PDF 1-page verification and metadata scrubbing will be skipped.")
    if not pkg_status["seaborn"]:
        warnings.append("`seaborn` not installed: optional for enhanced violin/heatmap charts.")
    if not cjk_fonts:
        warnings.append("No standard CJK sans-serif font detected (Microsoft YaHei / PingFang SC / Noto Sans CJK SC). Chinese labels may fall back to tofu boxes.")

    install_hints = []
    if missing_required:
        pip_names = ["pillow" if p == "PIL" else p for p in missing_required]
        install_hints.append(f"pip install {' '.join(pip_names)}")
    if not has_pymupdf:
        install_hints.append("pip install pymupdf")
    if not browser and pkg_status["playwright"]:
        install_hints.append("python -m playwright install chromium")

    report = {
        "status": "ok" if not missing_required else "missing_dependencies",
        "platform": platform.platform(),
        "python": sys.version.split()[0],
        "browser_executable": browser,
        "packages": {
            "playwright": pkg_status["playwright"],
            "matplotlib": pkg_status["matplotlib"],
            "seaborn": pkg_status["seaborn"],
            "numpy": pkg_status["numpy"],
            "pillow": pkg_status["PIL"],
            "pymupdf": has_pymupdf,
            "scipy": pkg_status["scipy"],
        },
        "cjk_fonts_found": cjk_fonts,
        "missing_required": missing_required,
        "warnings": warnings,
        "install_hints": install_hints,
    }
    return report


def main():
    parser = argparse.ArgumentParser(description="Check Visual Studio v3.1 runtime environment.")
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON output")
    args = parser.parse_args()
    report = run_doctor()

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(f"Visual Studio Doctor [{report['status'].upper()}]")
        print(f"  Platform : {report['platform']}")
        print(f"  Python   : {report['python']}")
        print(f"  Browser  : {report['browser_executable'] or '(Playwright bundled fallback)'}")
        print(f"  Packages : {', '.join(f'{k}=' + ('OK' if v else 'MISSING') for k, v in report['packages'].items())}")
        print(f"  CJK Fonts: {', '.join(report['cjk_fonts_found'][:5]) or '(none detected)'}")
        if report["warnings"]:
            print("  Warnings :")
            for w in report["warnings"]:
                print(f"    - {w}")
        if report["install_hints"]:
            print("  Fix Cmds :")
            for h in report["install_hints"]:
                print(f"    $ {h}")

    sys.exit(0 if report["status"] == "ok" else 1)


if __name__ == "__main__":
    main()
