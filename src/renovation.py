"""Étape 6 (fin) : simule des rénovations et mesure ce que le modèle prédit ensuite."""

import pandas as pd
from lightgbm import LGBMClassifier
from sklearn.pipeline import make_pipeline

from modeles import CLASSES, charger, preparer

MURS = {"qualite_isolation_murs": "bonne"}
TOIT = {"isolation_toit": "bonne"}
FENETRES = {"qualite_isolation_menuiseries": "bonne"}
PLANCHER = {"qualite_isolation_plancher_bas": "bonne"}
VMC = {"type_ventilation": "VMC simple flux hygroréglable"}
POMPE_A_CHALEUR = {
    "type_energie_principale_chauffage": "Électricité",
    "type_generateur_n1_installation_n1": "Pompe à chaleur",
}

# Chaque scénario : les travaux, puis les valeurs de départ qui les rendent utiles
MAL_ISOLE = ["insuffisante"]
SANS_VMC = ["Ouverture des fenêtres", "Ventilation naturelle"]
SCENARIOS = {
    "Murs": (MURS, {"qualite_isolation_murs": MAL_ISOLE}),
    "Toit": (TOIT, {"isolation_toit": MAL_ISOLE}),
    "Fenêtres et portes": (FENETRES, {"qualite_isolation_menuiseries": MAL_ISOLE}),
    "Plancher bas": (PLANCHER, {"qualite_isolation_plancher_bas": MAL_ISOLE}),
    "VMC hygroréglable": (VMC, {"type_ventilation": SANS_VMC}),
    "Pompe à chaleur": (POMPE_A_CHALEUR, {}),
    "Murs + toit": (MURS | TOIT, {"qualite_isolation_murs": MAL_ISOLE, "isolation_toit": MAL_ISOLE}),
    "Murs + toit + pompe à chaleur": (
        MURS | TOIT | POMPE_A_CHALEUR,
        {"qualite_isolation_murs": MAL_ISOLE, "isolation_toit": MAL_ISOLE},
    ),
}


def rang(classes):
    """Transforme A...G en 0...6 pour compter les classes gagnées."""
    return pd.Series(classes).map(CLASSES.index)


if __name__ == "__main__":
    X_entrainement, y_entrainement = charger("entrainement")
    X_validation, _ = charger("validation")
    modele = make_pipeline(preparer(X_entrainement), LGBMClassifier(random_state=42, verbose=-1))
    modele.fit(X_entrainement, y_entrainement)

    # Les maisons que le modèle classe F ou G
    avant = pd.Series(modele.predict(X_validation), index=X_validation.index)
    passoires = X_validation[avant.isin(["F", "G"])]
    print(f"Maisons classées F ou G par le modèle : {len(passoires)}")

    resultats = []
    for nom, (travaux, depart) in SCENARIOS.items():
        # Garder les maisons où ces travaux ont un sens
        concernees = passoires
        for colonne, valeurs in depart.items():
            concernees = concernees[concernees[colonne].isin(valeurs)]
        if "type_generateur_n1_installation_n1" in travaux:
            concernees = concernees[concernees["type_generateur_n1_installation_n1"] != "Pompe à chaleur"]

        # Modifier les colonnes, puis redemander une prédiction
        apres = modele.predict(concernees.assign(**travaux))
        gain = rang(avant[concernees.index].to_numpy()) - rang(apres)
        resultats.append({
            "travaux": nom,
            "maisons": len(concernees),
            "sorties de F/G": f"{(~pd.Series(apres).isin(['F', 'G'])).mean():.0%}",
            "classes gagnées": round(gain.mean(), 2),
            "sans changement": f"{(gain == 0).mean():.0%}",
            "pire classe": f"{(gain < 0).mean():.0%}",
        })
    print(pd.DataFrame(resultats).to_string(index=False))
