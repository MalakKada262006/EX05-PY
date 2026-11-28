from pathlib import Path


class CsvException(Exception):
    """Exception de base pour les erreurs liées à l'import CSV."""

    def __init__(self, message: str, ligne: int | None = None, chemin: str | None = None):
        super().__init__(message)
        self.message = message
        self.ligne = ligne
        self.chemin = chemin


class FichierIntrouvableException(CsvException):
    """Levée lorsque le fichier CSV est introuvable ou inaccessible."""


class LigneInvalideException(CsvException):
    """Levée lorsqu'une ligne ne respecte pas le format attendu."""


class PrixNegatifException(CsvException):
    """Levée lorsque le prix n'est pas strictement positif (> 0)."""


def charger_csv(chemin: str | Path) -> list[dict]:
    """Lit un fichier CSV au format 'id;nom;prix' et retourne une liste d'articles."""
    fichier = Path(chemin)

    if not fichier.exists() or not fichier.is_file():
        raise FichierIntrouvableException(
            f"Fichier introuvable : '{fichier}'",
            chemin=str(fichier),
        )

    articles: list[dict] = []

    with fichier.open(mode="r", encoding="utf-8") as f:
        for numero_ligne, ligne_brute in enumerate(f, start=1):
            ligne = ligne_brute.strip()

            if not ligne:
                continue

            parties = ligne.split(";")
            if len(parties) != 3:
                raise LigneInvalideException(
                    f"Ligne {numero_ligne} invalide : 3 colonnes attendues, {len(parties)} trouvées.",
                    ligne=numero_ligne,
                    chemin=str(fichier),
                )

            identifiant, nom, prix_str = (champ.strip() for champ in parties)

            if not identifiant or not nom:
                raise LigneInvalideException(
                    f"Ligne {numero_ligne} invalide : l'identifiant et le nom sont obligatoires.",
                    ligne=numero_ligne,
                    chemin=str(fichier),
                )

            try:
                prix = float(prix_str.replace(",", "."))
            except ValueError as exc:
                raise LigneInvalideException(
                    f"Ligne {numero_ligne} invalide : le prix '{prix_str}' n'est pas numérique.",
                    ligne=numero_ligne,
                    chemin=str(fichier),
                ) from exc

            if prix <= 0:
                raise PrixNegatifException(
                    f"Ligne {numero_ligne} invalide : le prix ({prix}) doit être supérieur à 0.",
                    ligne=numero_ligne,
                    chemin=str(fichier),
                )

            articles.append(
                {
                    "id": identifiant,
                    "nom": nom,
                    "prix": prix,
                }
            )

    return articles