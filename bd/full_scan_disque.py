from typing import Optional

from .operateur import Operateur
from .table_disque import TableDisque
from .tuple import Tuple


class FullScanDisque(Operateur):

    def __init__(self, table: TableDisque, taille_bloc: int = 1):
        self.table = table
        self.taille_bloc = taille_bloc
        self.fichier = None
        self.tampon: list[Tuple] = []
        self.position_tampon = 0
        self.nb_next = 0
        self.nb_tuples_decodes = 0
        self.nb_blocs = 0

    def open(self) -> None:
        self.fichier = open(self.table.chemin, "rb")
        self.tampon = []
        self.position_tampon = 0
        self.nb_next = 0
        self.nb_tuples_decodes = 0
        self.nb_blocs = 0

    def _charger_bloc(self) -> None:
        donnees = self.fichier.read(self.taille_bloc * self.table.taille_tuple)
        self.tampon = []
        self.position_tampon = 0
        if not donnees:
            return
        self.nb_blocs += 1
        for debut in range(0, len(donnees), self.table.taille_tuple):
            self.tampon.append(self.table.decoder(donnees, debut))
            self.nb_tuples_decodes += 1

    def next(self) -> Optional[Tuple]:
        self.nb_next += 1
        if self.position_tampon >= len(self.tampon):
            self._charger_bloc()
            if not self.tampon:
                return None
        t = self.tampon[self.position_tampon]
        self.position_tampon += 1
        return t

    def close(self) -> None:
        if self.fichier is not None:
            self.fichier.close()
            self.fichier = None

    def __str__(self) -> str:
        return f"FullScanDisque({self.table}, bloc={self.taille_bloc})"
