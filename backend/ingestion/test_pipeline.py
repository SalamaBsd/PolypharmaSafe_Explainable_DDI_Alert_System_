"""
PolypharmaSafe - Test de bout en bout (End-to-End) du pipeline d'ingestion
============================================================================
Ce fichier vérifie que le processus d'ingestion a réellement fonctionné :
    1. Exécute le pipeline (via pipeline.py)
    2. Se connecte à la base DuckDB générée
    3. Vérifie l'existence des trois tables attendues
    4. Vérifie que chaque table contient bien des données (non vide)
    5. Affiche un aperçu de chaque table pour revue manuelle

Utilisation :
    python backend/ingestion/test_pipeline.py
"""
import sys
from pathlib import Path

import duckdb

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pipeline import run_pipeline, DB_NAME, PROJECT_ROOT  # noqa: E402

# Noms des tables qui doivent exister après l'ingestion
EXPECTED_TABLES = ["drugbank_ddi", "twosides", "drugbank_smiles"]


def test_end_to_end():
    print("\n--- Étape 1 : Exécution du pipeline ---")
    run_pipeline()

    print("\n--- Étape 2 : Vérification dans DuckDB ---")
    db_path = str(PROJECT_ROOT / f"{DB_NAME}.duckdb")
    con = duckdb.connect(db_path)

    # Récupère les tables réellement présentes dans le schéma raw_ddi
    tables_df = con.execute(
        "SELECT table_name FROM information_schema.tables "
        "WHERE table_schema = 'raw_ddi'"
    ).df()
    found_tables = set(tables_df["table_name"].str.lower())

    all_ok = True

    for table in EXPECTED_TABLES:
        if table not in found_tables:
            print(f"❌ Table manquante : raw_ddi.{table}")
            all_ok = False
            continue

        count = con.execute(f"SELECT COUNT(*) FROM raw_ddi.{table}").fetchone()[0]
        status = "✅" if count > 0 else "⚠️ (0 ligne)"
        print(f"{status} raw_ddi.{table} : {count} lignes")

        if count > 0:
            preview = con.execute(f"SELECT * FROM raw_ddi.{table} LIMIT 3").df()
            print(preview.to_string(index=False))
            print()
        else:
            all_ok = False

    con.close()

    print("\n--- Résultat final ---")
    if all_ok:
        print("✅ Validation réussie : toutes les tables sont présentes et remplies.")
        sys.exit(0)
    else:
        print("❌ Des problèmes ont été détectés — voir les détails ci-dessus.")
        sys.exit(1)


if __name__ == "__main__":
    test_end_to_end()