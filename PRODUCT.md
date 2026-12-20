# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

A Teamfight Tactics player checks a second monitor during a live match. They
already have units and items and need to decide which composition to play
before the next round.

## Product Purpose

Help the player choose a comp quickly from what they have. A useful answer
identifies which units to keep, which slots can change, and who can carry the
items already built.

## Positioning

TFT Assistant derives comp cores and flex packages from ranked final boards.
It groups units across comps by the items they share, so the player can find
another direction that preserves an early item commitment.

## Operating Context

The player can start with early units in Openers, check item holders in Items,
or recreate a board in Planner to find nearby comps. Comps shows what a
candidate needs. Meta and Explorer provide patch and sample context when
the player wants to compare alternatives.

## Capabilities and Constraints

- The private web app reads snapshots embedded in a self-contained page.
  The local server also saves player notes.
- Ranked matches provide final units, star levels, items and trait totals.
  Patch membership comes from match time and the set calendar.
- Final boards cannot establish positions or round-by-round transitions.
  Treat saved positions and player-authored plans as separate evidence.
- Keep roster and unlock rules specific to each set. Augment recommendations
  are personal. Never show augment win rates.

## Evidence on Hand

- `docs/plan.md` explains the match fields, model and manual inputs.
- `src/tft_assistant/snapshot.py` defines the data available to the page.
- `src/tft_assistant/web/index.html` contains the English navigation and
  filter instructions.

## Product Principles

1. Start with what the player holds. A comp's popularity alone cannot tell
   them whether they can play it.
2. Separate the essential units from interchangeable ones so the player can
   judge how far their board is from a candidate.
3. Preserve options by showing which item investments transfer between comps.
4. Distinguish observed outcomes from suggested next steps and personal notes.
