"""Exécuté DANS l'éditeur Unreal (Python) : importe un FBX comme Static Mesh.

Paramètres : variable d'environnement UE_BRIDGE_ARGS = {"fbx": ..., "destination": "/Game/...", "result": ...}
"""
import json
import os

import unreal

args = json.loads(os.environ["UE_BRIDGE_ARGS"])

task = unreal.AssetImportTask()
task.set_editor_property("filename", args["fbx"])
task.set_editor_property("destination_path", args["destination"])
task.set_editor_property("automated", True)
task.set_editor_property("save", True)
task.set_editor_property("replace_existing", True)

unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])

imported = [str(p) for p in task.get_editor_property("imported_object_paths")]
result = {"ok": len(imported) > 0, "imported": imported, "destination": args["destination"]}
with open(args["result"], "w", encoding="utf-8") as fh:
    json.dump(result, fh)
unreal.log("UE_BRIDGE import_fbx -> " + json.dumps(result))
