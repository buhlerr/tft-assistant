"""The page's data in Brazilian Portuguese, with the names the game's own Portuguese client uses.

Riot publishes the same data in each language under the same ids, so a snapshot is translated by
id once it is built: the analysis reads the English roster alone, and both pages show the same
comps. The page's own words are in `web/pt.txt`, which `build.render_page` applies.
"""

from __future__ import annotations

import copy
import re
from collections.abc import Mapping
from typing import Any

from tft_assistant import data_dragon
from tft_assistant.sets import GameSet
from tft_assistant.static_data import DOCUMENT_URL, StaticData, daily

_STATS = {
    "Critical Strike Chance": "Chance de Acerto Crítico",
    "Attack Damage": "Dano de Ataque",
    "Ability Power": "Poder de Habilidade",
    "Attack Speed": "Velocidade de Ataque",
    "Magic Resist": "Resistência Mágica",
    "Crit Chance": "Chance de Crítico",
    "Mana Regen": "Regeneração de Mana",
    "Durability": "Durabilidade",
    "Health": "Vida",
    "Armor": "Armadura",
    "gold": "de ouro",
}
"""The stat names `static_data` and `descriptions` write, which stand for pictures in the game's text."""
_STAT = re.compile(rf"\b(?:{'|'.join(_STATS)})\b")
_STAT_PAIR = re.compile(rf"\b({'|'.join(_STATS)}) and (?={'|'.join(_STATS)})")
_STAT_TWICE = re.compile(rf"\b({'|'.join(_STATS.values())})(?: de)?((?: \+?[\d.,]+%? de)?) \1\b")

_PRIORITIES = {
    "Econ": "Economia",
    "Items": "Itens",
    "Combat": "Combate",
    "Emblem": "Emblema",
    "Trait": "Característica",
}
_LABELS = (
    (re.compile(r", last 3 days"), ", últimos 3 dias"),
    (re.compile(r", last 24 hours"), ", últimas 24 horas"),
    (re.compile(r"^Set (\d+), every stored match"), r"Conjunto \1, todas as partidas guardadas"),
    (re.compile(r", newest ([\d,]+) matches"), lambda found: f", {found[1].replace(',', '.')} partidas mais recentes"),
)
_STYLES = (
    (re.compile(r"^(\d)-cost reroll$"), r"Reroll de custo \1"),
    (re.compile(r"^Level (\d+)$"), r"Nível \1"),
)


def roster(game_set: GameSet) -> StaticData:
    """The set's units, traits, items and augments as the Portuguese client names them.

    Only the texts are meant to be read. What the English roster finds by an English name, such as
    an emblem's trait, and what it reads from the stored boards are missing here.
    """
    document = daily(DOCUMENT_URL.format(channel="latest").replace("en_us", "pt_br"), "cdragon-latest-pt_br.json")
    if game_set.source != "data-dragon":
        return StaticData.from_document(document, game_set.static_data)
    version = daily(data_dragon.VERSIONS_URL, "ddragon-versions.json")[0]
    address = data_dragon.DATA_URL.replace("en_US", "pt_BR")
    files = {
        name: daily(address.format(version=version, name=name), f"ddragon-{version}-pt_BR-{name}.json")
        for name in data_dragon.FILES
    }
    return data_dragon.roster(version, files, document, data_dragon.Observed(), game_set.static_data)


def _stats_named(text: str) -> str:
    """A game text with the stat names `descriptions` put in place of its pictures in Portuguese.

    The Portuguese text often names the stat beside its picture, and then says it once.
    """
    named = _STAT.sub(lambda found: _STATS[found[0]], _STAT_PAIR.sub(r"\1 e ", text))
    return _STAT_TWICE.sub(lambda found: f"{found[2].strip()} {found[1]}".strip(), named)


def _changed(text: str, changes: Any) -> str:
    for pattern, wanted in changes:
        text = pattern.sub(wanted, text)
    return text


def _name_words(snapshot: Mapping[str, Any], static: StaticData) -> dict[str, str]:
    """Each English name a comp's name is made of, with its Portuguese one.

    `snapshot._as_a_group` puts some traits in the plural. The Portuguese names stay singular.
    """
    words = {unit["name"]: static.units[unit_id].name for unit_id, unit in snapshot["units"].items() if unit_id in static.units}
    for trait_id, trait in snapshot["traits"].items():
        if trait_id in static.traits:
            words[trait["name"]] = words[f"{trait['name']}s"] = static.traits[trait_id].name
    return words


def translated(snapshot: Mapping[str, Any], static: StaticData) -> dict[str, Any]:
    """A copy of `snapshot` with the game's texts, the comps' names and the labels in Portuguese.

    A text `static` lacks stays in English, and so does a guide's advice, which its author wrote.
    """
    words = _name_words(snapshot, static)
    name = re.compile("|".join(rf"(?<!\w){re.escape(word)}(?!\w)" for word in sorted(words, key=len, reverse=True)) or r"(?!)")
    made = copy.deepcopy(dict(snapshot))
    made["label"] = _changed(made["label"], _LABELS)
    if "label" in made.get("meta", {}).get("baseline", {}):
        made["meta"]["baseline"]["label"] = _changed(made["meta"]["baseline"]["label"], _LABELS)
    for comp in made["comps"]:
        comp["name"] = name.sub(lambda found: words[found[0]], comp["name"])
        comp["style"] = _changed(comp["style"], _STYLES)
        if comp["guide"]:
            comp["guide"]["priority"] = [_PRIORITIES.get(kind, kind) for kind in comp["guide"]["priority"]]
    for unit_id, unit in made["units"].items():
        if unit_id in static.units:
            unit["name"] = static.units[unit_id].name
            unit["ability"] = _stats_named(static.units[unit_id].ability) or unit["ability"]
    for trait_id, trait in made["traits"].items():
        if trait_id in static.traits:
            theirs = static.traits[trait_id]
            trait["name"] = theirs.name
            trait["desc"] = _stats_named(theirs.description) or trait["desc"]
            if any(theirs.rows):
                trait["rows"] = [_stats_named(row) for row in theirs.rows]
    for item_id, item in made["items"].items():
        item["stats"] = _stats_named(item["stats"])
        if item_id not in static.items:
            continue
        theirs = static.items[item_id]
        item["name"] = theirs.name
        if item["recipe"]:
            item["recipe"] = [static.items[part].name if part in static.items else part for part in theirs.components]
        emblem_of = made["traits"].get(item["emblem_of"])
        gains = f"O usuário ganha a característica {emblem_of['name']}." if emblem_of else ""
        item["desc"] = _stats_named(theirs.description) or gains or item["desc"]
    for augment_id, augment in made["augments"].items():
        if augment_id in static.augments:
            augment["name"] = static.augments[augment_id].name
            augment["desc"] = _stats_named(static.augments[augment_id].description) or augment["desc"]
    made["augments"] = dict(sorted(made["augments"].items(), key=lambda entry: entry[1]["name"]))
    return made
