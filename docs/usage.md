# Utilisation

## Commande de base

```bash
sync-on-you --source ./source --destination ./destination
```

Sans option supplémentaire, la commande copie les fichiers manquants et met à jour
les fichiers dont le contenu diffère, dans le sens source → destination, puis
affiche un résumé dans la console.

## Options principales

| Option | Description |
| --- | --- |
| `--source` | Répertoire source (obligatoire) |
| `--destination` | Répertoire destination (obligatoire) |
| `--interactive` | Demande une confirmation avant de copier ou remplacer chaque fichier |
| `--force` | Écrase automatiquement les fichiers en conflit sans confirmation |
| `--dry-run` | Simule les actions sans modifier la destination |
| `--report` | Chemin du fichier de rapport (`.html` ou texte) |
| `--no-summary` | N'affiche pas le résumé final dans la console |
| `--verbose` | Affiche chaque fichier traité au fur et à mesure |
| `--strict` | Termine avec un code de sortie non nul si des erreurs sont rencontrées |

## Exemples

Simuler une synchronisation avant de l'exécuter réellement :

```bash
sync-on-you --source ./source --destination ./destination --dry-run --verbose
```

Synchronisation interactive, avec confirmation fichier par fichier :

```bash
sync-on-you --source ./source --destination ./destination --interactive
```

Synchronisation forcée, avec rapport HTML, adaptée à un usage automatisé (CI, tâche
planifiée) où une erreur individuelle doit faire échouer la commande :

```bash
sync-on-you --source ./source --destination ./destination --force --strict --report ./rapport.html
```

## Gestion des conflits

Par défaut, si le contenu diffère mais que le fichier de destination est **plus
récent** que celui de la source, il n'est pas écrasé : il est marqué comme ignoré
(conflit). Utilisez `--force` pour forcer l'écrasement source → destination même
dans ce cas.

Les fichiers sont comparés par taille, date de modification et checksum SHA256 ; un
simple changement de date sans changement de contenu n'entraîne pas de copie
inutile.
