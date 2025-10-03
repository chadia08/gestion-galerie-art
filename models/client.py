from dataclasses import dataclass, asdict, field
from typing import List


@dataclass
class Client:
    id_client: int
    nom: str
    preferences_artistes: List[int] = field(default_factory=list)


    def to_dict(self) -> dict:
        return asdict(self)