from .full_scan_disque import FullScanDisque
from .table_disque import TableDisque


class IndexHachage:

    def __init__(self, table: TableDisque, attribut: int):
        self.table = table
        self.attribut = attribut
        self.index: dict[int, list[int]] = {}

    def construire(self, taille_bloc: int = 100) -> None:
        self.index = {}
        scan = FullScanDisque(self.table, taille_bloc)
        scan.open()
        position = 0
        while (t := scan.next()) is not None:
            self.index.setdefault(t.att[self.attribut], []).append(position)
            position += 1
        scan.close()

    def rechercher(self, valeur: int) -> list[int]:
        return self.index.get(valeur, [])

    def __str__(self) -> str:
        return f"IndexHachage({self.table}, ATT{self.attribut})"
