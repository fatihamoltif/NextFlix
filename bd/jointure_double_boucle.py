from typing import Optional

from .operateur import Operateur
from .tuple import Tuple


class JointureDoubleBoucle(Operateur):

    def __init__(self, op_gauche: Operateur, op_droite: Operateur,
                 colonne_gauche: int, colonne_droite: int):
        self.opg = op_gauche
        self.opd = op_droite
        self.cg = colonne_gauche
        self.cd = colonne_droite
    def next(self) -> Optional[Tuple]:
        while self.courant is not None:
            while (d := self.opd.next()) is not None:
                if self.courant.att[self.cg] == d.att[self.cd]:
                    return self._concat(self.courant, d)
            self.opd.close()
            self.opd.open()
            self.courant = self.opg.next()
        return None
    
    def open(self) -> None:
        self.opg.open()
        self.opd.open()
        self.courant = self.opg.next()  

    def close(self) -> None:
        self.opg.close()
        self.opd.close()
        
    @staticmethod
    def _concat(g: Tuple, d: Tuple) -> Tuple:
        t = Tuple(len(g.att) + len(d.att))
        t.att = g.att + d.att
        return t

    def __str__(self) -> str:
        return f"Jointure({self.opg}, {self.opd}, ATT{self.cg}=ATT{self.cd})"