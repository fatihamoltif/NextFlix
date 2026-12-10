import os
import struct

from .tuple import Tuple


class TableDisque:

    TAILLE_INT = 4

    def __init__(self, chemin: str, nb_att: int):
        self.chemin = chemin
        self.nb_att = nb_att
        self.taille_tuple = nb_att * TableDisque.TAILLE_INT
        self.format_tuple = f"<{nb_att}i"

    def ecrire(self, tuples: list[Tuple]) -> None:
        dossier = os.path.dirname(self.chemin)
        if dossier:
            os.makedirs(dossier, exist_ok=True)
        with open(self.chemin, "wb") as f:
            for t in tuples:
                f.write(struct.pack(self.format_tuple, *t.att))

    def nb_tuples(self) -> int:
        return os.path.getsize(self.chemin) // self.taille_tuple

    def offset(self, position: int) -> int:
        return position * self.taille_tuple

    def decoder(self, donnees: bytes, debut: int = 0) -> Tuple:
        t = Tuple(self.nb_att)
        t.att = list(struct.unpack_from(self.format_tuple, donnees, debut))
        return t

    def lire_tuple(self, position: int, fichier=None) -> Tuple:
        if fichier is None:
            with open(self.chemin, "rb") as f:
                return self.lire_tuple(position, f)
        fichier.seek(self.offset(position))
        return self.decoder(fichier.read(self.taille_tuple))

    def __str__(self) -> str:
        return f"TableDisque({os.path.basename(self.chemin)})"
