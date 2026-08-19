# AGENTS.md

Instructions pour les agents (Claude Code, Codex, etc.) travaillant sur ce dépôt.

## Aperçu du projet

`sync-on-you` est un petit outil Python (package `src/sync_on_you`) qui synchronise
un répertoire source vers un répertoire destination, en comparant les fichiers par
chemin relatif, taille, date de modification (mtime) et checksum SHA256.

- `src/sync_on_you/sync.py` — logique de comparaison (`compare_directories`) et de
  synchronisation (`sync_directories`). Aucune dépendance à argparse ou à l'I/O console
  hors `print()` de résumé et `input()` pour le mode interactif.
- `src/sync_on_you/cli.py` — point d'entrée CLI (`sync-on-you`, voir
  `[project.scripts]` dans `pyproject.toml`), parsing des arguments et écriture des
  rapports (texte ou HTML selon l'extension du fichier `--report`).
- `tests/` — tests pytest (`test_sync.py` pour la logique, `test_cli.py` pour la CLI).

## Environnement

Un environnement conda nommé `sync-on-you` existe localement
(`environment.yml`), avec Python 3.12, pytest, et le package installé en mode éditable
(`pip install -e .`). Créé via `conda env create -f environment.yml` s'il n'existe pas
encore.

Le `python` du PATH par défaut n'est pas utilisable (absent sur Windows, version 3.9
trop ancienne sur macOS) — utiliser l'interpréteur de l'environnement conda
explicitement.

Sur Windows :

```bash
"/c/Users/Jean-David/miniforge3/envs/sync-on-you/python" -m pytest -q
```

Sur macOS :

```bash
~/miniforge3/envs/sync-on-you/bin/python -m pytest -q
```

Ou, dans un shell où l'environnement conda est activé :

```bash
conda activate sync-on-you
pytest -q
```

## Lancer les tests

Toujours lancer la suite complète avant de considérer une tâche terminée :

```bash
pytest -q
```

## Conventions du projet

- Toute nouvelle option CLI documentée dans `README.md` doit être réellement
  implémentée dans `cli.py` (et testée) — ne jamais laisser le README et le code
  diverger.
- `compare_directories` classe deux fichiers comme "identiques" seulement si taille,
  mtime ET checksum SHA256 correspondent tous les trois. `sync_directories` doit
  ensuite considérer deux fichiers comme identiques en contenu dès que le **checksum**
  correspond, indépendamment du mtime (touch sans modification de contenu ne doit
  jamais déclencher une copie inutile).
- Les erreurs de lecture/hachage d'un fichier individuel (permission refusée, fichier
  verrouillé, etc.) doivent être capturées et ajoutées à `report["errors"]` sans jamais
  interrompre la synchronisation des autres fichiers.
- Les listes du rapport final (`missing`, `to_update`, `copied`, `updated`, `skipped`,
  `errors`, `identical`) ne doivent jamais se chevaucher pour un même fichier après une
  synchronisation réelle (non dry-run) : un fichier traité doit apparaître dans une
  seule catégorie de résultat (ex. `copied`), pas aussi dans `missing`.
- Le format du rapport (`--report chemin.html` vs texte) est déterminé par l'extension
  du chemin fourni ; ce choix doit rester cohérent à chaque écriture du rapport (état
  initial ET état final après synchronisation).
- Par défaut (sans `--force`), `sync_directories` ne synchronise que dans le sens
  source → destination et **ne doit jamais écraser un fichier destination dont le
  mtime est plus récent que celui de la source** : ce cas est traité comme un conflit
  (`skip`, raison "destination plus récente (conflit)"), même en mode `--dry-run`.
  `--force` outrepasse cette protection. Ne pas retirer cette vérification lors de
  futures modifications de la boucle `to_update` dans `sync.py`.

- Tout test qui s'appuie sur la comparaison des mtimes (protection anti-conflit
  "destination plus récente") doit fixer explicitement les dates via `os.utime`.
  Deux `write_text()` consécutifs donnent le même mtime sur Windows mais des mtimes
  distincts sur macOS/Linux (résolution à la nanoseconde), ce qui rend le test
  dépendant de la plateforme.

## Historique des correctifs notables

Voir les tests dans `tests/test_sync.py` et `tests/test_cli.py` pour la couverture des
bugs corrigés (duplication des entrées de rapport, copie inutile sur simple différence
de date, crash sur fichier illisible, écrasement du rapport HTML par le format texte,
option `--strict` manquante à la CLI, résumé console `--dry-run` toujours à zéro).

`sync_directories` accepte un paramètre `verbose: bool = False` (option CLI
`--verbose`) qui affiche une ligne par fichier traité (`[copié]`, `[mis à jour]`,
`[ignoré]`, `[identique]`, `[erreur]`, `[à copier]`, `[à mettre à jour]`) au fur et à
mesure du traitement, via le helper `_record()` dans `sync.py`. Toute nouvelle branche
de décision ajoutée à `sync_directories` doit passer par `_record()` plutôt que
d'ajouter directement à `report.decisions`, pour rester couverte par `--verbose`.

Point d'attention : le résumé console imprimé par `sync_directories` (paramètre
`summary=True`) doit utiliser des compteurs différents selon le mode. En dry-run,
`report.copied`/`report.updated` restent toujours vides par construction (rien n'est
réellement copié) — le résumé doit donc s'appuyer sur `report.missing`/`report.to_update`
(qui contiennent les fichiers qui *seraient* copiés/mis à jour), sous peine d'afficher
"Copiés: 0, mis à jour: 0" même quand il y a des fichiers en attente.
