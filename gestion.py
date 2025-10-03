import json, os
from datetime import datetime
from typing import Dict, List, Optional, Tuple
from models.artiste import Artiste
from models.client import Client
from models.oeuvre import OeuvreArt
from models.peinture import Peinture
from models.sculpture import Sculpture
from models.vente import Vente


class Galerie:
    def __init__(self, json_path: str = "galerie.json") -> None:
        self.json_path = json_path
        self.artistes: Dict[int, Artiste] = {}
        self.clients: Dict[int, Client] = {}
        self.oeuvres: Dict[int, OeuvreArt] = {}
        self.ventes: List[Vente] = []
        self._next_id_artiste = 1
        self._next_id_client = 1
        self._next_id_oeuvre = 1
        self._next_id_vente = 1
        self.charger()


    # ---- Persistance ----
    def sauvegarder(self) -> None:
        data = {
            "meta": {"next_ids": {
                "artiste": self._next_id_artiste,
                "client": self._next_id_client,
                "oeuvre": self._next_id_oeuvre,
                "vente": self._next_id_vente,
            }},
            "artistes": {k: v.to_dict() for k, v in self.artistes.items()},
            "clients": {k: v.to_dict() for k, v in self.clients.items()},
            "oeuvres": {k: v.to_dict() for k, v in self.oeuvres.items()},
            "ventes": [v.to_dict() for v in self.ventes],
        }
        with open(self.json_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)


    def charger(self) -> None:
        import json, os
        if not os.path.exists(self.json_path):
            return
        try:
            with open(self.json_path, "r", encoding="utf-8") as f:
                data = json.load(f)
        except Exception:
            return

        # --- IDs ---
        meta = data.get("meta", {}).get("next_ids", {})
        self._next_id_artiste = int(meta.get("artiste", 1))
        self._next_id_client  = int(meta.get("client", 1))
        self._next_id_oeuvre  = int(meta.get("oeuvre", 1))
        self._next_id_vente   = int(meta.get("vente", 1))

        # --- Artistes & Clients ---
        self.artistes = {int(k): Artiste(**v) for k, v in data.get("artistes", {}).items()}
        self.clients  = {int(k): Client(**v)  for k, v in data.get("clients",  {}).items()}

        # --- Oeuvres (reconstruction sûre, sans 'type_oeuvre' passé au __init__) ---
        self.oeuvres = {}
        for k, v in data.get("oeuvres", {}).items():
            t = (v.get("type_oeuvre") or v.get("__class__") or "OeuvreArt")
            # on extrait seulement les champs acceptés par les constructeurs
            base = {
                "id_oeuvre":  int(v.get("id_oeuvre")),
                "id_artiste": int(v.get("id_artiste")),
                "titre":      str(v.get("titre", "")),
                "annee":      int(v.get("annee", 0)),
                "prix":       float(v.get("prix", 0.0)),
                "statut":     str(v.get("statut", "En stock")),
            }

            if t == "Peinture":
                obj = Peinture(**base, technique=str(v.get("technique", "")))
            elif t == "Sculpture":
                obj = Sculpture(**base,
                                materiau=str(v.get("materiau", "")),
                                poids_kg=float(v.get("poids_kg", 0.0)))
            else:
                # par défaut: OeuvreArt
                obj = OeuvreArt(**base)

            self.oeuvres[int(k)] = obj

        # --- Ventes ---
        self.ventes = [Vente(**vv) for vv in data.get("ventes", [])]


    # ---- Génération d'IDs ----
    def _gen_id(self, kind: str) -> int:
        if kind == "artiste":
            self._next_id_artiste += 1; return self._next_id_artiste - 1
        if kind == "client":
            self._next_id_client += 1; return self._next_id_client - 1
        if kind == "oeuvre":
            self._next_id_oeuvre += 1; return self._next_id_oeuvre - 1
        if kind == "vente":
            self._next_id_vente += 1; return self._next_id_vente - 1
        raise ValueError("kind inconnu")

    # ---- Logique métier ----
    def ajouter_artiste(self, nom: str, nationalite: str, annee_naissance: int) -> Artiste:
        a = Artiste(self._gen_id("artiste"), nom.strip(), nationalite.strip(), int(annee_naissance))
        self.artistes[a.id_artiste] = a
        self.sauvegarder()
        return a
    
    def artistes_as_lines(self) -> list[str]:
        """Retourne des lignes prêtes à afficher : '  <id>: <nom> (<nationalité>)'."""
        if not self.artistes:
            return ["(Aucun artiste pour le moment)"]
        return [f"  {a.id_artiste}: {a.nom} ({a.nationalite})" for a in self.artistes.values()]


    def ajouter_client(self, nom: str, preferences_artistes: Optional[List[int]] = None) -> Client:
        prefs = [p for p in (preferences_artistes or []) if p in self.artistes]
        c = Client(self._gen_id("client"), nom.strip(), prefs)
        self.clients[c.id_client] = c
        self.sauvegarder()
        return c

    def ajouter_oeuvre(self, id_artiste: int, titre: str, annee: int, prix: float, type_oeuvre: str, **kw) -> OeuvreArt:
        if id_artiste not in self.artistes:
            raise ValueError("Artiste inconnu")
        if prix <= 0 or annee <= 0:
            raise ValueError("Prix/année invalides")
        oid = self._gen_id("oeuvre")
        if type_oeuvre.lower() == "peinture":
            obj = Peinture(oid, id_artiste, titre.strip(), int(annee), float(prix), "En stock", technique=kw.get("technique", ""))
        elif type_oeuvre.lower() == "sculpture":
            obj = Sculpture(oid, id_artiste, titre.strip(), int(annee), float(prix), "En stock", materiau=kw.get("materiau", ""), poids_kg=float(kw.get("poids_kg", 0.0)))
        else:
            raise ValueError("Type d'œuvre non supporté (Peinture/Sculpture)")
        self.oeuvres[obj.id_oeuvre] = obj
        self.sauvegarder()
        return obj

    def oeuvres_disponibles_par_artiste(self, id_artiste: int) -> List[OeuvreArt]:
        if id_artiste not in self.artistes:
            raise ValueError("Artiste inconnu")
        return [o for o in self.oeuvres.values() if o.id_artiste == id_artiste and o.statut == "En stock"]

    def rechercher_oeuvres(self, titre: Optional[str] = None, annee: Optional[int] = None) -> List[OeuvreArt]:
        res = list(self.oeuvres.values())
        if titre:
            t = titre.strip().lower()
            res = [o for o in res if t in o.titre.lower()]
        if annee is not None:
            res = [o for o in res if o.annee == int(annee)]
        return res

    def maj_prix(self, id_oeuvre: int, nouveau_prix: float) -> OeuvreArt:
        if id_oeuvre not in self.oeuvres:
            raise ValueError("Œuvre inconnue")
        if nouveau_prix <= 0:
            raise ValueError("Prix invalide")
        o = self.oeuvres[id_oeuvre]
        if o.statut == "Vendue":
            raise ValueError("Impossible de modifier le prix d'une œuvre déjà vendue")
        o.prix = float(nouveau_prix)
        self.sauvegarder()
        return o



    def vendre_oeuvre(self, id_client: int, id_oeuvre: int, prix_negocie: Optional[float] = None) -> Vente:
        if id_client not in self.clients:
            raise ValueError("Client inconnu")
        if id_oeuvre not in self.oeuvres:
            raise ValueError("Œuvre inconnue")
        o = self.oeuvres[id_oeuvre]
        if o.statut != "En stock":
            raise ValueError("Œuvre déjà vendue ou indisponible")
        prix_catalogue = o.prix
        if prix_negocie is None:
            prix_final = prix_catalogue
        else:
            if prix_negocie < 0.8 * prix_catalogue:
                raise ValueError("Le prix négocié ne peut pas être inférieur à 80% du prix initial")
            prix_final = float(prix_negocie)
        o.statut = "Vendue"
        v = Vente(self._gen_id("vente"), id_oeuvre, id_client, prix_final, datetime.now().isoformat(timespec="seconds"))
        self.ventes.append(v)
        self.sauvegarder()
        return v


    # ---- Rapports ----
    def generer_rapport_financier_et_artistique(self, image_path: str = "reports/rapport_artistes.png") -> Tuple[dict, dict, str]:
        import pandas as pd
        import matplotlib.pyplot as plt
        if not self.ventes:
            raise ValueError("Aucune vente enregistrée")
        df_ventes = pd.DataFrame([v.to_dict() for v in self.ventes])
        df_oeuvres = pd.DataFrame([o.to_dict() for o in self.oeuvres.values()])
        df_artistes = pd.DataFrame([a.to_dict() for a in self.artistes.values()])
        df = df_ventes.merge(df_oeuvres[["id_oeuvre","id_artiste","annee","type_oeuvre"]], on="id_oeuvre", how="left")
        df = df.merge(df_artistes[["id_artiste","nationalite"]], on="id_artiste", how="left")
        ca_par_nat = df.groupby("nationalite")["prix_vente"].sum().sort_values(ascending=False).to_dict()
        prix_moyen_par_type = df.groupby("type_oeuvre")["prix_vente"].mean().round(2).to_dict()
       # scatter + courbe de tendance rouge
        plt.figure()
        import numpy as np

        # s'assurer des bons types
        x = df["annee"].astype(int)
        y = df["prix_vente"].astype(float)

        # points
        plt.scatter(x, y)

        # ajustement polynomial (degré 2) et tracé de la courbe en rouge
        if len(x) >= 2:
            coeffs = np.polyfit(x, y, 2)        # degré 2
            poly = np.poly1d(coeffs)
            xs = np.linspace(x.min(), x.max(), 200)
            plt.plot(xs, poly(xs), color="red", linewidth=2, label="Tendance (poly2)")

        plt.title("Corrélation année de création vs prix de vente")
        plt.xlabel("Année de création")
        plt.ylabel("Prix de vente")
        plt.grid(True, alpha=0.3)
        if len(x) >= 2:
            plt.legend()
        plt.tight_layout()
        plt.savefig(image_path)
        plt.close()

        return ca_par_nat, prix_moyen_par_type, image_path
