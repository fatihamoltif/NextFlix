from typing import Optional

from .operateur import Operateur
from .tuple import Tuple


class JointureTriFusion(Operateur):

    def __init__(self, op_gauche: Operateur, op_droite: Operateur,
                 colonne_gauche: int, colonne_droite: int):
        self.opg = op_gauche
        self.opd = op_droite
        self.cg = colonne_gauche
        self.cd = colonne_droite
        self.gauche: list[Tuple] = []
        self.droite: list[Tuple] = []

    @staticmethod
    def _lire_tout(op: Operateur) -> list[Tuple]:
        tuples = []
        op.open()
        while (t := op.next()) is not None:
            tuples.append(t)
        op.close()
        return tuples

    def open(self) -> None:
        self.gauche = sorted(self._lire_tout(self.opg), key=lambda t: t.att[self.cg])
        self.droite = sorted(self._lire_tout(self.opd), key=lambda t: t.att[self.cd])
        self.i = 0
        self.j = 0
        self.courant: Optional[Tuple] = None
        self.groupe: list[Tuple] = []
        self.k = 0

    def next(self) -> Optional[Tuple]:
        while True:
            if self.k < len(self.groupe):
                d = self.groupe[self.k]
                self.k += 1
                t = Tuple(len(self.courant.att) + len(d.att))
                t.att = self.courant.att + d.att
                return t
            if self.i >= len(self.gauche):
                return None
            self.courant = self.gauche[self.i]
            self.i += 1
            cle = self.courant.att[self.cg]
            while self.j < len(self.droite) and self.droite[self.j].att[self.cd] < cle:
                self.j += 1
            fin = self.j
            while fin < len(self.droite) and self.droite[fin].att[self.cd] == cle:
                fin += 1
            self.groupe = self.droite[self.j:fin]
            self.k = 0

    def close(self) -> None:
        self.gauche = []
        self.droite = []

    def __str__(self) -> str:
        return f"JointureTriFusion({self.opg}, {self.opd}, ATT{self.cg}=ATT{self.cd})"
