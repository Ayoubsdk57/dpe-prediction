"""Étape 5 : entraîne les modèles et compare leurs scores sur la validation."""

from pathlib import Path

import pandas as pd
from lightgbm import LGBMClassifier
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

DOSSIER = Path(__file__).parent.parent / "data" / "processed"
CIBLE = "etiquette_dpe"
CLASSES = list("ABCDEFG")
NOMBRES = ["surface_habitable_logement", "hauteur_sous_plafond", "nombre_niveau_logement"]


def charger(nom):
    """Renvoie les caractéristiques (X) et la classe (y) d'un ensemble."""
    df = pd.read_csv(DOSSIER / f"{nom}.csv")
    return df.drop(columns=[CIBLE, "numero_dpe"]), df[CIBLE]


def evaluer(nom, modele, X, y):
    """Affiche les scores d'un modèle déjà entraîné."""
    predictions = modele.predict(X)
    print(f"\n=== {nom} ===")
    print(f"Bonnes réponses : {accuracy_score(y, predictions):.1%}")
    print(f"F1 macro        : {f1_score(y, predictions, average='macro', zero_division=0):.3f}")
    matrice = confusion_matrix(y, predictions, labels=CLASSES)
    print("Matrice de confusion (lignes : vraie classe, colonnes : réponse du modèle)")
    print(pd.DataFrame(matrice, index=CLASSES, columns=CLASSES))


def preparer(X):
    """Décrit comment transformer les colonnes en nombres utilisables par un modèle."""
    textes = [colonne for colonne in X.columns if colonne not in NOMBRES]
    return ColumnTransformer([
        # Nombres : case vide → médiane, puis même échelle pour toutes les colonnes
        ("nombres", make_pipeline(SimpleImputer(strategy="median"), StandardScaler()), NOMBRES),
        # Textes : une colonne de 0 et de 1 par valeur possible
        ("textes", OneHotEncoder(handle_unknown="ignore"), textes),
    ])


if __name__ == "__main__":
    X_entrainement, y_entrainement = charger("entrainement")
    X_validation, y_validation = charger("validation")

    # Modèle 1 : répond toujours la classe la plus fréquente (score à battre)
    baseline = DummyClassifier(strategy="most_frequent")
    baseline.fit(X_entrainement, y_entrainement)
    evaluer("Classe majoritaire", baseline, X_validation, y_validation)

    # Modèle 2 : régression logistique
    logistique = make_pipeline(preparer(X_entrainement), LogisticRegression(max_iter=1000))
    logistique.fit(X_entrainement, y_entrainement)
    evaluer("Régression logistique", logistique, X_validation, y_validation)

    # Modèle 3 : forêt aléatoire
    # min_samples_leaf=2 : meilleur F1 macro sur la validation parmi 1, 2, 3, 5, 10 et 20
    foret = make_pipeline(
        preparer(X_entrainement),
        RandomForestClassifier(n_estimators=200, min_samples_leaf=2, random_state=42, n_jobs=-2),
    )
    foret.fit(X_entrainement, y_entrainement)
    evaluer("Forêt aléatoire", foret, X_validation, y_validation)
    print(f"Bonnes réponses sur l'entraînement : {foret.score(X_entrainement, y_entrainement):.1%}")

    # Modèle 4 : LightGBM
    # Réglages par défaut : 8 autres combinaisons essayées sans gain net sur la validation
    lightgbm = make_pipeline(
        preparer(X_entrainement),
        LGBMClassifier(random_state=42, verbose=-1),
    )
    lightgbm.fit(X_entrainement, y_entrainement)
    evaluer("LightGBM", lightgbm, X_validation, y_validation)
    print(f"Bonnes réponses sur l'entraînement : {lightgbm.score(X_entrainement, y_entrainement):.1%}")

    # Contrôle : LightGBM sans les colonnes d'isolation, qui viennent aussi du diagnostic
    isolation = [colonne for colonne in X_entrainement.columns if "isolation" in colonne]
    X_reduit = X_entrainement.drop(columns=isolation)
    sans_isolation = make_pipeline(
        preparer(X_reduit),
        LGBMClassifier(random_state=42, verbose=-1),
    )
    sans_isolation.fit(X_reduit, y_entrainement)
    evaluer("LightGBM sans isolation", sans_isolation, X_validation, y_validation)
