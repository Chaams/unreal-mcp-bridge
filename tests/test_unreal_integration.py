"""Test d'intégration avec le VRAI Unreal Engine (≈ 1 min). Ignoré automatiquement si Unreal est absent.

Crée un projet vide temporaire, importe un FBX généré par Blender (tests/fixtures) et relit les assets.
"""
import json
from pathlib import Path

import pytest

from src import ue_runner

FBX = Path(__file__).parent / "fixtures" / "SM_WoodenCrate.fbx"

try:
    ue_runner.find_editor_cmd()
    HAS_UE = True
except ue_runner.UnrealNotFound:
    HAS_UE = False

pytestmark = pytest.mark.skipif(not HAS_UE, reason="Unreal Engine non installé")


@pytest.fixture(scope="module")
def project(tmp_path_factory):
    folder = tmp_path_factory.mktemp("ue_project")
    uproject = folder / "Test.uproject"
    uproject.write_text(json.dumps({
        "FileVersion": 3, "EngineAssociation": "5.4", "Category": "", "Description": "",
        "Plugins": [
            {"Name": "PythonScriptPlugin", "Enabled": True},
            {"Name": "EditorScriptingUtilities", "Enabled": True},
            {"Name": "Bridge", "Enabled": False},  # ce plugin plante en mode sans interface (-nullrhi)
        ]}), encoding="utf-8")
    return str(uproject)


def test_import_fbx_creates_static_mesh(project):
    result = ue_runner.import_fbx(project, str(FBX), "/Game/Props")
    assert result["ok"]
    assert result["imported"] == ["/Game/Props/SM_WoodenCrate.SM_WoodenCrate"]


def test_list_assets_sees_imported_mesh(project):
    assert "/Game/Props/SM_WoodenCrate.SM_WoodenCrate" in ue_runner.list_assets(project, "/Game")
