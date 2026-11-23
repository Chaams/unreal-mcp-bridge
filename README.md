# unreal-mcp-bridge

Serveur **MCP** qui pilote **Unreal Engine** en ligne de commande (`UnrealEditor-Cmd`, sans interface) :

| Outil MCP | Rôle |
|---|---|
| `import_fbx(fbx_path, destination, project)` | Importe un FBX comme Static Mesh (script Python exécuté dans l'éditeur) |
| `list_assets(path, project)` | Liste les assets du projet sous un chemin |
| `run_automation_tests(test_filter, project)` | Lance les tests d'automatisation Unreal et renvoie un résumé (réussis, échoués, noms des échecs) |

Complète [blender-mcp-pipeline](https://github.com/Chaams/blender-mcp-pipeline) (qui produit les FBX) et
[unreal-gameplay-automation](https://github.com/Chaams/unreal-gameplay-automation) (les tests C++ à lancer).

## Installer et lancer

```bash
pip install -r requirements.txt
set UE_ROOT=C:\Program Files\Epic Games\UE_5.4     # facultatif : détection automatique
set UE_PROJECT=C:\Chemin\MonJeu\MonJeu.uproject
pytest -v                                           # 7 tests purs + intégration avec le vrai Unreal (ignorée si absent)
python -m src.server
```

```json
{ "mcpServers": { "unreal-bridge": { "command": "python", "args": ["-m", "src.server"] } } }
```

## À savoir
- Le projet doit activer les plugins `PythonScriptPlugin` et `EditorScriptingUtilities`.
- En mode `-nullrhi`, le plugin **Bridge** (Quixel) fait planter le moteur : désactivez-le dans le `.uproject`
  (`{"Name": "Bridge", "Enabled": false}`). Les tests d'intégration le font déjà.
- Les paramètres des scripts passent par la variable d'environnement `UE_BRIDGE_ARGS` (JSON) pour éviter
  les problèmes de guillemets et d'espaces dans les chemins Windows.
- Testé avec Unreal Engine 5.4 : import réel d'un FBX généré par Blender.
