from dataclasses import dataclass, asdict


@dataclass
class Vente:
    id_vente: int
    id_oeuvre: int
    id_client: int
    prix_vente: float
    date_vente: str # ISO 8601


    def to_dict(self) -> dict:
        return asdict(self)