from collections import deque
import logging

logging.basicConfig(
    filename="reservations.log",
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    encoding="utf-8",
)


class ReservationException(Exception):
    def __init__(self, message, nom_client=None, nb_places=None):
        super().__init__(message)
        self.message = message
        self.nom_client = nom_client
        self.nb_places = nb_places


class CapaciteDepasseeException(ReservationException):
    pass


class NombreInvalideException(ReservationException):
    pass


class NomClientInvalideException(ReservationException):
    pass


class Evenement:
    def __init__(self, nom: str, capacite: int):
        if not isinstance(nom, str) or not nom.strip():
            raise ValueError("Le nom de l'événement est requis.")
        if capacite <= 0:
            raise ValueError("La capacité doit être supérieure à 0.")

        self.nom = nom.strip()
        self.capacite = capacite
        self.places_reservees = 0
        self.reservations = []
        self.file_attente = deque()
        self._compteur_client = 0

    def _generer_id_client(self) -> str:
        self._compteur_client += 1
        return f"CLI-{self._compteur_client:04d}"

    def _log_tentative(
        self, statut: str, nom_client, nb_places, detail: str, niveau=logging.INFO
    ) -> None:
        logging.log(
            niveau,
            f"Evenement='{self.nom}' | Statut={statut} | Client={nom_client!r} | "
            f"Places={nb_places} | Remplies={self.places_reservees}/{self.capacite} | {detail}",
        )

    def _valider_entrees(self, nom_client, nb_places) -> str:
        if not isinstance(nom_client, str) or not nom_client.strip():
            exc = NomClientInvalideException(
                "Nom du client requis.", nom_client=nom_client, nb_places=nb_places
            )
            self._log_tentative("ECHEC", nom_client, nb_places, exc.message, logging.WARNING)
            raise exc

        if not isinstance(nb_places, int) or isinstance(nb_places, bool) or nb_places <= 0:
            exc = NombreInvalideException(
                "Nombre de places invalide.", nom_client=nom_client, nb_places=nb_places
            )
            self._log_tentative("ECHEC", nom_client, nb_places, exc.message, logging.WARNING)
            raise exc

        return nom_client.strip()

    def reserver(self, nom_client: str, nb_places: int, ajouter_file_attente: bool = False) -> str | None:
        nom_propre = self._valider_entrees(nom_client, nb_places)
        id_client = self._generer_id_client()

        if self.places_reservees + nb_places > self.capacite:
            exc = CapaciteDepasseeException(
                "Capacité maximale dépassée.",
                nom_client=nom_propre,
                nb_places=nb_places,
            )
            if ajouter_file_attente:
                self.file_attente.append((id_client, nom_propre, nb_places))
                self._log_tentative(
                    "FILE_ATTENTE",
                    f"{id_client}:{nom_propre}",
                    nb_places,
                    "Ajouté en file d'attente (capacité atteinte).",
                    logging.INFO,
                )
                print(
                    f"{nom_propre} ({id_client}) ajouté en file d'attente pour {nb_places} place(s)."
                )
                return None

            self._log_tentative("ECHEC", nom_propre, nb_places, exc.message, logging.WARNING)
            raise exc

        self.places_reservees += nb_places
        self.reservations.append(
            {
                "id_client": id_client,
                "nom_client": nom_propre,
                "nb_places": nb_places,
            }
        )
        self._log_tentative(
            "CONFIRMEE",
            f"{id_client}:{nom_propre}",
            nb_places,
            "Réservation enregistrée.",
            logging.INFO,
        )
        print(
            f"Réservation confirmée pour {nom_propre} [{id_client}] ({nb_places} place(s))."
        )
        return id_client

    def annuler(self, id_client: str) -> None:
        for index, resa in enumerate(self.reservations):
            if resa["id_client"] == id_client:
                liberees = resa["nb_places"]
                nom_client = resa["nom_client"]
                self.reservations.pop(index)
                self.places_reservees -= liberees
                self._log_tentative(
                    "ANNULEE",
                    f"{id_client}:{nom_client}",
                    liberees,
                    "Places libérées.",
                    logging.INFO,
                )
                print(f"Annulation de {id_client} ({nom_client}) : {liberees} place(s) libérée(s).")
                self._traiter_file_attente()
                return

        print(f"Aucune réservation trouvée pour l'identifiant {id_client}.")

    def _traiter_file_attente(self) -> None:
        nouvelle_file = deque()
        while self.file_attente:
            id_client, nom_client, nb_places = self.file_attente.popleft()
            if self.places_reservees + nb_places <= self.capacite:
                self.places_reservees += nb_places
                self.reservations.append(
                    {
                        "id_client": id_client,
                        "nom_client": nom_client,
                        "nb_places": nb_places,
                    }
                )
                self._log_tentative(
                    "CONFIRMEE_FILE",
                    f"{id_client}:{nom_client}",
                    nb_places,
                    "Réservation validée depuis la file d'attente.",
                    logging.INFO,
                )
                print(
                    f"File d'attente -> Réservation confirmée pour {nom_client} [{id_client}] ({nb_places} place(s))."
                )
            else:
                nouvelle_file.append((id_client, nom_client, nb_places))
        self.file_attente = nouvelle_file

    def afficher(self) -> None:
        print(
            f"Événement: {self.nom} — {self.places_reservees}/{self.capacite} places réservées "
            f"(File d'attente: {len(self.file_attente)})"
        )


if __name__ == "__main__":
    event = Evenement("Concert", 5)
    event.afficher()

    try:
        event.reserver("   ", 2)
    except ReservationException as e:
        print("Erreur:", e)

    try:
        event.reserver("Ali", 0)
    except ReservationException as e:
        print("Erreur:", e)

    id_aya = event.reserver("Aya", 3)
    id_hiba = event.reserver("Hiba", 2)
    event.afficher()

    event.reserver("Sofiane", 2, ajouter_file_attente=True)
    event.afficher()

    if id_aya:
        event.annuler(id_aya)
    event.afficher()