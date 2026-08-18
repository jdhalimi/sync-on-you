# sync-on-you

`sync-on-you` est un outil en ligne de commande qui synchronise le contenu d'un
répertoire source vers un répertoire de destination, en comparant les fichiers par
chemin relatif, taille, date de modification et checksum SHA256.

## Pourquoi cet outil ?

- Fonctionne partout où Python est installé, sans dépendance externe (pas besoin de
  WSL ou d'un binaire tiers sous Windows).
- Mode interactif pour confirmer chaque copie ou remplacement fichier par fichier.
- Génère un rapport HTML ou texte listant précisément ce qui a été fait.
- Protège par défaut les fichiers de destination plus récents que la source.

Voir [Différence avec rsync](rsync.md) pour une comparaison détaillée.

## Pour commencer

1. [Installation](installation.md)
2. [Utilisation](usage.md)
3. [Rapports](rapports.md)
