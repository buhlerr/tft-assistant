"""The Portuguese page: its catalogue against the page's source, and a snapshot's translation."""

import re

from tft_assistant.build import WEB_DIR, catalogue, in_portuguese
from tft_assistant.portuguese import translated
from tft_assistant.static_data import Augment, Item, StaticData, Trait, Unit

ENGLISH = re.compile(r"\b(?:the|The|its|Its|Click|boards that|of these) (?:\w|\$)|\bwith (?:it|its|your)\b")


def page():
    return "\n".join((WEB_DIR / name).read_text() for name in ("index.html", "app.js"))


def test_every_text_of_the_catalogue_is_in_the_page():
    source, gone = page(), []
    for text, wanted in catalogue():
        if text not in source:
            gone.append(text)
        source = source.replace(text, wanted)

    assert gone == [], "the page no longer has these texts: update web/pt.txt"


def test_no_english_sentence_is_left_in_the_portuguese_page():
    lines = [line for line in in_portuguese(page()).splitlines() if not line.lstrip().startswith("//")]
    left = [line.strip()[:200] for line in lines if ENGLISH.search(line)]

    assert left == [], "these lines need a pair in web/pt.txt"


def item(api_name, name, **facts):
    return Item(api_name, name, facts.pop("components", ()), None, None, False, **facts)


def test_a_snapshot_takes_the_games_portuguese_names_and_keeps_its_ids_and_figures():
    snapshot = {
        "label": "Patch 19.2, newest 20,000 matches",
        "comps": [
            {"name": "Juggernaut Bard", "style": "3-cost reroll", "share": 0.1, "guide": {"priority": ["Econ", "Odd"], "tip": "Slam items."}},
            {"name": "K/DA Juggernauts · Bard", "style": "Fast 9", "share": 0.2, "guide": None},
        ],
        "units": {"U": {"name": "Bard", "ability": ""}},
        "traits": {
            "J": {"name": "Juggernaut", "desc": "", "rows": []},
            "K": {"name": "K/DA", "desc": "", "rows": []},
        },
        "items": {
            "H": {"name": "Helm", "recipe": ["Tear"], "stats": "+20 Magic Resist · +3 Mana Regen", "desc": "Gain", "emblem_of": None},
            "T": {"name": "Tear", "recipe": [], "stats": "", "desc": "+1 Mana Regen", "emblem_of": None},
            "E": {"name": "Juggernaut Emblem", "recipe": [], "stats": "", "desc": "The holder gains", "emblem_of": "J"},
            "X": {"name": "Unknown", "recipe": [], "stats": "", "desc": "Only in English", "emblem_of": None},
        },
        "augments": {"A": {"name": "3/4 Time", "desc": "Gain 3 gold"}},
    }
    static = StaticData(
        {"U": Unit("U", "Bardo", 1, (), 0.0, None)},
        {"J": Trait("J", "Colosso", ()), "K": Trait("K", "K/DA", ())},
        {
            "T": item("T", "Lágrima da Deusa", description="Mana Regen +1 de Regeneração de Mana"),
            "H": item("H", "Elmo Adaptativo", components=("T",), description="Recebe 30 Armor and Magic Resist e 5% Health de Vida."),
            "E": item("E", "Emblema de Colosso"),
        },
        augments={"A": Augment("A", "Compasso 3/4", "Recebe 3 de ouro", None, None)},
    )

    made = translated(snapshot, static)

    assert made["label"] == "Patch 19.2, 20.000 partidas mais recentes"
    assert [comp["name"] for comp in made["comps"]] == ["Colosso Bardo", "K/DA Colosso · Bardo"]
    assert [(comp["style"], comp["share"]) for comp in made["comps"]] == [("Reroll de custo 3", 0.1), ("Fast 9", 0.2)]
    assert made["comps"][0]["guide"] == {"priority": ["Economia", "Odd"], "tip": "Slam items."}
    assert made["items"]["H"] == {
        "name": "Elmo Adaptativo",
        "recipe": ["Lágrima da Deusa"],
        "stats": "+20 Resistência Mágica · +3 Regeneração de Mana",
        "desc": "Recebe 30 Armadura e Resistência Mágica e 5% Vida.",
        "emblem_of": None,
    }
    assert made["items"]["T"]["desc"] == "+1 de Regeneração de Mana"
    assert made["items"]["E"]["desc"] == "O usuário ganha a característica Colosso."
    assert made["items"]["X"] == snapshot["items"]["X"]
    assert made["augments"] == {"A": {"name": "Compasso 3/4", "desc": "Recebe 3 de ouro"}}
    assert snapshot["comps"][0]["name"] == "Juggernaut Bard"
