"""Étape 4 (fin) : sépare les maisons en entraînement, validation et test."""

from pathlib import Path

import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold

DOSSIER = Path(__file__).parent.parent / "data" / "processed"
CIBLE = "etiquette_dpe"
ADRESSE = "identifiant_ban"

# Colonnes retirées des fichiers donnés au modèle
A_RETIRER = [
    # Fuite de données : elles servent à calculer la classe
    "conso_5_usages_par_m2_ep", "emission_ges_5_usages_par_m2",
    # Elles ne décrivent pas la maison
    "identifiant_ban", "date_etablissement_dpe", "version_dpe",
]

if __name__ == "__main__":
    df = pd.read_csv(DOSSIER / "maisons_propres.csv", low_memory=False)

    # 1. Répartir les maisons en 5 parts, une adresse entière par part
    decoupeur = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=42)
    parts = [part for _, part in decoupeur.split(df, df[CIBLE], groups=df[ADRESSE])]

    # 2. 1 part pour le test, 1 pour la validation, 3 pour l'entraînement
    ensembles = {
        "test": df.iloc[parts[0]],
        "validation": df.iloc[parts[1]],
        "entrainement": df.drop(index=df.index[[*parts[0], *parts[1]]]),
    }

    # 3. Contrôler : aucune maison perdue, aucune adresse dans deux ensembles
    adresses = {nom: set(ensemble[ADRESSE]) for nom, ensemble in ensembles.items()}
    assert sum(len(e) for e in ensembles.values()) == len(df), "Maisons perdues"
    assert not adresses["entrainement"] & adresses["test"], "Adresse partagée"
    assert not adresses["entrainement"] & adresses["validation"], "Adresse partagée"
    assert not adresses["validation"] & adresses["test"], "Adresse partagée"

    # 4. Retirer les colonnes interdites et enregistrer
    for nom, ensemble in ensembles.items():
        ensemble.drop(columns=A_RETIRER).to_csv(DOSSIER / f"{nom}.csv", index=False)
        print(f"{nom} : {len(ensemble)} maisons ({len(ensemble) / len(df):.0%})")

    # 5. Comparer la part de chaque classe dans les trois ensembles
    print(pd.DataFrame({
        nom: ensemble[CIBLE].value_counts(normalize=True).sort_index().mul(100).round(1)
        for nom, ensemble in ensembles.items()
    }))
