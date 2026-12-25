"""storyloom/spoken.py: the two scripts the user rejected on 2026-12-24 fail, the text written after them passes."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from storyloom import spoken  # noqa: E402

REJECTED = [
    "Ottawa. December second. One government system. About one hundred twenty-five thousand documents affected, and "
    "officials say artificial intelligence tools appeared to be involved.",
    "So what exactly did the tool do? The answer matters because speed can change a defense completely.",
    "Here is the promise: we will separate three things. By the end, the unknown will be as important as the facts.",
    "But rewind: in late November, Canada's chief information officer announced unauthorized activity.",
]
REEL = [
    "Some of your photos might be sitting in an old paper mill in Finland.",
    "Google bought the whole place back in two thousand nine and filled it up with servers.",
    "It already had this tunnel from the fifties that brings in seawater, so they use that to keep everything cool.",
    "So when your phone says it's in the cloud, that's the cloud.",
    "It's a building by the sea, with some guy walking around swapping out hard drives.",
    "And the picture you deleted last night? That sits in the trash for thirty days.",
    "So it might still be in there with him.",
]


def test_the_rejected_text_fails_line_by_line_and_the_new_one_passes():
    found = spoken.problems(REJECTED)
    assert {i for i, _ in found} == {None, 0, 1, 2, 3}
    assert any("trailer" in why for i, why in found if i == 0)
    assert spoken.problems(REEL) == []


@pytest.mark.parametrize("lang, line", [
    ("en", "It isn't a cloud. It's a building."),
    ("en", "This is not science fiction; it is an official warning."),
    ("en", "They sell not just the drive but the building."),
    ("el", "Δεν είναι σύννεφο, είναι κτίριο."),
])
def test_knocking_down_a_claim_nobody_made_is_named(lang, line):
    assert any("nobody made" in why for _, why in spoken.problems([line], lang))


@pytest.mark.parametrize("line", [
    "The guard comes back at 3:40 and the door's open.",
    "It isn't open on Sundays, so they went in on a Sunday.",
    "It's slow. Really slow. But it runs on a card from 2021.",
])
def test_ordinary_speech_is_left_alone(line):
    assert spoken.problems([line]) == []


def test_a_possessive_is_not_a_contraction():
    text = ["Canada's minister read Ottawa's statement about the government's network and the portal's documents. " * 3]
    assert any("contractions" in why for _, why in spoken.problems(text))
    assert spoken.problems([text[0] + "It's gone, and they don't know who's got it."]) == []


def test_greek_stock_phrases_are_named():
    assert spoken.problems(["Και αυτό αλλάζει τα πάντα."], "el")
    assert spoken.problems(["Το αγόρασαν ολόκληρο και το γέμισαν μηχανήματα."], "el") == []
