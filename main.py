import logging
import sys
from pathlib import Path

from csv_reader import (
    CsvException,
    FichierIntrouvableException,
    LigneInvalideException,
    PrixNegatifException,
    charger_csv,
)

logging.basicConfig(
    filename="erreurs.log",
    level=logging.ERROR,
    format="%(asctime)s | %(levelname)s | %(message)s",
    encoding="utf-8",
)


def executer_import(chemin_csv: str) -> int:
    try:
        articles = charger_csv(chemin_csv)
    except FichierIntrouvableException as exc:
        logging.error("FichierIntrouvableException : %s", exc)
        print(f"Erreur : impossible de trouver le fichier '{chemin_csv}'.")
        return 1
    except LigneInvalideException as exc:
        logging.error("LigneInvalideException : %s", exc)
        print(f"Erreur de format : {exc}")
        return 1
    except PrixNegatifException as exc:
        logging.error("PrixNegatifException : %s", exc)
        print(f"Erreur de prix : {exc}")
        return 1
    except CsvException as exc:
        logging.error("CsvException : %s", exc)
        print(f"Erreur CSV : {exc}")
        return 1

    print(f"{len(articles)} article(s) chargé(s) avec succès :")
    for article in articles:
        print(f"  - [{article['id']}] {article['nom']} : {article['prix']:.2f} €")
    return 0


if __name__ == "__main__":
    cible = sys.argv[1] if len(sys.argv) > 1 else "articles.csv"
    if not Path(cible).exists() and len(sys.argv) == 1:
        print(f"Aucun fichier '{cible}' fourni. Passez un chemin en argument : python main.py chemin/vers/fichier.csv")
    sys.exit(executer_import(cible))