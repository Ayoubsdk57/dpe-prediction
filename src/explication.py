"""Étape 6 : explique les prédictions de LightGBM avec SHAP."""

import numpy as np
import pandas as pd
import shap
from lightgbm import LGBMClassifier
from sklearn.pipeline import make_pipeline

from modeles import CLASSES, charger, preparer

NB_MAISONS = 3000  # échantillon : SHAP est long à calculer


def calculer_shap(modele, X):
    """Renvoie un tableau d'effets (maisons, caractéristiques, classes) et le score de départ."""
    preparation, lightgbm = modele[0], modele[-1]
    tableau = preparation.transform(X)
    if hasattr(tableau, "toarray"):
        tableau = tableau.toarray()
    explication = shap.TreeExplainer(lightgbm)
    effets = np.asarray(explication.shap_values(tableau))

    # Vérifier : départ + somme des effets = score du modèle
    scores = lightgbm.booster_.predict(tableau, raw_score=True)
    assert np.allclose(effets.sum(axis=1) + explication.expected_value, scores, atol=1e-6)

    # Le texte a été découpé en colonnes de 0 et de 1 : on additionne leurs effets par caractéristique
    noms = [nom.split("__", 1)[1] for nom in preparation.get_feature_names_out()]
    groupes = [
        [i for i, nom in enumerate(noms) if nom == colonne or nom.startswith(colonne + "_")]
        for colonne in X.columns
    ]
    assert sorted(i for groupe in groupes for i in groupe) == list(range(len(noms)))
    return np.stack([effets[:, groupe, :].sum(axis=1) for groupe in groupes], axis=1), explication.expected_value


if __name__ == "__main__":
    X_entrainement, y_entrainement = charger("entrainement")
    X_validation, y_validation = charger("validation")

    modele = make_pipeline(preparer(X_entrainement), LGBMClassifier(random_state=42, verbose=-1))
    modele.fit(X_entrainement, y_entrainement)

    X = X_validation.sample(NB_MAISONS, random_state=42)
    effets, depart = calculer_shap(modele, X)

    # 1. Toutes les maisons : poids moyen de chaque caractéristique, toutes classes confondues
    importance = pd.Series(np.abs(effets).mean(axis=(0, 2)), index=X.columns)
    print("\n=== Poids moyen dans les prédictions ===")
    print((importance / importance.sum()).sort_values(ascending=False).map("{:.1%}".format))

    # 2. Classe G : effet moyen de chaque valeur sur le score de G
    g = CLASSES.index("G")
    effets_g = pd.DataFrame(effets[:, :, g], columns=X.columns, index=X.index)
    for colonne in [
        "qualite_isolation_murs", "isolation_toit", "type_energie_principale_chauffage", "periode_construction",
    ]:
        tableau = effets_g[colonne].groupby(X[colonne]).agg(["mean", "size"]).sort_values("mean")
        print(f"\n=== Effet sur le score de G : {colonne} ===")
        print(tableau.round(2))

    # 3. Une maison : pourquoi le modèle répond-il G ?
    reponses = pd.Series(modele.predict(X), index=X.index)
    maison = X.index[(reponses == "G") & (y_validation[X.index] == "G")][0]
    detail = pd.DataFrame({"valeur": X.loc[maison], "effet": effets_g.loc[maison].round(2)})
    print("\n=== Une maison G bien classée ===")
    print(f"Score de départ de G : {depart[g]:.2f}")
    print(detail.sort_values("effet", ascending=False))
    print(f"Score final de G : {depart[g] + effets_g.loc[maison].sum():.2f}")
