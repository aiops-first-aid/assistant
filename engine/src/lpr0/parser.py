import re
from pathlib import Path

from lpr0.formulas import Fact, Implication, V
from lpr0.knowledge_base import KnowledgeBase


class ParserError(ValueError):
    def __init__(self, text: str | None = None, line_number: int | None = None):
        message = "Parsing error"
        if text:
            message += f" in {text}"
        if line_number:
            message += f" in line: {line_number}"
        super().__init__(message)


def parse_formula(text: str) -> V:
    TERM = r"[\w-]+"
    match = re.fullmatch(
        rf"\s*V\s*\(\s*(?P<object>{TERM})\s*,\s*(?P<attribute>{TERM})\s*,\s*(?P<value>{TERM})\s*\)\s*",
        text,
    )
    if not match:
        raise ParserError(text)
    return V(match.group("object"), match.group("attribute"), match.group("value"))


def parse_line(text: str) -> Fact | Implication:
    splited = text.rsplit(":", 1)
    if len(splited) != 2:
        raise ParserError(text)
    try:
        certainty = float(splited[1])
    except ValueError as e:
        raise ParserError(text) from e

    match = splited[0].split("->")
    if len(match) == 2:
        premises = match[0].split("&")
        conclusion = match[1]
        try:
            implication = Implication(
                premises=[parse_formula(premise) for premise in premises],
                conclusion=parse_formula(conclusion),
                certainty=certainty,
            )
        except ValueError as e:
            raise ParserError(text) from e
        return implication
    if len(match) == 1:
        formula = parse_formula(splited[0])
        try:
            fact = Fact(formula, certainty)
            return fact
        except ValueError as e:
            raise ParserError(text) from e
    else:
        raise ParserError(text)


def parse_text(text: str) -> KnowledgeBase:
    facts = []
    implications = []

    for nr, line in enumerate(text.splitlines(), start=1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        try:
            obj = parse_line(line)
        except ParserError as e:
            raise ParserError(text=line, line_number=nr) from e
        if isinstance(obj, Fact):
            facts.append(obj)
        else:
            implications.append(obj)
    return KnowledgeBase(facts=tuple(facts), implications=tuple(implications))


def load_knowledge_base(path: str | Path) -> KnowledgeBase:
    text = Path(path).read_text(encoding="utf-8")
    return parse_text(text)
