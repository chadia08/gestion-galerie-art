from dataclasses import dataclass
from .oeuvre import OeuvreArt


@dataclass
class Peinture(OeuvreArt):
    technique: str = ""