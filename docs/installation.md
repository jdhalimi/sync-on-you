# Installation

`sync-on-you` nécessite Python 3.10 ou supérieur.

## Avec pip

```bash
python -m pip install -e .
```

Cette commande installe le package en mode éditable et enregistre la commande
`sync-on-you` dans l'environnement Python actif.

## Avec conda

Un fichier `environment.yml` est fourni pour créer un environnement dédié avec
Python 3.12, pytest et le package installé en mode éditable :

```bash
conda env create -f environment.yml
conda activate sync-on-you
```

## Vérifier l'installation

```bash
sync-on-you --help
```
