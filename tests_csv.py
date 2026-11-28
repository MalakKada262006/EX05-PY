from pathlib import Path
import tempfile
import unittest

from csv_reader import (
    FichierIntrouvableException,
    LigneInvalideException,
    PrixNegatifException,
    charger_csv,
)


class TestChargerCsv(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.base_path = Path(self.tmp_dir.name)

    def tearDown(self) -> None:
        self.tmp_dir.cleanup()

    def _creer_fichier(self, nom: str, contenu: str) -> Path:
        fichier = self.base_path / nom
        fichier.write_text(contenu, encoding="utf-8")
        return fichier

    def test_csv_valide_trois_articles(self) -> None:
        contenu = (
            "1;Clavier mécanique;89.90\n"
            "\n"
            "2;Souris sans fil;45.00\n"
            "   \n"
            "3;Écran 27 pouces;249.50\n"
        )
        fichier = self._creer_fichier("valide.csv", contenu)

        resultat = charger_csv(fichier)

        self.assertEqual(
            resultat,
            [
                {"id": "1", "nom": "Clavier mécanique", "prix": 89.90},
                {"id": "2", "nom": "Souris sans fil", "prix": 45.00},
                {"id": "3", "nom": "Écran 27 pouces", "prix": 249.50},
            ],
        )

    def test_fichier_absent(self) -> None:
        fichier_inexistant = self.base_path / "introuvable.csv"

        with self.assertRaises(FichierIntrouvableException):
            charger_csv(fichier_inexistant)

    def test_prix_non_numerique(self) -> None:
        contenu = "1;Article test;abc\n"
        fichier = self._creer_fichier("prix_texte.csv", contenu)

        with self.assertRaises(LigneInvalideException):
            charger_csv(fichier)

    def test_prix_negatif(self) -> None:
        contenu = "1;Article test;-12.5\n"
        fichier = self._creer_fichier("prix_negatif.csv", contenu)

        with self.assertRaises(PrixNegatifException):
            charger_csv(fichier)

    def test_nombre_colonnes_incorrect(self) -> None:
        contenu = "1;Article sans prix\n"
        fichier = self._creer_fichier("colonnes_manquantes.csv", contenu)

        with self.assertRaises(LigneInvalideException):
            charger_csv(fichier)


if __name__ == "__main__":
    unittest.main()