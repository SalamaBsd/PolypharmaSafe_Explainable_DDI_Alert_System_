"""
PolypharmaSafe - Sources d'ingestion (dlt resources)
======================================================
Ce fichier contient les trois connecteurs qui récupèrent les données
brutes depuis des fichiers CSV et les préparent pour dlt.

Chaque fonction décorée par @dlt.resource représente une source de
données distincte, et deviendra une table indépendante dans la base
DuckDB après exécution du pipeline.
"""

import logging
from pathlib import Path

import dlt
import pandas as pd

logger = logging.getLogger("ddi_pipeline.sources")

# --------------------------------------------------------------------
# Chemin du dossier de données
# Ce fichier se trouve dans : backend/ingestion/sources.py
# Les données se trouvent dans : data/ (à la racine du projet)
# On remonte donc de deux niveaux (parents[2]) pour atteindre la racine
# --------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"

DRUGBANK_DDI_FILE = DATA_DIR / "drugbank-ddi_36k.csv"
TWOSIDES_FILE = DATA_DIR / "TWOSIDES_36k.csv"
SMILES_FILE = DATA_DIR / "drugbank_smiles.csv"


def _read_csv_safely(file_path: Path, source_name: str) -> pd.DataFrame:
    """
    Fonction utilitaire : lit un fichier CSV en vérifiant d'abord
    son existence. Si le fichier est introuvable, l'exécution s'arrête
    avec un message d'erreur clair plutôt qu'un échec silencieux
    plus tard dans le pipeline.
    """
    if not file_path.exists():
        raise FileNotFoundError(
            f"[{source_name}] Fichier introuvable : {file_path}\n"
            f"Vérifiez que les fichiers CSV sont bien présents dans : {DATA_DIR}"
        )
    df = pd.read_csv(file_path)
    logger.info(f"[{source_name}] {len(df)} lignes lues depuis {file_path.name}")
    return df


# --------------------------------------------------------------------
# Source 1 : DrugBank DDI - interactions médicamenteuses connues
# --------------------------------------------------------------------
@dlt.resource(name="drugbank_ddi", write_disposition="replace")
def drugbank_ddi_source():
    """Récupère les interactions médicamenteuses connues (DrugBank)."""
    df = _read_csv_safely(DRUGBANK_DDI_FILE, "DrugBank DDI")
    yield df.to_dict(orient="records")


# --------------------------------------------------------------------
# Source 2 : TWOSIDES - effets secondaires observés
# --------------------------------------------------------------------
@dlt.resource(name="twosides", write_disposition="replace")
def twosides_source():
    """Récupère les effets secondaires observés lors de la co-prescription."""
    df = _read_csv_safely(TWOSIDES_FILE, "TWOSIDES")
    yield df.to_dict(orient="records")


# --------------------------------------------------------------------
# Source 3 : DrugBank SMILES - structure chimique des médicaments
# --------------------------------------------------------------------
@dlt.resource(name="drugbank_smiles", write_disposition="replace")
def drugbank_smiles_source():
    """Récupère la structure chimique (SMILES) de chaque médicament."""
    df = _read_csv_safely(SMILES_FILE, "DrugBank SMILES")
    yield df.to_dict(orient="records")


def get_all_sources():
    """
    Fonction d'agrégation : retourne les trois sources regroupées
    dans une seule liste, pour un appel simplifié depuis pipeline.py
    """
    return [drugbank_ddi_source(), twosides_source(), drugbank_smiles_source()]
