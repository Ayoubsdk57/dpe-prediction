"""Étape 5 (fin) : mesure le modèle choisi sur le test. À lancer une seule fois, sans rien régler ensuite."""

from lightgbm import LGBMClassifier
from sklearn.dummy import DummyClassifier
from sklearn.pipeline import make_pipeline

from modeles import charger, evaluer, preparer

if __name__ == "__main__":
    X_entrainement, y_entrainement = charger("entrainement")
    X_test, y_test = charger("test")

    baseline = DummyClassifier(strategy="most_frequent")
    baseline.fit(X_entrainement, y_entrainement)
    evaluer("TEST - Classe majoritaire", baseline, X_test, y_test)

    isolation = [colonne for colonne in X_entrainement.columns if "isolation" in colonne]
    versions = {
        "TEST - LightGBM": X_entrainement,
        "TEST - LightGBM sans isolation": X_entrainement.drop(columns=isolation),
    }
    for nom, X in versions.items():
        modele = make_pipeline(preparer(X), LGBMClassifier(random_state=42, verbose=-1))
        modele.fit(X, y_entrainement)
        evaluer(nom, modele, X_test, y_test)
