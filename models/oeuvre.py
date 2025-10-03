from dataclasses import dataclass, asdict, field


@dataclass
class OeuvreArt:
    id_oeuvre: int
    id_artiste: int
    titre: str
    annee: int
    prix: float
    statut: str = "En stock" # 'En stock' ou 'Vendue'
    type_oeuvre: str = field(init=False, default="OeuvreArt")


    def __post_init__(self):
        self.type_oeuvre = self.__class__.__name__


    def to_dict(self) -> dict:
        d = asdict(self)
        d["type_oeuvre"] = self.type_oeuvre
        return d


    def __str__(self) -> str:
        return f"[{self.type_oeuvre}] #{self.id_oeuvre} — '{self.titre}' ({self.annee}) | Prix: {self.prix:.2f} | Statut: {self.statut} | ArtisteID: {self.id_artiste}"