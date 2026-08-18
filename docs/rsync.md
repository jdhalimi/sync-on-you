# Différence avec rsync

`rsync` reste l'outil de référence pour synchroniser des répertoires, en particulier
en local sur Linux/macOS ou via SSH. `sync-on-you` ne cherche pas à le remplacer :
c'est un outil plus modeste, pensé pour un besoin différent.

- **Portabilité Windows sans dépendance externe** : `rsync` n'est pas installé
  nativement sur Windows (il faut WSL, Cygwin ou un binaire tiers). `sync-on-you`
  est un simple package Python, installable avec `pip` partout où Python tourne.
- **Confirmation interactive fichier par fichier** (`--interactive`) : `rsync`
  n'offre pas de mode où l'on confirme chaque copie/écrasement individuellement ; il
  est conçu pour tourner de façon non interactive.
- **Rapport HTML ou texte** (`--report`) : `sync-on-you` peut produire un rapport
  lisible (HTML ou texte) listant précisément les fichiers manquants, mis à jour,
  ignorés ou en erreur — utile pour audit ou revue humaine, alors que `rsync`
  s'appuie sur des logs bruts (`--itemize-changes`, `-v`) à interpréter soi-même.
- **Protection anti-écrasement basée sur la date de destination** : par défaut,
  `sync-on-you` refuse d'écraser un fichier de destination plus récent que la
  source (sauf `--force`), un comportement de sécurité différent des heuristiques
  par défaut de `rsync`.
- **Simplicité et lisibilité du code** : `sync-on-you` est un script Python court et
  compréhensible en quelques minutes, adapté quand on veut auditer ou modifier
  facilement la logique de synchronisation — plutôt qu'utiliser l'algorithme delta
  de `rsync`, bien plus performant sur de gros volumes ou des transferts réseau,
  mais aussi bien plus complexe.

En résumé : préférez `rsync` pour la performance (algorithme delta, compression,
transfert réseau efficace) et son écosystème éprouvé ; préférez `sync-on-you` pour
un usage local simple sur Windows, un contrôle interactif fin, et un rapport de
synchronisation exploitable directement.
