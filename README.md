# Pokérole Trainer Dashboard

Companion app for **Pokémon the Role Playing Game — Pokerole 2.0**.

![Python](https://img.shields.io/badge/Python-3.11-blue) ![PyQt5](https://img.shields.io/badge/PyQt5-5.15-green)

## Features

- **Trainer Sheet** — name, rank, nature, HP/Will bars, attributes (with ▼/▲ buttons), social stats, skills, badges
- **Party** — up to 6 Pokémon with sprites, full stat sheet, 718 learnable moves organized by type
- **Bag** — 15 item categories from the Pokerole 2.0 rulebook (Potions, Berries, Evolutionary Stones, Held Items, etc.)
- **Dice Roller** — d6 pool roller with success counting (4/5/6 = success), difficulty reference, roll history
- Auto-save on close, dark Pokémon-themed UI

## Run (no installation)

Download `PokeroleTrainer.exe` from the [Releases](../../releases) page and double-click it. No Python required.

## Run from source

```bash
pip install -r requirements.txt
python main.py
```

## Build exe

```bash
pip install -r requirements.txt
build.bat
# output: dist/PokeroleTrainer.exe
```

## Pokémon database

`pokemon_db.json` contains 67 Pokémon with Pokerole 2.0 stats. To add more, follow the existing JSON structure:

```json
{
  "Bulbasaur": {
    "number": 1,
    "types": ["Grass", "Poison"],
    "strength": 1, "dexterity": 1, "vitality": 2, "special": 3, "insight": 2,
    "hp_base": 4,
    "moves": [
      {"rank": "Starter", "type": "Grass", "name": "Vine Whip"}
    ]
  }
}
```

## License

Personal/educational use. Pokémon is © Nintendo / Game Freak. Pokerole 2.0 rulebook by the Pokerole team.
