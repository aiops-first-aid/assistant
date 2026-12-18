from dataclasses import dataclass, fields


def is_variable(term: str) -> bool:
    if bool(term) and term[0].isalpha() and term[0].isupper():
        return True
    return False


@dataclass(frozen=True)
class V:
    object: str
    attribute: str
    value: str

    @property
    def terms(self) -> tuple[str, str, str]:
        return (
            self.object,
            self.attribute,
            self.value,
        )

    def __post_init__(self) -> None:
        for f in fields(self):
            term = getattr(self, f.name)
            if not term:
                raise ValueError(f"{f.name} is empty")

    def __str__(self) -> str:
        return f"V({self.object}, {self.attribute}, {self.value})"


@dataclass(frozen=True)
class Fact:
    formula: V
    certainty: float

    def __post_init__(self) -> None:
        _check_certainty(self.certainty)

    def __str__(self) -> str:
        return f"{str(self.formula)} : {self.certainty:g}"


@dataclass(frozen=True)
class Implication:
    premises: tuple[V, ...]
    conclusion: V
    certainty: float

    def __post_init__(self) -> None:
        _check_certainty(self.certainty)
        object.__setattr__(self, "premises", tuple(self.premises))
        if not self.premises:
            raise ValueError("Premises should have at least one element")

    def __str__(self):

        premises = " & ".join(str(p) for p in self.premises)
        return f"{premises} -> {self.conclusion} : {self.certainty:g}"


def _check_certainty(certainty):
    if not 0 < certainty <= 1:
        raise ValueError(f"Certainty must be in range (0, 1>, value: {certainty}")
