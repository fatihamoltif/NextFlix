from typing import Optional
from .operateur import Operateur
from .tuple import Tuple

class Projection(Operateur):
    
    def __init__(self, source: Operateur, colonnes: list[int]):
        self.s = source
        self.cols = colonnes

    def next(self) -> Optional[Tuple]:
        res = self.s.next()
        if res is not None:
            t = Tuple(len(self.cols))
            for k, i in enumerate(self.cols):
                t.att[k] = res.att[i]
            return t

    def open(self) -> None:
        self.s.open()

    def close(self) -> None:
        self.s.close()

    def __str__(self) -> str:
        return f"Projection({self.s}, {self.cols})"
