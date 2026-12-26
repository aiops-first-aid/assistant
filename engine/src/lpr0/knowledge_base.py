from dataclasses import dataclass

from lpr0.formulas import Fact, Implication


@dataclass
class KnowledgeBase:
    facts: tuple[Fact, ...]
    implications: tuple[Implication, ...]
