from typing import Optional

from .index_hachage import IndexHachage
from .operateur import Operateur
from .tuple import Tuple


class JointureIndex(Operateur):

    def __init__(self, op_externe: Operateur, index: IndexHachage, colonne_externe: int):
        self.ope = op_externe
        self.index = index
        self.ce = colonne_externe
        self.courant: Optional[Tuple] = None
        self.positions: list[int] = []
        self.i = 0
        self.nb_tuples_internes_lus = 0
        self.fichier = None

    def open(self) -> None:
        self.ope.open()
        self.fichier = open(self.index.table.chemin, "rb")
        self.courant = None
        self.positions = []
        self.i = 0
        self.nb_tuples_internes_lus = 0

    def next(self) -> Optional[Tuple]:
        while self.i >= len(self.positions):
            self.courant = self.ope.next()
            if self.courant is None:
                return None
            self.positions = self.index.rechercher(self.courant.att[self.ce])
            self.i = 0
        interne = self.index.table.lire_tuple(self.positions[self.i], self.fichier)
        self.i += 1
        self.nb_tuples_internes_lus += 1
        t = Tuple(len(self.courant.att) + len(interne.att))
        t.att = self.courant.att + interne.att
        return t

    def close(self) -> None:
        self.ope.close()
        if self.fichier is not None:
            self.fichier.close()
            self.fichier = None

    def __str__(self) -> str:
        return f"JointureIndex({self.ope}, {self.index}, ATT{self.ce})"
