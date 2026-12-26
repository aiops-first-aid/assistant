import re
from pathlib import Path

import pytest
from lpr0.formulas import Fact, Implication, V
from lpr0.knowledge_base import KnowledgeBase
from lpr0.parser import ParserError, load_knowledge_base, parse_formula, parse_line, parse_text


def test_parse_formula():
    assert parse_formula("V(cartservice, cpu, high)") == V("cartservice", "cpu", "high")
    assert parse_formula(" V ( cartservice , cpu , high ) ") == V("cartservice", "cpu", "high")
    assert parse_formula("V(ad-service, cpu, high)") == V("ad-service", "cpu", "high")


@pytest.mark.parametrize(
    "formula",
    [
        "V(cartservice, cpu, high, hello)",
        "V(cartservice 2, cpu, high)",
        "V(cartservice, cpu, high,)",
        "B(cartservice, cpu, high) some junk",
        "",
        "V(cartservice, cpu, high",
        "V(cartservice, cpu)",
    ],
)
def test_fail_parse_formula(formula):
    with pytest.raises(ParserError):
        parse_formula(formula)


def test_error_message():
    with pytest.raises(ParserError, match=re.escape("Parsing error in V(cartservice, cpu, high,)")):
        parse_formula("V(cartservice, cpu, high,)")


@pytest.mark.parametrize(
    ("text, expected"),
    [
        (
            "V(X, cpu, high) : 0.01",
            Fact(
                formula=V("X", "cpu", "high"),
                certainty=0.01,
            ),
        ),
        (
            "V(X, cpu, high) & V(X, mem, normal) -> V(X, cause, cpu-overload) : 0.9",
            Implication(
                premises=(V("X", "cpu", "high"), V("X", "mem", "normal")),
                conclusion=V("X", "cause", "cpu-overload"),
                certainty=0.9,
            ),
        ),
        (
            "V(X,latency,high)&V(X,mem,normal)->V(X,cause,cpu):0.1",
            Implication(
                premises=(V("X", "latency", "high"), V("X", "mem", "normal")),
                conclusion=V("X", "cause", "cpu"),
                certainty=0.1,
            ),
        ),
    ],
)
def test_parse_line(text, expected):
    assert parse_line(text) == expected


@pytest.mark.parametrize(
    "text",
    [
        "V(X, cpu, high) : 1.01",
        "V(X, cpu, high) : 0",
        "V(X, cpu, high) & V(X, mem, normal) -> V(X, cause, cpu-overload) : abc",
        "V(X, cpu, high) :",
        "V(X, cpu, high) &-> V(X, cause, cpu-overload) : 0.99",
        "-> V(X, cause, cpu-overload) : 0.5",
        "V(X, cpu, high) &-> V(X, cause, cpu-overload) -> V(X, cause, cpu-overload) : 0.99",
    ],
)
def test_parse_line_invalid(text):
    with pytest.raises(ParserError):
        parse_line(text)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        (
            """


            V(X, cpu, high) & V(X, mem, normal) -> V(X, cause, cpu-overload) : 0.9
            V(X, cpu, high) : 0.01
            # hello
            """,
            KnowledgeBase(
                facts=(
                    Fact(
                        formula=V("X", "cpu", "high"),
                        certainty=0.01,
                    ),
                ),
                implications=(
                    Implication(
                        premises=(V("X", "cpu", "high"), V("X", "mem", "normal")),
                        conclusion=V("X", "cause", "cpu-overload"),
                        certainty=0.9,
                    ),
                ),
            ),
        ),
        (
            """

             # hello

            """,
            KnowledgeBase(facts=(), implications=()),
        ),
    ],
)
def test_parse_text(text, expected):
    assert parse_text(text) == expected


@pytest.mark.parametrize(
    "obj",
    [
        Fact(V("X", "cpu", "high"), 0.85),
        Implication(
            premises=(V("X", "cpu", "high"), V("X", "mem", "normal")),
            conclusion=V("X", "cause", "cpu-overload"),
            certainty=0.9,
        ),
    ],
)
def test_round_trip(obj):
    assert parse_line(str(obj)) == obj


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        (
            """
            V(X, high) : 0.01
            """,
            "Parsing error in V(X, high) : 0.01 in line: 2",
        )
    ],
)
def test_parse_text_error_line(text, expected):
    with pytest.raises(ParserError, match=re.escape(expected)):
        parse_text(text)


def test_load_knowledge_base(tmp_path):
    text = """
        V(X, cpu, high) & V(X, mem, normal) -> V(X, cause, cpu-overload) : 0.9
        V(X, cpu, high) : 0.01
        # hello
        """

    path = tmp_path / "kb.lpr"
    path.write_text(text, encoding="utf-8")

    assert load_knowledge_base(str(path)) == KnowledgeBase(
        facts=(
            Fact(
                formula=V("X", "cpu", "high"),
                certainty=0.01,
            ),
        ),
        implications=(
            Implication(
                premises=(V("X", "cpu", "high"), V("X", "mem", "normal")),
                conclusion=V("X", "cause", "cpu-overload"),
                certainty=0.9,
            ),
        ),
    )


KB_PATH = Path(__file__).parents[2] / "knowledge" / "online_boutique.lpr"


def test_real_knowledge_base_parses():
    kb = load_knowledge_base(KB_PATH)
    assert kb.implications
