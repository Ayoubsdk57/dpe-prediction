"""Étape 4 : nettoie les DPE bruts et écrit un fichier propre."""

from pathlib import Path

import pandas as pd

PROJET = Path(__file__).parent.parent
BRUT = PROJET / "data" / "raw" / "dpe_maisons_95.csv"
PROPRE = PROJET / "data" / "processed" / "maisons_propres.csv"


def journal(avant, apres, raison):
    """Affiche combien de lignes une décision a retirées."""
    print(f"{raison} : {len(avant) - len(apres)} lignes retirées, {len(apres)} restantes")


if __name__ == "__main__":
    df = pd.read_csv(BRUT, dtype={"version_dpe": str}, low_memory=False)
    print(f"Départ : {len(df)} lignes")

    # Décision 1 : surface entre 20 et 400 m²
    # Raison : au-delà, erreurs de saisie probables (0,15 % des lignes)
    avant = df
    df = df[df["surface_habitable_logement"].between(20, 400)]
    journal(avant, df, "Surface hors 20-400 m²")

    # Décision 2 : ...

    print(df["etiquette_dpe"].value_counts(normalize=True).sort_index())
    df.to_csv(PROPRE, index=False)
