# EFF-QUANT-TP2 — Analyse de mesures expérimentales

Scripts Python utilisés pour traiter et tracer les mesures du TP. Les données
brutes sont conservées dans `data/`, organisées par journée d'expérience.

## Contenu

| Script | Analyse |
| --- | --- |
| `internal_resistivity.py` | Tension en fonction du courant pour la résistance interne (jour 3) |
| `diag_ip_multiple.py` | Tracé des mesures intensité-puissance avec correction de la ligne de base (jour 3) |
| `tangent_zero_crossings.py` | Calcul des tangentes et de leur seuil en fonction de la température (jour 3) |
| `polarisateur_deg.py` | Mesure moyenne en fonction de l'angle du polariseur (jour 3) |
| `dist_spatial_horizontal.py` | Profils spatiaux horizontaux selon le courant et la température (jour 3) |
| `dist_spatial_vert.py` | Profils spatiaux verticaux selon le courant et la température (jour 2) |
| `spectrometrie.py` | Spectres selon le courant et la température (jour 3) |
| `resistance_test.py` | Tracés des mesures de résistance du jour 1 |
| `bell_curve_fit.py` | Fonction partagée d'ajustement gaussien utilisée par les profils spatiaux |

Les scripts écrivent leurs graphiques dans les dossiers de données concernés.
Ces images sont des sorties générées et ne sont pas incluses dans le dépôt.

## Prérequis

- Python 3.10 ou plus récent
- NumPy
- Matplotlib

## Installation

Depuis la racine du projet :

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Sous Windows, activez l'environnement avec `.venv\Scripts\activate`.

## Exécution

Lancer le script voulu depuis la racine du projet, par exemple :

```bash
python dist_spatial_vert.py
```

Les chemins vers les données sont construits relativement aux scripts. Les
fichiers portant l'extension `.xls` utilisés par les scripts sont des fichiers
texte numériques, et non des classeurs Excel.

## Données

Le dossier `data/` contient les mesures brutes et les fichiers de référence.
Les scripts disponibles ne traitent pas nécessairement tous les jeux de
données présents.
