from dataclasses import FrozenInstanceError

import pytest
from lpr0.formulas import Fact, Implication, V, is_variable


@pytest.mark.parametrize(
    ("term", "expected"), [("X", True), ("X_3", True), ("", False), ("1", False), ("a", False)]
)
def test_is_variable(term, expected):
    assert is_variable(term) == expected


def test_empty_term_V():
    with pytest.raises(ValueError):
        V("test", "", "test")


def test_equality_V():
    assert V("test1", "test2", "test3") == V("test1", "test2", "test3")


def test_hashable_V():
    assert len({V("test1", "test2", "test3"), V("test1", "test2", "test3")}) == 1


def test_immutability_V():
    formula = V("test1", "test2", "test3")
    with pytest.raises(FrozenInstanceError):
        formula.value = "t"


def test_str_V():
    assert str(V("test1", "test2", "test3")) == "V(test1, test2, test3)"


def test_terms_V():
    formula = V("cartservice", "cpu", "high")
    assert formula.object == "cartservice"
    assert formula.attribute == "cpu"
    assert formula.value == "high"
    assert formula.terms == ("cartservice", "cpu", "high")


def test_fact():
    fact = Fact(V("test1", "test2", "test3"), 1)
    assert fact.formula == V("test1", "test2", "test3")
    assert fact.certainty == 1


@pytest.mark.parametrize(("certainty"), [0.01, 0.5, 1])
def test_valid_certainty_fact(certainty):
    fact = Fact(V("test1", "test2", "test3"), certainty)
    assert fact.certainty == certainty


@pytest.mark.parametrize(("invalid_certainty"), [0, -0.5, 1.2, 6])
def test_invalid_certainty_fact(invalid_certainty):
    with pytest.raises(ValueError):
        Fact(V("test1", "test2", "test3"), invalid_certainty)


def test_hashable_fact():
    assert (
        len({Fact(V("test1", "test2", "test3"), 0.05), Fact(V("test1", "test2", "test3"), 0.05)})
        == 1
    )


def test_str_fact():
    assert str(Fact(V("test1", "test2", "test3"), 1)) == "V(test1, test2, test3) : 1"


def test_implication():
    implication = Implication(
        premises=(V("test1", "test2", "test3"),),
        conclusion=V("test3", "test1", "test3"),
        certainty=0.5,
    )
    assert implication.premises == (V("test1", "test2", "test3"),)
    assert implication.conclusion == V("test3", "test1", "test3")
    assert implication.certainty == 0.5


def test_no_premises_implication():
    with pytest.raises(ValueError):
        Implication(
            premises=(),
            conclusion=V("test3", "test1", "test3"),
            certainty=0.5,
        )


@pytest.mark.parametrize(("valid_certainty"), [0.01, 0.5, 1])
def test_valid_certainty_implication(valid_certainty):
    implication = Implication(
        premises=(V("test1", "test2", "test3"),),
        conclusion=V("test3", "test1", "test3"),
        certainty=valid_certainty,
    )
    assert implication.certainty == valid_certainty


@pytest.mark.parametrize(("invalid_certainty"), [0, -0.5, 1.2, 6])
def test_invalid_certainty_implication(invalid_certainty):
    with pytest.raises(ValueError):
        Implication(
            premises=(V("test1", "test2", "test3"),),
            conclusion=V("test3", "test1", "test3"),
            certainty=invalid_certainty,
        )


def test_hash_implication():
    assert (
        len(
            {
                Implication(
                    premises=(V("test1", "test2", "test3"),),
                    conclusion=V("test3", "test1", "test3"),
                    certainty=0.5,
                ),
                Implication(
                    premises=(V("test1", "test2", "test3"),),
                    conclusion=V("test3", "test1", "test3"),
                    certainty=0.5,
                ),
            }
        )
        == 1
    )


def test_str_implication():
    assert (
        str(
            Implication(
                premises=(
                    V("test1", "test2", "test3"),
                    V("test3", "test2", "test1"),
                ),
                conclusion=V("test3", "test1", "test3"),
                certainty=0.5110000,
            )
        )
        == "V(test1, test2, test3) & V(test3, test2, test1) -> V(test3, test1, test3) : 0.511"
    )


def test_list_implication():
    implication = Implication(
        premises=[
            V("test1", "test2", "test3"),
            V("test3", "test2", "test1"),
        ],
        conclusion=V("test3", "test1", "test3"),
        certainty=0.5,
    )

    assert implication.premises == (
        V("test1", "test2", "test3"),
        V("test3", "test2", "test1"),
    )
