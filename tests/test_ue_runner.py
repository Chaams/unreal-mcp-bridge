"""Tests unitaires purs (sans Unreal) : lignes de commande et lecture des rapports."""
import pytest

from src import ue_runner

EDITOR = r"C:\UE\UnrealEditor-Cmd.exe"
PROJECT = r"C:\Games\MyGame\MyGame.uproject"


def test_python_command_wraps_script_in_quotes():
    cmd = ue_runner.build_python_command(EDITOR, PROJECT, r"C:\My Tools\import.py")
    assert cmd[:2] == [EDITOR, PROJECT]
    assert r'-ExecutePythonScript="C:\My Tools\import.py"' in cmd
    assert "-nullrhi" in cmd and "-unattended" in cmd


def test_command_line_does_not_double_quotes():
    """Régression : subprocess doublait les guillemets (-Cle=""valeur""), Unreal ignorait alors le script."""
    line = ue_runner._to_command_line(
        ue_runner.build_python_command(r"C:\Epic Games\UE\Cmd.exe", PROJECT, r"C:\My Tools\a.py"))
    assert line.startswith('"C:\\Epic Games\\UE\\Cmd.exe"')
    assert r'-ExecutePythonScript="C:\My Tools\a.py"' in line
    assert '""' not in line


def test_automation_command_runs_filter_then_quits():
    cmd = ue_runner.build_automation_command(EDITOR, PROJECT, "MyGame.Gameplay", r"C:\out")
    assert '-ExecCmds="Automation RunTests MyGame.Gameplay; Quit"' in cmd
    assert '-ReportExportPath="C:\\out"' in cmd


def test_parse_report_success():
    report = {"succeeded": 3, "succeededWithWarnings": 0, "failed": 0,
              "tests": [{"fullTestPath": f"MyGame.Gameplay.Health.T{i}", "state": "Success"} for i in range(3)]}
    summary = ue_runner.parse_report(report)
    assert summary["ok"] and summary["total"] == 3 and summary["failed_tests"] == []


def test_parse_report_failure_lists_failed_tests():
    report = {"succeeded": 1, "failed": 1, "tests": [
        {"fullTestPath": "MyGame.Gameplay.Health.Damage", "state": "Success"},
        {"fullTestPath": "MyGame.Gameplay.Health.Death", "state": "Fail"}]}
    summary = ue_runner.parse_report(report)
    assert not summary["ok"] and summary["failed_tests"] == ["MyGame.Gameplay.Health.Death"]


def test_empty_report_is_not_ok():
    """Un filtre qui ne trouve aucun test ne doit pas passer pour un succès."""
    assert not ue_runner.parse_report({"succeeded": 0, "failed": 0, "tests": []})["ok"]


def test_missing_editor_raises(monkeypatch):
    monkeypatch.delenv("UE_ROOT", raising=False)
    monkeypatch.setattr(ue_runner.glob, "glob", lambda *_: [])
    with pytest.raises(ue_runner.UnrealNotFound):
        ue_runner.find_editor_cmd()
