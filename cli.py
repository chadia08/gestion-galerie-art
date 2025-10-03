## `galerie/cli.py`
from gestion import Galerie
import os

# --- Helpers d'affichage (ANSI, table, clear) ---
ANSI = {
    "reset": "\033[0m",
    "bold": "\033[1m",
    "dim": "\033[2m",
    "cyan": "\033[36m",
    "yellow": "\033[33m",
}

def     reen():
    os.system("cls" if os.name == "nt" else "clear")

def print_h1(text: str):
    print(f"\n{ANSI['bold']}{text}{ANSI['reset']}")

def print_info(text: str):
    print(f"{ANSI['cyan']}{text}{ANSI['reset']}")

def print_warn(text: str):
    print(f"{ANSI['yellow']}{text}{ANSI['reset']}")

def print_table(rows, headers):
    """
    rows: list of iterables (same length as headers)
    headers: list of str
    """
    if not rows:
        # rien à afficher
        print(f"{ANSI['dim']}(Aucune donnée){ANSI['reset']}")
        return

    # Largeurs de colonnes
    widths = []
    for i, h in enumerate(headers):
        max_col = max(len(str(h)), *(len(str(r[i])) for r in rows))
        widths.append(max_col)

    # Ligne d'en-tête
    header_line = " | ".join(str(h).ljust(widths[i]) for i, h in enumerate(headers))
    sep_line    = "-+-".join("-" * widths[i] for i in range(len(headers)))
    print(ANSI["bold"] + header_line + ANSI["reset"])
    print(sep_line)

    # Lignes
    for r in rows:
        print(" | ".join(str(r[i]).ljust(widths[i]) for i in range(len(headers))))


def lire_int(message: str, min_val: int | None = None) -> int:
    while True:
        try:
            v = int(input(message).strip())
            if min_val is not None and v < min_val:
                print(f"Veuillez entrer un entier >= {min_val}")
                continue
            return v
        except ValueError:
            print("Entrée invalide (entier)")

def lire_float(message: str, min_val: float | None = None) -> float:
    while True:
        try:
            v = float(input(message).strip().replace(",", "."))
            if min_val is not None and v < min_val:
                print(f"Veuillez entrer un nombre >= {min_val}")
                continue
            return v
        except ValueError:
            print("Entrée invalide (nombre)")

def menu():
    print("\n===== Gestion de Galerie d'Art =====")
    print("1. Ajouter un artiste")
    print("2. Ajouter un client")
    print("3. Ajouter une œuvre")
    print("4. Lister œuvres disponibles d'un artiste")
    print("5. Rechercher une œuvre (titre/année)")
    print("6. Mettre à jour le prix d'une œuvre")
    print("7. Vendre une œuvre")
    print("8. Générer le rapport")
    print("9. Résumé")
    print("0. Quitter")


def run_cli():
    g = Galerie()
    while True:
        menu()
        ch = input("Votre choix: ").strip()
        try:
            if ch == "1":
                nom = input("Nom de l'artiste: ")
                nat = input("Nationalité: ")
                an = lire_int("Année de naissance: ", 1)
                a = g.ajouter_artiste(nom, nat, an)
                print(f"Artiste ajouté: {a.id_artiste} — {a.nom}")

            elif ch == "2":
                nom = input("Nom du client: ")
                prefs = input("Préférences artistes (IDs séparés par virgules): ").strip()
                ids = []
                if prefs:
                    try:
                        ids = [int(x.strip()) for x in prefs.split(",") if x.strip()]
                    except ValueError:
                        print("Préférences ignorées (format invalide)")
                c = g.ajouter_client(nom, ids)
                print(f"Client ajouté: {c.id_client} — {c.nom}")

            elif ch == "3":
                # 1) Afficher les artistes existants pour aider au choix
                if not g.artistes:
                    print("Ajoutez d'abord un artiste (menu 1).")
                    continue

                print("Artistes existants :")
                for a in g.artistes.values():
                    print(f"  {a.id_artiste}: {a.nom} ({a.nationalite})")

                # 2) Saisie de l'ID artiste avec validation d'existence
                while True:
                    aid = lire_int("ID artiste: ", 1)
                    if aid in g.artistes:
                        break
                    print("ID artiste inconnu. Choisissez un ID parmi la liste ci-dessus.")

                # 3) Saisie des informations de l'œuvre
                titre = input("Titre: ").strip()
                annee = lire_int("Année de création: ", 1)
                prix = lire_float("Prix catalogue: ", 0.01)

                # 4) Type d'œuvre avec validation ('Peinture' ou 'Sculpture')
                while True:
                    typ = input("Type ('Peinture' ou 'Sculpture'): ").strip()
                    tlow = typ.lower()
                    if tlow in ("peinture", "sculpture"):
                        break
                    print("Type invalide. Tapez exactement 'Peinture' ou 'Sculpture'.")

                # 5) Champs spécifiques selon le type
                extra = {}
                if tlow == "peinture":
                    extra["technique"] = input("Technique (ex: Huile sur toile): ").strip()
                else:  # Sculpture
                    extra["materiau"] = input("Matériau (ex: Bronze): ").strip()
                    extra["poids_kg"] = lire_float("Poids (kg): ", 0.0)

                # 6) Appel métier + affichage du résultat
                try:
                    o = g.ajouter_oeuvre(aid, titre, annee, prix, typ, **extra)
                    print("Œuvre ajoutée :")
                    print(o)
                except Exception as e:
                    print(f"[Erreur] {e}")


            elif ch == "4":

                # 1) Lister les artistes pour aider le choix
                if not g.artistes:
                    print_warn("Aucun artiste. Ajoutez d'abord un artiste (menu 1).")
                    continue

                print_h1("Artistes disponibles\n")
                rows_artistes = [[a.id_artiste, a.nom, a.nationalite] for a in g.artistes.values()]
                print_table(rows_artistes, headers=["ID", "Nom", "Nationalité"])

                # 2) Saisie et validation de l'ID artiste
                aid = lire_int("\nID artiste: ", 1)
                if aid not in g.artistes:
                    print_warn("ID artiste inconnu. Reviens au menu et réessaie.")
                    continue

                # 3) Récupérer les œuvres disponibles pour cet artiste
                dispo = g.oeuvres_disponibles_par_artiste(aid)

                print_h1(f"Œuvres disponibles pour: {g.artistes[aid].nom} ({g.artistes[aid].nationalite})\n")
                if not dispo:
                    print_info("Aucune œuvre disponible pour cet artiste.")
                    continue

                # 4) Afficher dans un tableau lisible
                rows_oeuvres = []
                for o in dispo:
                    rows_oeuvres.append([
                        o.id_oeuvre,
                        o.titre,
                        o.type_oeuvre,
                        o.annee,
                        f"{o.prix:.2f}",
                        o.statut
                    ])
                print_table(rows_oeuvres, headers=["ID", "Titre", "Type", "Année", "Prix", "Statut"])

                # 5) Petit résumé
                print_info(f"\nTotal œuvres disponibles: {len(dispo)}")


            elif ch == "5":
                mode = input("(t)itre ou (a)nnée ? ").strip().lower()
                if mode == "t":
                    t = input("Mot-clé: ")
                    res = g.rechercher_oeuvres(titre=t)
                elif mode == "a":
                    a = lire_int("Année: ", 1)
                    res = g.rechercher_oeuvres(annee=a)
                else:
                    print("Choix invalide")
                    continue
                if not res:
                    print("Aucun résultat.")
                else:
                    for o in res:
                        print(o)

            elif ch == "6":
                
                print_h1("Toutes les œuvres (avant mise à jour de prix)\n")

                if not g.oeuvres:
                    print_info("(Aucune œuvre enregistrée)")
                    continue

                # Construire le tableau: ID | Titre | Type | Année | Prix | Statut | Artiste
                rows_all = []
                # tri par ID pour stabilité d'affichage
                for oid, o in sorted(g.oeuvres.items(), key=lambda kv: kv[0]):
                    artiste_nom = g.artistes[o.id_artiste].nom if o.id_artiste in g.artistes else "(inconnu)"
                    rows_all.append([
                        o.id_oeuvre,
                        o.titre,
                        o.type_oeuvre,
                        o.annee,
                        f"{o.prix:.2f}",
                        o.statut,
                        artiste_nom
                    ])
                print_table(rows_all, headers=["ID", "Titre", "Type", "Année", "Prix", "Statut", "Artiste"])

                # Saisie et validation de l'ID
                oid = lire_int("\nID œuvre à modifier: ", 1)
                if oid not in g.oeuvres:
                    print_warn("ID œuvre inconnu. Reviens au menu et réessaie.")
                    continue

                # Empêcher la modification si déjà vendue (message plus clair que l'exception)
                if g.oeuvres[oid].statut == "Vendue":
                    print_warn("Impossible de modifier le prix d'une œuvre déjà vendue.")
                    continue

                # Saisie du nouveau prix
                np = lire_float("Nouveau prix: ", 0.01)

                # Mise à jour + affichage résultat
                try:
                    o = g.maj_prix(oid, np)
                    print_info("\nPrix mis à jour :")
                    # Afficher la ligne mise à jour sous forme tabulaire
                    artiste_nom = g.artistes[o.id_artiste].nom if o.id_artiste in g.artistes else "(inconnu)"
                    print_table([[o.id_oeuvre, o.titre, o.type_oeuvre, o.annee, f"{o.prix:.2f}", o.statut, artiste_nom]],
                                headers=["ID", "Titre", "Type", "Année", "Prix", "Statut", "Artiste"])
                except Exception as e:
                    print_warn(f"[Erreur] {e}")


            elif ch == "7":
                cid = lire_int("ID client: ", 1)
                oid = lire_int("ID œuvre: ", 1)
                s = input("Prix négocié (vide = prix catalogue): ").strip()
                pn = None
                if s:
                    try:
                        pn = float(s.replace(",", "."))
                    except ValueError:
                        print("Prix négocié invalide → prix catalogue")
                        pn = None
                v = g.vendre_oeuvre(cid, oid, pn)
                print(f"Vente #{v.id_vente} | Œuvre #{v.id_oeuvre} -> Client #{v.id_client} | {v.prix_vente:.2f} le {v.date_vente}")
            
            elif ch == "8":
                print_h1("Rapport financier et artistique")

                try:
                    # Génère aussi le scatter et renvoie son chemin
                    ca, moy, scatter_path = g.generer_rapport_financier_et_artistique()
                except Exception as e:
                    print_warn(f"Impossible de générer le rapport : {e}")
                    # Ex: aucune vente enregistrée, ou Pandas/Matplotlib non installés
                    continue

                # -------- Tableaux --------
                # CA par nationalité (tri décroissant)
                rows_ca = []
                for nat, val in sorted(ca.items(), key=lambda kv: kv[1], reverse=True):
                    rows_ca.append([nat if nat else "(Inconnue)", f"{val:.2f}"])
                print_h1("Chiffre d'affaires par nationalité")
                print_table(rows_ca, headers=["Nationalité", "CA"])

                # Prix moyen par type (on force l'ordre Peinture/Sculpture si présents)
                order = ["Peinture", "Sculpture"]
                rows_moy = []
                for typ in order:
                    if typ in moy:
                        rows_moy.append([typ, f"{moy[typ]:.2f}"])
                for typ, val in sorted(moy.items()):
                    if typ not in order:
                        rows_moy.append([typ, f"{val:.2f}"])
                print_h1("Prix moyen par type d'œuvre")
                print_table(rows_moy, headers=["Type", "Prix moyen"])

                # -------- Graphiques PNG supplémentaires --------
                try:
                    import os
                    import matplotlib.pyplot as plt

                    out_dir = "reports"
                    os.makedirs(out_dir, exist_ok=True)

                    # 1) Barres — CA par nationalité
                    labels_nat = [row[0] for row in rows_ca] or ["(Aucune)"]
                    valeurs_nat = [float(ca.get(n if n != "(Inconnue)" else "", 0.0)) for n in labels_nat]

                    plt.figure()
                    plt.bar(labels_nat, valeurs_nat)  # pas de couleurs spécifiques
                    plt.title("CA par nationalité")
                    plt.ylabel("Chiffre d'affaires")
                    plt.xticks(rotation=20)
                    plt.tight_layout()
                    path_ca = os.path.join(out_dir, "ca_par_nationalite.png")
                    plt.savefig(path_ca)
                    plt.close()

                    # 2) Barres — Prix moyen par type
                    labels_type = [row[0] for row in rows_moy] or ["(Aucun)"]
                    valeurs_type = [float(str(row[1]).replace(",", "."))
                                    if isinstance(row[1], str) else float(row[1])
                                    for row in rows_moy] if rows_moy else [0.0]
                    # (rows_moy contient des strings formatées "xx.xx" → on re-caste)

                    plt.figure()
                    plt.bar(labels_type, valeurs_type)
                    plt.title("Prix moyen par type d'œuvre")
                    plt.ylabel("Prix moyen")
                    plt.xticks(rotation=0)
                    plt.tight_layout()
                    path_moy = os.path.join(out_dir, "prix_moyen_par_type.png")
                    plt.savefig(path_moy)
                    plt.close()

                    print_info(f"\nImages enregistrées :")
                    print_info(f" - Scatter : {scatter_path}")
                    print_info(f" - Barres CA : {path_ca}")
                    print_info(f" - Barres Prix moyen : {path_moy}")

                except ImportError:
                    print_warn("\n(Matplotlib n'est pas installé : `pip install matplotlib`)")
                except Exception as e:
                    print_warn(f"\n(Erreur lors de la génération des images : {e})")



            elif ch == "9":

                # ---- totaux globaux
                total_artistes = len(g.artistes)
                total_clients  = len(g.clients)
                total_oeuvres  = len(g.oeuvres)
                total_ventes   = len(g.ventes)

                print_h1("Résumé de la Galerie")
                rows_resume = [
                    ["Artistes", total_artistes],
                    ["Clients",  total_clients],
                    ["Œuvres",   total_oeuvres],
                    ["Ventes",   total_ventes],
                ]
                print_table(rows_resume, headers=["Élément", "Total"])

                # ---- état des œuvres
                if g.oeuvres:
                    en_stock = sum(1 for o in g.oeuvres.values() if o.statut == "En stock")
                    vendues  = sum(1 for o in g.oeuvres.values() if o.statut == "Vendue")

                    print_h1("État des Œuvres")
                    rows_etat = [
                        ["En stock", en_stock],
                        ["Vendues",  vendues],
                    ]
                    print_table(rows_etat, headers=["Statut", "Nombre"])
                else:
                    en_stock = 0
                    vendues = 0
                    print_info("\n(Aucune œuvre enregistrée pour le moment)")

                # ---- Génération des diagrammes PNG
                try:
                    import os
                    import matplotlib.pyplot as plt

                    # dossier de sortie (optionnel)
                    out_dir = "reports"
                    os.makedirs(out_dir, exist_ok=True)

                    # 1) Diagramme barres des totaux globaux
                    labels_totaux = ["Artistes", "Clients", "Œuvres", "Ventes"]
                    valeurs_totaux = [total_artistes, total_clients, total_oeuvres, total_ventes]

                    plt.figure()
                    plt.bar(labels_totaux, valeurs_totaux)  # pas de couleur spécifique
                    plt.title("Résumé — Totaux")
                    plt.ylabel("Total")
                    plt.tight_layout()
                    path_totaux = os.path.join(out_dir, "resume_totaux.png")
                    plt.savefig(path_totaux)
                    plt.close()

                    # 2) Diagramme barres de l'état des œuvres
                    labels_etat = ["En stock", "Vendues"]
                    valeurs_etat = [en_stock, vendues]

                    plt.figure()
                    plt.bar(labels_etat, valeurs_etat)  # pas de couleur spécifique
                    plt.title("Œuvres — État du stock")
                    plt.ylabel("Nombre")
                    plt.tight_layout()
                    path_etat = os.path.join(out_dir, "resume_etat_oeuvres.png")
                    plt.savefig(path_etat)
                    plt.close()

                    print_info(f"\nImages enregistrées : {path_totaux}  |  {path_etat}")

                except ImportError:
                    print_warn("\n(Matplotlib n'est pas installé : `pip install matplotlib`)")
                except Exception as e:
                    print_warn(f"\n(Erreur lors de la génération des images : {e})")


            elif ch == "0":
                print("Au revoir.")
                break
            else:
                print("Choix invalide.")
        except Exception as e:
            print(f"[Erreur] {e}")
