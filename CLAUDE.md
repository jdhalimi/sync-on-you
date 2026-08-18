# CLAUDE.md

Ce fichier guide Claude Code sur ce dépôt. Les instructions détaillées (structure du
projet, environnement, commandes, conventions) sont dans [AGENTS.md](AGENTS.md) — les
lire avant toute modification.

Points clés à retenir :

- Lancer les tests avec l'interpréteur de l'environnement conda `sync-on-you`, pas
  `python`/`py` (indisponibles sur le PATH par défaut) : voir la section
  "Environnement" d'AGENTS.md.
- Ne jamais introduire de divergence entre `README.md` et `cli.py` : toute option
  documentée doit être implémentée et testée.
