# Prédire la classe énergétique (DPE) d'une maison

Ce projet prédit la classe DPE (de A à G) des maisons du Val-d'Oise à partir de caractéristiques
simples : surface, période de construction, chauffage, isolation. Il explique ensuite les
prédictions et estime quels travaux aideraient le plus les passoires thermiques (classes F et G).

Données : [DPE des logements existants](https://data.ademe.fr/datasets/dpe03existant), publiées par
l'ADEME sous Licence Ouverte.

## Résultats

Mesurés une seule fois, sur 11 303 maisons jamais vues par le modèle :

| | Toujours répondre D | LightGBM sans isolation | **LightGBM** |
|---|---|---|---|
| Bonnes réponses (7 classes) | 35,8 % | 50,2 % | **57,2 %** |
| F1 macro | 0,075 | 0,442 | **0,521** |
| Passoires repérées (F ou G) | 0 % | 47,8 % | **66,5 %** |

- 95 % des prédictions sont justes ou à une classe d'écart.
- Quand le modèle annonce une passoire, il a raison dans 74,4 % des cas.
- La classe F est la moins bien reconnue (31 %) : elle est souvent confondue avec E et G.

## Méthode

1. **Collecte** : 56 761 DPE téléchargés par l'API de l'ADEME, avec contrôle du nombre de lignes.
2. **Base SQL** : chargement dans SQLite (types, contraintes) et requêtes d'exploration.
3. **Nettoyage** : 9 décisions, chacune justifiée dans le code. 56 516 maisons gardées (99,6 %).
4. **Découpage** : 60 % entraînement, 20 % validation, 20 % test, avec les mêmes proportions de classes.
5. **Modèles** : quatre modèles comparés sur la validation.
6. **Explication** : SHAP, puis simulation de rénovations.

### Éviter les fuites de données

- Les consommations et les émissions servent à calculer la classe DPE. Elles contrôlent la qualité
  des données, mais ne sont jamais données au modèle.
- Tous les DPE d'une même adresse sont dans le même ensemble. Avec un découpage au hasard, 27 % des
  maisons de test auraient eu une adresse déjà vue à l'entraînement.
- Les médianes et les échelles sont calculées sur l'entraînement uniquement.

### Choix du modèle (scores de validation)

| Modèle | Bonnes réponses | F1 macro | Passoires repérées |
|---|---|---|---|
| Classe majoritaire | 35,8 % | 0,075 | 0 % |
| Régression logistique | 56,7 % | 0,544 | 59,0 % |
| Forêt aléatoire | 56,5 % | 0,539 | 59,7 % |
| **LightGBM** | **57,5 %** | 0,542 | **65,2 %** |

Les trois derniers sont très proches. LightGBM est retenu parce qu'il repère plus de passoires.

## Ce qui pèse dans les prédictions

D'après SHAP, l'isolation représente environ 43 % du poids total, dont 24 % pour les murs. Viennent
ensuite la période de construction (12 %), le générateur de chauffage (11 %) et la surface (10 %).

## Simulation de rénovations

Sur les maisons de validation que le modèle classe F ou G, on modifie une caractéristique, puis on
redemande une prédiction :

| Travaux simulés | Maisons concernées | Sorties de F/G selon le modèle |
|---|---|---|
| Pompe à chaleur | 2 022 | 100 % |
| Isolation des murs | 2 005 | 96 % |
| Fenêtres et portes | 1 014 | 49 % |
| Isolation du toit | 1 665 | 44 % |
| VMC hygroréglable | 1 712 | 41 % |
| Plancher bas | 1 638 | 15 % |

**Ces gains sont estimés et sans doute trop optimistes.** Le modèle compare des maisons différentes,
jamais la même avant et après travaux, et les maisons aux murs bien isolés ont souvent été rénovées
ailleurs aussi. Les données réelles vont dans le même sens : parmi des maisons d'avant 1975
comparables, 10 % sont des passoires quand les murs sont bien isolés, contre 67 % sinon.

## Limites

- Le projet couvre les maisons d'un seul département. Rien ne garantit les mêmes scores ailleurs.
- Le niveau d'isolation est évalué pendant le diagnostic. Sans lui, le score tombe à 50,2 %.
- Il manque des informations utilisées par le vrai calcul, comme la surface des murs et des fenêtres.
- La simulation ne tient compte ni du coût ni de la faisabilité des travaux.
- Le modèle ne remplace pas un diagnostic réalisé par un professionnel.

## Lancer le projet

Avec Python 3.12, sous Windows (PowerShell) :

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Puis, dans cet ordre :

```powershell
.\.venv\Scripts\python.exe src/collecte.py            # télécharge les DPE (environ 2 min)
.\.venv\Scripts\python.exe src/base.py                # crée la base SQLite
.\.venv\Scripts\python.exe src/nettoyage.py           # nettoie les données
.\.venv\Scripts\python.exe src/decoupage.py           # entraînement, validation, test
.\.venv\Scripts\python.exe src/modeles.py             # compare les modèles
.\.venv\Scripts\python.exe src/evaluation_finale.py   # score sur le test
.\.venv\Scripts\python.exe src/explication.py         # SHAP
.\.venv\Scripts\python.exe src/renovation.py          # simulation des travaux
```

Pour lancer une requête SQL :

```powershell
.\.venv\Scripts\python.exe src/requete.py sql/02_chauffage.sql
```

Les données ne sont pas dans le dépôt : elles se retéléchargent. L'ADEME met sa base à jour
régulièrement, donc les chiffres peuvent légèrement changer. Ceux de ce README viennent des données
téléchargées le 10 décembre 2026.

## Organisation

```
data/    données brutes et nettoyées (non versionnées)
sql/     structure de la base et requêtes d'exploration
src/     scripts Python, un par étape
```

## Outils

Python, pandas, SQL (SQLite), scikit-learn, LightGBM, SHAP
