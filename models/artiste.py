from dataclasses import dataclass, asdict


@dataclass
class Artiste:
    id_artiste: int
    nom: str
    nationalite: str
    annee_naissance: int


    def to_dict(self) -> dict:
        return asdict(self)