"""
PolypharmaSafe - Pipeline d'ingestion (dlt)
=============================================
Ce fichier est le point d'entrée principal du processus d'ingestion.

Rôle :
    1. Récupère les trois sources définies dans sources.py
    2. Exécute le pipeline dlt qui les charge automatiquement dans DuckDB
    3. Affiche un résumé clair du chargement (nombre de lignes par table)

Utilisation :
    python backend/ingestion/pipeline.py
"""

import logging
import sys
from pathlib import Path

import dlt

# On ajoute le dossier de ce fichier à sys.path pour que l'import
# fonctionne, que le script soit exécuté directement ou importé
# depuis un autre module (ex : test_pipeline.py)
sys.path.insert(0, str(Path(__file__).resolve().parent))
from sources import get_all_sources, DATA_DIR  # noqa: E402

# --------------------------------------------------------------------
# Configuration du logging
# --------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger("ddi_pipeline")

# Nom et emplacement de la base de données - créée à la racine du projet
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DB_NAME = "ddi_ingestion"


# --------------------------------------------------------------------
# Construction du pipeline
# --------------------------------------------------------------------
def build_pipeline() -> dlt.Pipeline:
    """
    Crée l'objet Pipeline dlt :
        - pipeline_name : nom interne utilisé par dlt pour suivre l'état
        - destination   : DuckDB, avec un chemin absolu fixe
                          (afin que l'emplacement de la base ne dépende
                          pas du dossier depuis lequel le script est lancé)
        - dataset_name  : nom du schéma DuckDB qui contiendra les tables
    """
    db_path = str(PROJECT_ROOT / f"{DB_NAME}.duckdb")
    return dlt.pipeline(
        pipeline_name=DB_NAME,
        destination=dlt.destinations.duckdb(db_path),
        dataset_name="raw_ddi",
    )


# --------------------------------------------------------------------
# Exécution du pipeline
# --------------------------------------------------------------------
def run_pipeline():
    logger.info("=== Démarrage du pipeline d'ingestion PolypharmaSafe ===")

    pipeline = build_pipeline()
    sources = get_all_sources()

    try:
        load_info = pipeline.run(sources)
    except Exception as e:
        logger.error(f"Échec de l'exécution du pipeline : {e}")
        sys.exit(1)

    logger.info("=== Pipeline exécuté avec succès ===")
    print(load_info)

    logger.info(f"Base de données créée : {DB_NAME}.duckdb")
    logger.info(
        "Tables chargées : raw_ddi.drugbank_ddi | "
        "raw_ddi.twosides | raw_ddi.drugbank_smiles"
    )

    return load_info


if __name__ == "__main__":
    run_pipeline()
