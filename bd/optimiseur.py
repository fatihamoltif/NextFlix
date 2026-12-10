from typing import Optional

from .filtre_egalite import FiltreEgalite
from .full_scan_disque import FullScanDisque
from .index_hachage import IndexHachage
from .jointure_double_boucle import JointureDoubleBoucle
from .jointure_index import JointureIndex
from .jointure_tri_fusion import JointureTriFusion
from .operateur import Operateur
from .projection import Projection


class Optimiseur:

    def __init__(self, index: list[IndexHachage]):
        self.index = index
        self.nb_remplacements = 0

    def chercher_index(self, op: Operateur, attribut: int) -> Optional[IndexHachage]:
        if not isinstance(op, FullScanDisque):
            return None
        for idx in self.index:
            if idx.table is op.table and idx.attribut == attribut:
                return idx
        return None

    def optimiser(self, op: Operateur) -> Operateur:
        if isinstance(op, (FiltreEgalite, Projection)):
            op.s = self.optimiser(op.s)
        elif isinstance(op, JointureIndex):
            op.ope = self.optimiser(op.ope)
        elif isinstance(op, (JointureDoubleBoucle, JointureTriFusion)):
            op.opg = self.optimiser(op.opg)
            idx = self.chercher_index(op.opd, op.cd)
            if idx is not None:
                self.nb_remplacements += 1
                return JointureIndex(op.opg, idx, op.cg)
            op.opd = self.optimiser(op.opd)
        return op
