from dataclasses import dataclass
from .oeuvre import OeuvreArt


@dataclass
class Sculpture(OeuvreArt):
    materiau: str = ""
    poids_kg: float = 0.0