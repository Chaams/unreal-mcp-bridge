"""Pilote Unreal Engine en ligne de commande (UnrealEditor-Cmd, sans interface) :
exécution de scripts Python dans l'éditeur et lancement des tests d'automatisation.

Les fonctions `build_*`, `_to_command_line` et `parse_report` sont pures (testables sans Unreal installé).
Les paramètres des scripts passent par la variable d'environnement UE_BRIDGE_ARGS (JSON) : cela évite
tout problème de guillemets ou d'espaces dans les chemins.
"""
from __future__ import annotations

import glob
import json
import os
import subprocess
import tempfile
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "ue_scripts"
COMMON_FLAGS = ["-unattended", "-nullrhi", "-nosplash", "-nopause", "-stdout", "-FullStdOutLogOutput"]


class UnrealNotFound(RuntimeError):
    pass


def find_editor_cmd() -> str:
    """UE_ROOT (dossier du moteur), sinon recherche dans les emplacements Epic habituels."""
    root = os.environ.get("UE_ROOT")
    if root:
        exe = Path(root) / "Engine" / "Binaries" / "Win64" / "UnrealEditor-Cmd.exe"
        if exe.exists():
            return str(exe)
    found = sorted(glob.glob(r"C:\Program Files\Epic Games\UE_*\Engine\Binaries\Win64\UnrealEditor-Cmd.exe"))
    if found:
        return found[-1]
    raise UnrealNotFound("Unreal Editor introuvable : définissez UE_ROOT (ex. C:\\Program Files\\Epic Games\\UE_5.4)")


def build_python_command(editor: str, project: str, script: str) -> list[str]:
    return [editor, project, f'-ExecutePythonScript="{script}"', *COMMON_FLAGS]


def build_automation_command(editor: str, project: str, test_filter: str, report_dir: str) -> list[str]:
    return [editor, project, f'-ExecCmds="Automation RunTests {test_filter}; Quit"',
            f'-ReportExportPath="{report_dir}"', *COMMON_FLAGS]


def _to_command_line(cmd: list[str]) -> str:
    """Ligne de commande Windows : les options `-Cle="valeur"` gardent leurs guillemets tels quels
    (subprocess les doublerait), les autres arguments sont quotés normalement."""
    return " ".join(a if a.startswith("-") and '="' in a else subprocess.list2cmdline([a]) for a in cmd)


def parse_report(report: dict) -> dict:
    """Résume un `index.json` de rapport d'automatisation Unreal."""
    tests = report.get("tests", [])
    failed = [t.get("fullTestPath", t.get("testDisplayName", "?")) for t in tests if t.get("state") not in ("Success", "Skipped")]
    failed_count = report.get("failed", len(failed))
    return {
        "succeeded": report.get("succeeded", 0),
        "succeeded_with_warnings": report.get("succeededWithWarnings", 0),
        "failed": failed_count,
        "total": len(tests),
        "failed_tests": failed,
        "ok": failed_count == 0 and len(tests) > 0,
    }


def _run(cmd: list[str], timeout: int, env: dict | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(_to_command_line(cmd), capture_output=True, text=True, timeout=timeout, env=env,
                          stdin=subprocess.DEVNULL)


def run_python(project: str, script: str, args: dict | None = None, timeout: int = 900) -> str:
    env = {**os.environ, "UE_BRIDGE_ARGS": json.dumps(args or {})}
    proc = _run(build_python_command(find_editor_cmd(), project, script), timeout, env)
    return proc.stdout + proc.stderr


def run_automation_tests(project: str, test_filter: str = "Project", timeout: int = 1800) -> dict:
    with tempfile.TemporaryDirectory() as report_dir:
        _run(build_automation_command(find_editor_cmd(), project, test_filter, report_dir), timeout)
        index = Path(report_dir) / "index.json"
        if not index.exists():
            raise RuntimeError("aucun rapport d'automatisation produit (filtre sans test, ou module non compilé ?)")
        return parse_report(json.loads(index.read_text(encoding="utf-8-sig")))


def import_fbx(project: str, fbx_path: str, destination: str = "/Game/Imported") -> dict:
    with tempfile.TemporaryDirectory() as tmp:
        result_file = str(Path(tmp) / "result.json")
        log = run_python(project, str(SCRIPTS / "import_fbx.py"),
                         {"fbx": fbx_path, "destination": destination, "result": result_file})
        if not Path(result_file).exists():
            raise RuntimeError("l'import n'a pas produit de résultat (plugin Python activé ?)\n" + log[-1500:])
        return json.loads(Path(result_file).read_text(encoding="utf-8"))


def list_assets(project: str, path: str = "/Game") -> list[str]:
    with tempfile.TemporaryDirectory() as tmp:
        result_file = str(Path(tmp) / "assets.json")
        log = run_python(project, str(SCRIPTS / "list_assets.py"), {"path": path, "result": result_file})
        if not Path(result_file).exists():
            raise RuntimeError("liste d'assets non produite (plugin Python activé ?)\n" + log[-1500:])
        return json.loads(Path(result_file).read_text(encoding="utf-8"))
