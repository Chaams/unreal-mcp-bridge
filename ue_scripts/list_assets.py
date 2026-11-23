"""Exécuté DANS l'éditeur Unreal (Python) : liste les assets sous un chemin.

Paramètres : variable d'environnement UE_BRIDGE_ARGS = {"path": "/Game", "result": ...}
"""
import json
import os

import unreal

args = json.loads(os.environ["UE_BRIDGE_ARGS"])
assets = [str(a) for a in unreal.EditorAssetLibrary.list_assets(args["path"], recursive=True, include_folder=False)]
with open(args["result"], "w", encoding="utf-8") as fh:
    json.dump(sorted(assets), fh)
unreal.log(f"UE_BRIDGE list_assets {args['path']} -> {len(assets)} assets")
