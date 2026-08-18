# Rapports

L'option `--report` génère un rapport décrivant l'état de la synchronisation, avant
et après exécution.

## Format

Le format est déterminé par l'extension du chemin fourni :

- `--report rapport.html` → rapport HTML
- toute autre extension (ou aucune) → rapport texte

## Contenu

Le rapport liste, pour chaque catégorie :

- `missing` — fichiers présents dans la source mais absents de la destination
- `to_update` — fichiers présents des deux côtés mais dont le contenu diffère
- `identical` — fichiers identiques (taille, date et checksum)
- `copied` — fichiers effectivement copiés lors de la synchronisation
- `updated` — fichiers effectivement mis à jour lors de la synchronisation
- `skipped` — fichiers ignorés (conflit, confirmation refusée, fichier absent de la
  source)
- `errors` — fichiers dont la lecture ou le calcul du checksum a échoué

Un même fichier n'apparaît jamais dans deux catégories de résultat pour une
synchronisation réelle : par exemple, un fichier copié disparaît de `missing` une
fois traité.

## Mode `--verbose`

Avec `--verbose`, chaque fichier traité est affiché dans la console au fur et à
mesure (`[copié]`, `[mis à jour]`, `[ignoré]`, `[identique]`, `[erreur]`), en plus
d'être consigné dans le rapport.
