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

    if missing_core:
        print(f"\nACTION: Run 'pip install {' '.join(missing_core)}' or 'powershell -ExecutionPolicy Bypass -File scripts/setup.ps1'")
        sys.exit(1)
    print("\nSTATUS: All core components are ready.")


if __name__ == "__main__":
    main()
