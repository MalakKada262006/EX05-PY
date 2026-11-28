import logging

logging.basicConfig(
    filename="transactions_erreurs.log",
    level=logging.ERROR,
    format="%(asctime)s | %(levelname)s | %(message)s",
    encoding="utf-8",
)


class TransactionException(Exception):
    def __init__(self, message, compte=None, montant=None):
        super().__init__(message)
        self.message = message
        self.compte = compte
        self.montant = montant


class MontantNegatifException(TransactionException):
    pass


class SoldeInsuffisantException(TransactionException):
    pass


class CompteBancaire:
    def __init__(self, nom: str, solde: float = 0.0):
        if solde < 0:
            raise MontantNegatifException(
                "Le solde initial ne peut pas être négatif.",
                compte=nom,
                montant=solde,
            )
        self.nom = nom
        self.solde = float(solde)

    def _log_erreur(self, exc: TransactionException) -> None:
        logging.error(
            f"Compte='{self.nom}' | Solde={self.solde}€ | "
            f"Montant={exc.montant} | {type(exc).__name__}: {exc.message}"
        )

    def deposer(self, montant: float) -> None:
        try:
            if montant <= 0:
                raise MontantNegatifException(
                    "Le montant du dépôt doit être supérieur à 0.",
                    compte=self.nom,
                    montant=montant,
                )
            self.solde += montant
        except TransactionException as exc:
            self._log_erreur(exc)
            raise

    def retirer(self, montant: float) -> None:
        try:
            if montant <= 0:
                raise MontantNegatifException(
                    "Le montant du retrait doit être supérieur à 0.",
                    compte=self.nom,
                    montant=montant,
                )
            if montant > self.solde:
                raise SoldeInsuffisantException(
                    "Solde insuffisant pour ce retrait.",
                    compte=self.nom,
                    montant=montant,
                )
            self.solde -= montant
        except TransactionException as exc:
            self._log_erreur(exc)
            raise

    def afficher(self) -> None:
        print(f"Compte: {self.nom}, Solde: {self.solde:g}€")


if __name__ == "__main__":
    compte = CompteBancaire("Ali", 100)
    compte.afficher()

    tests = [
        ("retrait", 250),
        ("depot", -50),
        ("depot", 30),
        ("retrait", 80),
    ]

    for action, valeur in tests:
        try:
            if action == "retrait":
                compte.retirer(valeur)
            elif action == "depot":
                compte.deposer(valeur)
            compte.afficher()
        except MontantNegatifException as e:
            print("Erreur montant:", e)
        except SoldeInsuffisantException as e:
            print("Erreur solde:", e)
        except TransactionException as e:
            print("Erreur transaction:", e)