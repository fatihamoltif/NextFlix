from .filtre_egalite import FiltreEgalite
from .full_scan_table_memoire import FullScanTableMemoire
from .operateur import Operateur
from .table_memoire import TableMemoire
from .projection import Projection
from .jointure_double_boucle import JointureDoubleBoucle
from .tuple import Tuple
from .table_disque import TableDisque
from .full_scan_disque import FullScanDisque
from .index_hachage import IndexHachage
from .jointure_index import JointureIndex
from .jointure_tri_fusion import JointureTriFusion
from .optimiseur import Optimiseur
import random
import time


def table_depuis_liste(lignes: list[list[int]], nb_att: int) -> TableMemoire:
    r = TableMemoire(nb_att)
    for ligne in lignes:
        t = Tuple(nb_att)
        t.att = list(ligne)
        r.valeurs.append(t)
    return r


def executer(req: Operateur) -> list[list[int]]:
    resultat = []
    req.open()
    while (res := req.next()) is not None:
        resultat.append(res.att)
    req.close()
    return resultat


def etape3() -> None:
    print("\n ETAPE 3 : stockage disque \n")
    for nb in [0, 1, 5]:
        r = TableMemoire(3)
        r.randomize(nb)
        td = TableDisque(f"donnees/test_{nb}.bin", 3)
        td.ecrire(r.valeurs)
        scan = FullScanDisque(td)
        relus = executer(scan)
        ecrits = [t.att for t in r.valeurs]
        print(f"{nb} tuple(s) : relus identiques = {relus == ecrits}, nb_tuples fichier = {td.nb_tuples()}")
        print(f"   deuxieme parcours apres reouverture identique = {executer(scan) == ecrits}")

    r = TableMemoire(4)
    r.randomize(8)
    td = TableDisque("donnees/table_r.bin", 4)
    td.ecrire(r.valeurs)
    req = Projection(FiltreEgalite(FullScanDisque(td, 3), 1, r.valeurs[0].att[1]), [3, 0])
    print(req)
    for ligne in executer(req):
        print(ligne)


def etape4() -> None:
    print("\n ETAPE 4 : lecture par blocs \n")
    r = TableMemoire(4)
    r.randomize(10000)
    td = TableDisque("donnees/table_10000.bin", 4)
    td.ecrire(r.valeurs)
    print(f"{'Tuples/bloc':>12} | {'Appels next':>12} | {'Tuples decodes':>14} | {'Blocs charges':>13} | {'Temps (ms)':>10}")
    for taille in [1, 10, 100, 500]:
        scan = FullScanDisque(td, taille)
        debut = time.perf_counter()
        scan.open()
        while scan.next() is not None:
            pass
        duree = (time.perf_counter() - debut) * 1000
        scan.close()
        print(f"{taille:>12} | {scan.nb_next:>12} | {scan.nb_tuples_decodes:>14} | {scan.nb_blocs:>13} | {duree:>10.2f}")


def etape5() -> None:
    print("\n ETAPE 5 : index par hachage \n")
    r = table_depuis_liste([[12, 1], [3, 2], [7, 3], [5, 4], [12, 5], [8, 6], [1, 7], [0, 8], [2, 9], [12, 10]], 2)
    td = TableDisque("donnees/table_index.bin", 2)
    td.ecrire(r.valeurs)
    index = IndexHachage(td, 0)
    index.construire()
    print(index)
    print("cle 12 (presente plusieurs fois) :", index.rechercher(12))
    print("   tuples :", [td.lire_tuple(p).att for p in index.rechercher(12)])
    print("cle 7 (presente une fois) :", index.rechercher(7))
    print("cle 99 (absente) :", index.rechercher(99))

    vide = TableDisque("donnees/table_vide.bin", 2)
    vide.ecrire([])
    index_vide = IndexHachage(vide, 0)
    index_vide.construire()
    print("table vide, cle 12 :", index_vide.rechercher(12))


def etape6() -> None:
    print("\n ETAPE 6 : jointure avec index \n")
    gauche = table_depuis_liste([[1, 10], [2, 20], [2, 21], [9, 90]], 2)
    droite = table_depuis_liste([[2, 200], [1, 100], [2, 201], [5, 500]], 2)
    td = TableDisque("donnees/table_droite.bin", 2)
    td.ecrire(droite.valeurs)
    index = IndexHachage(td, 0)
    index.construire()

    req_index = JointureIndex(FullScanTableMemoire(gauche), index, 0)
    req_boucle = JointureDoubleBoucle(FullScanTableMemoire(gauche), FullScanDisque(td), 0, 0)
    print(req_index)
    res_index = executer(req_index)
    for ligne in res_index:
        print(ligne)
    print("meme resultat que la double boucle :", sorted(res_index) == sorted(executer(req_boucle)))

    vide = table_depuis_liste([], 2)
    print("table externe vide :", executer(JointureIndex(FullScanTableMemoire(vide), index, 0)))
    sans = table_depuis_liste([[7, 0], [8, 0]], 2)
    print("aucune correspondance :", executer(JointureIndex(FullScanTableMemoire(sans), index, 0)))

    print("\n Comparaison sur des tables plus grandes \n")
    rg = table_depuis_liste([[random.randrange(1000), i, 0] for i in range(1000)], 3)
    rd = table_depuis_liste([[random.randrange(1000), i, 1] for i in range(1000)], 3)
    tdd = TableDisque("donnees/table_grande.bin", 3)
    tdd.ecrire(rd.valeurs)

    debut = time.perf_counter()
    res_boucle = executer(JointureDoubleBoucle(FullScanTableMemoire(rg), FullScanDisque(tdd, 100), 0, 0))
    duree_boucle = (time.perf_counter() - debut) * 1000

    debut = time.perf_counter()
    index_grand = IndexHachage(tdd, 0)
    index_grand.construire()
    duree_construction = (time.perf_counter() - debut) * 1000
    jointure = JointureIndex(FullScanTableMemoire(rg), index_grand, 0)
    debut = time.perf_counter()
    res_index = executer(jointure)
    duree_index = (time.perf_counter() - debut) * 1000

    print(f"double boucle : {len(res_boucle)} tuples, {len(rg.valeurs) * len(rd.valeurs)} comparaisons, {duree_boucle:.2f} ms")
    print(f"jointure index : {len(res_index)} tuples, {jointure.nb_tuples_internes_lus} tuples internes lus, "
          f"{duree_index:.2f} ms + construction index {duree_construction:.2f} ms")
    print("memes resultats :", sorted(res_boucle) == sorted(res_index))



def etape2_tests() -> None:
    print("\n ETAPE 2 : cas limites de la jointure double boucle \n")
    gauche = table_depuis_liste([[1, 10], [2, 20], [2, 21], [9, 90]], 2)
    droite = table_depuis_liste([[2, 200], [1, 100], [2, 201], [5, 500]], 2)
    vide = table_depuis_liste([], 2)
    sans = table_depuis_liste([[7, 0], [8, 0]], 2)
    cas = [
        ("cles repetees", gauche, droite),
        ("aucune correspondance", sans, droite),
        ("table gauche vide", vide, droite),
        ("table droite vide", gauche, vide),
    ]
    for nom, g, d in cas:
        res = executer(JointureDoubleBoucle(FullScanTableMemoire(g), FullScanTableMemoire(d), 0, 0))
        print(f"{nom} : {res}")


def etape6bis() -> None:
    print("\n ETAPE 6 bis : jointure par tri fusion \n")
    gauche = table_depuis_liste([[9, 90], [2, 20], [1, 10], [2, 21]], 2)
    droite = table_depuis_liste([[2, 200], [5, 500], [1, 100], [2, 201]], 2)
    vide = table_depuis_liste([], 2)
    req = JointureTriFusion(FullScanTableMemoire(gauche), FullScanTableMemoire(droite), 0, 0)
    print(req)
    res = executer(req)
    for ligne in res:
        print(ligne)
    attendu = executer(JointureDoubleBoucle(FullScanTableMemoire(gauche), FullScanTableMemoire(droite), 0, 0))
    print("meme resultat que la double boucle :", sorted(res) == sorted(attendu))
    print("table gauche vide :", executer(JointureTriFusion(FullScanTableMemoire(vide), FullScanTableMemoire(droite), 0, 0)))
    print("table droite vide :", executer(JointureTriFusion(FullScanTableMemoire(gauche), FullScanTableMemoire(vide), 0, 0)))

    rg = table_depuis_liste([[random.randrange(1000), i, 0] for i in range(1000)], 3)
    rd = table_depuis_liste([[random.randrange(1000), i, 1] for i in range(1000)], 3)
    tdd = TableDisque("donnees/table_tri.bin", 3)
    tdd.ecrire(rd.valeurs)
    debut = time.perf_counter()
    res_tri = executer(JointureTriFusion(FullScanTableMemoire(rg), FullScanDisque(tdd, 100), 0, 0))
    duree_tri = (time.perf_counter() - debut) * 1000
    res_boucle = executer(JointureDoubleBoucle(FullScanTableMemoire(rg), FullScanDisque(tdd, 100), 0, 0))
    print(f"tri fusion sur 1000 x 1000 : {len(res_tri)} tuples, {duree_tri:.2f} ms, "
          f"memes resultats que la double boucle : {sorted(res_tri) == sorted(res_boucle)}")


def etape7() -> None:
    print("\n ETAPE 7 : optimiseur \n")
    gauche = table_depuis_liste([[1, 10], [2, 20], [2, 21], [9, 90]], 2)
    td1 = TableDisque("donnees/opt_droite.bin", 2)
    td1.ecrire(table_depuis_liste([[2, 200], [1, 100], [2, 201], [5, 500]], 2).valeurs)
    td2 = TableDisque("donnees/opt_autre.bin", 2)
    td2.ecrire(table_depuis_liste([[100, 7], [200, 8], [201, 9]], 2).valeurs)
    index1 = IndexHachage(td1, 0)
    index1.construire()

    jointure1 = JointureDoubleBoucle(FullScanTableMemoire(gauche), FullScanDisque(td1), 0, 0)
    jointure2 = JointureDoubleBoucle(jointure1, FullScanDisque(td2), 3, 0)
    plan = Projection(jointure2, [0, 3, 5])
    print("plan initial :", plan)
    avant = executer(plan)

    optimiseur = Optimiseur([index1])
    plan = optimiseur.optimiser(plan)
    print("plan optimise :", plan)
    print("jointures remplacees :", optimiseur.nb_remplacements)
    apres = executer(plan)
    for ligne in apres:
        print(ligne)
    print("meme resultat avant et apres optimisation :", sorted(avant) == sorted(apres))

    sans_index = JointureDoubleBoucle(FullScanTableMemoire(gauche), FullScanDisque(td2), 0, 1)
    print("sans index utilisable :", Optimiseur([index1]).optimiser(sans_index))


def main() -> None:
    # Création des données
    r = TableMemoire(5)
    r.randomize(10)

    # Construction de la requête req
    t = FullScanTableMemoire(r)
    f = FiltreEgalite(t, 2, 5)
    g = FiltreEgalite(f, 3, 4)
    req: Operateur = g

    # Exécution de la requête
    print(req)
    req.open()
    while (res := req.next()) is not None:
        print(res)
    req.close()

    # Exécution de la requête FullScan de toute la table
    req = t  # Définition de la requête
    # Exécution
    print(req)
    req.open()
    while (res := req.next()) is not None:
        print(res)
    req.close()

    #Execution de la requete projection ajoutée:
    req = Projection(t, [0, 2, 4])
    print("\n PROJECTION test \n")
    print(req)
    req.open()
    while (res := req.next()) is not None:
        print(res)
    req.close()



# Test de la jointure
    print("\n JOINTURE test \n")
    r1 = TableMemoire(3)
    r1.randomize(5)
    r2 = TableMemoire(3)
    r2.randomize(5)

    t1 = FullScanTableMemoire(r1)
    t2 = FullScanTableMemoire(r2)

    print("Table gauche :")
    t1.open()
    while (x := t1.next()) is not None:
        print(x)
    print("Table droite :")
    t2.open()
    while (x := t2.next()) is not None:
        print(x)

    req = JointureDoubleBoucle(t1, t2, 0, 0)  
    print(req)
    req.open()
    while (res := req.next()) is not None:
        print(res)
    req.close()

    etape2_tests()
    etape3()
    etape4()
    etape5()
    etape6()
    etape6bis()
    etape7()


if __name__ == "__main__":
    main()
