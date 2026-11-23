"""Serveur MCP « unreal-bridge » : importe des assets et lance les tests d'automatisation d'un projet Unreal.

Variables d'environnement : UE_ROOT (dossier du moteur, facultatif) et UE_PROJECT (chemin du .uproject).
Lancer :  python -m src.server
"""
from __future__ import annotations

import os

from mcp.server.fastmcp import FastMCP

from . import ue_runner

mcp = FastMCP("unreal-bridge")


def _project(project: str | None) -> str:
    project = project or os.environ.get("UE_PROJECT")
    if not project:
        raise ValueError("précisez `project` ou définissez UE_PROJECT (chemin du .uproject)")
    return project


@mcp.tool()
def import_fbx(fbx_path: str, destination: str = "/Game/Imported", project: str | None = None) -> dict:
    """Importe un FBX dans le projet Unreal comme Static Mesh (éditeur lancé sans interface)."""
    return ue_runner.import_fbx(_project(project), fbx_path, destination)


@mcp.tool()
def list_assets(path: str = "/Game", project: str | None = None) -> list[str]:
    """Liste les assets du projet sous un chemin de contenu."""
    return ue_runner.list_assets(_project(project), path)


@mcp.tool()
def run_automation_tests(test_filter: str = "Project", project: str | None = None) -> dict:
    """Lance les tests d'automatisation Unreal (ex. filtre « MyGame.Gameplay ») et renvoie le résumé."""
    return ue_runner.run_automation_tests(_project(project), test_filter)


if __name__ == "__main__":
    mcp.run()
