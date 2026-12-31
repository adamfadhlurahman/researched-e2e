"""Zero-dependency environment & ecosystem readiness checker for Kit Kajian."""

from __future__ import annotations

import importlib
import json
import pathlib
import platform
import shutil
import sys
import urllib.request


CORE_PACKAGES = [
    ("docx", "python-docx"),
    ("lxml", "lxml"),
    ("pymupdf", "pymupdf"),
    ("pypdf", "pypdf"),
    ("openpyxl", "openpyxl"),
    ("matplotlib", "matplotlib"),
    ("pptx", "python-pptx"),
    ("PIL", "Pillow"),
]

OPTIONAL_DATA_PACKAGES = [
    ("pandas", "pandas"),
    ("statsmodels", "statsmodels"),
    ("scipy", "scipy"),
]


def check_zotero_local_api() -> tuple[bool, str]:
    url = "http://127.0.0.1:23119/api/users/0/collections?limit=5"
    try:
        with urllib.request.urlopen(urllib.request.Request(url), timeout=2) as resp:
            if resp.status == 200:
                cols = json.loads(resp.read().decode("utf-8"))
                return True, f"Active ({len(cols)} collections detected)"
    except Exception as exc:
        return False, f"Not running / Zotero Desktop closed ({exc.__class__.__name__})"
    return False, "No response"


def detect_research_apps() -> list[tuple[str, str]]:
    """Detect locally installed quantitative & qualitative research apps (optional)."""
    import glob as _glob
    import os as _os

    checks = [
        ("Stata", ["stata-mp", "stata-se", "stata-be", "stata"], [r"C:\Program Files\Stata*\Stata*.exe", "/Applications/Stata/*.app"]),
        ("SPSS", ["stats"], [r"C:\Program Files\IBM\SPSS*\Statistics\*\stats.exe", "/Applications/IBM SPSS Statistics*/SPSS Statistics.app"]),
        ("EViews", ["eviews"], [r"C:\Program Files\EViews*\EViews*.exe", r"C:\Program Files (x86)\EViews*\EViews*.exe"]),
        ("R", ["Rscript"], [r"C:\Program Files\R\R-*\bin\Rscript.exe", "/usr/local/bin/Rscript"]),
        ("RStudio", ["rstudio"], [r"C:\Program Files\RStudio\rstudio.exe", "/Applications/RStudio.app"]),
        ("jamovi", ["jamovi"], [r"C:\Program Files\jamovi*\bin\jamovi.exe", "/Applications/jamovi.app"]),
        ("JASP", ["jasp"], [r"C:\Program Files\JASP*\JASP.exe", "/Applications/JASP.app"]),
        ("SmartPLS", ["smartpls"], [r"C:\Program Files\SmartPLS*\SmartPLS*.exe", "/Applications/SmartPLS*.app"]),
        ("NVivo", ["nvivo"], [r"C:\Program Files\QSR\NVivo*\NVivo.exe", r"C:\Program Files\Lumivero\NVivo*\NVivo.exe", "/Applications/NVivo*.app"]),
        ("ATLAS.ti", ["atlasti"], [r"C:\Program Files\Scientific Software\ATLASti*\*.exe", "/Applications/ATLAS.ti*.app"]),
        ("MAXQDA", ["maxqda"], [r"C:\Program Files\MAXQDA*\MAXQDA*.exe", "/Applications/MAXQDA*.app"]),
        ("QualCoder", ["qualcoder"], [r"C:\Program Files\QualCoder*\*.exe", "/Applications/QualCoder*.app"]),
        ("Taguette", ["taguette"], []),
    ]
    found: list[tuple[str, str]] = []
    for label, bins, globs in checks:
        hit = None
        for b in bins:
            w = shutil.which(b)
            if w:
                hit = w
                break
        if not hit:
            for pat in globs:
                matches = sorted(_glob.glob(pat))
                if matches:
                    hit = matches[-1]
                    break
        if hit and _os.path.exists(hit):
            found.append((label, hit))
    return found


def print_research_apps_status() -> None:
    import importlib.util as _iu

    has_prs = _iu.find_spec("pyreadstat") is not None
    print("\nOptional Quant/Qual Bridges (docs/QUANT_QUAL_APPS.md):")
    print(f"   [{'OK' if has_prs else 'OPT'}] pyreadstat (native SPSS .sav / Stata .dta export via export_quant_bundle.py)")
    found = detect_research_apps()
    if found:
        names = ", ".join(name for name, _ in found)
        print(f"   [OK]  Detected apps: {names}")
    else:
        print("   [INFO] No desktop quant/qual apps detected (Layer 1 bundles + Python/R/REFI-QDA still work offline)")


def main() -> None:
    root = pathlib.Path(__file__).resolve().parent.parent
    print("=== KIT KAJIAN REVAMPED (UNIVERSAL RESEARCH KIT) READINESS CHECK ===")
    print(f"Python   : {platform.python_version()} ({sys.executable})")
    print(f"Workspace: {root}")

    missing_core: list[str] = []
    print("\n1. Required Python Packages:")
    for mod, pkg in CORE_PACKAGES:
        try:
            importlib.import_module(mod)
            print(f"   [OK]      {pkg}")
        except ImportError:
            missing_core.append(pkg)
            print(f"   [MISSING] {pkg}")

    print("\n2. Optional Data Analysis Packages:")
    for mod, pkg in OPTIONAL_DATA_PACKAGES:
        try:
            importlib.import_module(mod)
            print(f"   [OK]      {pkg}")
        except ImportError:
            print(f"   [OPT]     {pkg} (install later if running Python/SEM/econometrics)")

    zot_ok, zot_msg = check_zotero_local_api()
    print(f"\n3. Zotero Desktop Local API : {'[OK]' if zot_ok else '[INFO]'} {zot_msg}")

    skills_dir = root / ".agents" / "skills"
    skills = sorted(d.name for d in skills_dir.iterdir() if d.is_dir() and (d / "SKILL.md").exists()) if skills_dir.exists() else []
    print(f"4. Bundled Local Skills     : {len(skills)} active skills")

    cfg_exists = (root / "kajian_config.json").exists()
    print(f"5. Configuration File       : {'kajian_config.json found' if cfg_exists else 'Not created yet (auto-created in Phase 0)'}")

    bp_exists = (root / "03. Drafts" / "template_blueprint.json").exists()
    print(f"6. Active Template Blueprint: {'template_blueprint.json found' if bp_exists else '[INFO] Will inspect user template from 00. Templates/ or use Clean IMRaD'}")

    v_id = (root / "03. Drafts" / "voice_profile_id.md").exists()
    v_en = (root / "03. Drafts" / "voice_profile_en.md").exists()
    print(f"7. Author Voice Profiles    : ID={'Ready' if v_id else 'Optional'} | EN={'Ready' if v_en else 'Optional'}")

    tex_bin = shutil.which("pdflatex") or shutil.which("xelatex") or shutil.which("latexmk")
    print(f"8. Optional LaTeX Compiler  : {'[OK] Installed (' + tex_bin + ')' if tex_bin else '[INFO] Not installed (Overleaf .zip bundle still generated cleanly)'}")

    canva_cli = shutil.which("canva")
    print(f"9. Optional Canva CLI       : {'[OK] Installed (' + canva_cli + ')' if canva_cli else '[INFO] Not installed (use Canva MCP or .pptx export)'}")

    lo_or_win = (sys.platform == "win32") or bool(shutil.which("soffice") or shutil.which("libreoffice"))
    print(f"10. PPTX Visual PNG Renderer: {'[OK] Available (PowerPoint COM / LibreOffice)' if lo_or_win else '[INFO] Install LibreOffice for automated slide PNG previews'}")

    print_research_apps_status()

    if missing_core:
        print(f"\nACTION: Run 'pip install {' '.join(missing_core)}' or 'powershell -ExecutionPolicy Bypass -File scripts/setup.ps1'")
        sys.exit(1)
    print("\nSTATUS: All core components are ready.")


if __name__ == "__main__":
    main()
