from dataclasses import dataclass


@dataclass
class Article:
    """Représente un article issu d'un import CSV."""

    id: str
    nom: str
    prix: float

    def __post_init__(self) -> None:
        self.id = str(self.id).strip()
        self.nom = str(self.nom).strip()

        if not self.id or not self.nom:
            raise ValueError("Les champs 'id' et 'nom' sont obligatoires.")

        try:
            self.prix = float(self.prix)
        except (TypeError, ValueError) as exc:
            raise ValueError(f"Prix invalide pour l'article '{self.nom}' : {self.prix!r}.") from exc

        if self.prix <= 0:
            raise ValueError(
                f"Le prix de l'article '{self.nom}' doit être strictement positif ({self.prix})."
            )

    def to_dict(self) -> dict:
        """Retourne la représentation dictionnaire attendue par l'énoncé."""
        return {
            "id": self.id,
            "nom": self.nom,
            "prix": self.prix,
        }

    def __str__(self) -> str:
        return f"[{self.id}] {self.nom} – {self.prix:.2f} €"


if __name__ == "__main__":
    a1 = Article("1", "Clavier mécanique", 89.90)
    print(a1)
    print(a1.to_dict())