#!/usr/bin/env python3
"""Pokérole Trainer Dashboard — Companion app for Pokémon the Role Playing Game (Pokerole 2.0)"""

import sys
import json
import random
import os
import urllib.request
from pathlib import Path
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *

APP_DIR = Path(os.path.dirname(os.path.abspath(sys.argv[0])))
if getattr(sys, 'frozen', False):
    APP_DIR = Path(sys._MEIPASS)
RUNTIME_DIR = Path(os.path.dirname(os.path.abspath(sys.argv[0])))
SAVE_FILE = RUNTIME_DIR / "save_data.json"
DB_FILE = APP_DIR / "pokemon_db.json"
SPRITES_DIR = RUNTIME_DIR / "sprites"
SPRITES_DIR.mkdir(exist_ok=True)
(SPRITES_DIR / "small").mkdir(exist_ok=True)
(SPRITES_DIR / "art").mkdir(exist_ok=True)

TYPE_COLORS = {
    "Normal": "#A8A878", "Fire": "#F08030", "Water": "#6890F0",
    "Electric": "#F8D030", "Grass": "#78C850", "Ice": "#98D8D8",
    "Fighting": "#C03028", "Poison": "#A040A0", "Ground": "#E0C068",
    "Flying": "#A890F0", "Psychic": "#F85888", "Bug": "#A8B820",
    "Rock": "#B8A038", "Ghost": "#705898", "Dragon": "#7038F8",
    "Dark": "#705848", "Steel": "#B8B8D0", "Fairy": "#EE99AC",
}

RANK_ORDER = ["Starter", "Beginner", "Amateur", "Ace", "Pro", "Master", "Champion"]
RANK_COLORS = {
    "Starter": "#8B6914", "Beginner": "#4CAF50", "Amateur": "#2196F3",
    "Ace": "#9C27B0", "Pro": "#FF5722", "Master": "#FFD700", "Champion": "#E63946"
}

TRAINER_SKILLS = {
    "Fight": ["Brawl", "Throw", "Evasion", "Weapons"],
    "Survival": ["Alert", "Athletic", "Nature", "Stealth"],
    "Social": ["Empathy", "Etiquette", "Intimidate", "Perform"],
    "Knowledge": ["Crafts", "Lore", "Medicine", "Science"],
}

POKEMON_SKILLS = {
    "Fight": ["Brawl", "Channel", "Clash", "Evasion"],
    "Survival": ["Alert", "Athletic", "Nature", "Stealth"],
    "Social": ["Allure", "Etiquette", "Intimidate", "Perform"],
}

ITEMS_DB = {
    "Trainer Gear": ["Big Camping Tent", "Small Camping Tent", "Sleeping Bag",
                     "Camping Stove & Cookware", "Canned Meal", "Regional Map",
                     "Compass", "Pokédex", "Pokédex Upgrade"],
    "Travel Items": ["Mountain Bike", "Inflatable Boat", "Fishing Rod", "Saddle", "Sled"],
    "Protection": ["Pokédolls", "Pokémon Repel", "Pepper Spray Can"],
    "Potions": ["Potion", "Super Potion", "Hyper Potion", "Max Potion", "Full Restore"],
    "Heals": ["Antidote", "Awakening", "Burn Heal", "Ice Heal", "Paralyze Heal", "Full Heal"],
    "Berries": ["Aspear Berry", "Cheri Berry", "Chesto Berry", "Oran Berry", "Pecha Berry",
                "Persim Berry", "Rawst Berry", "Sitrus Berry", "Lum Berry"],
    "Herbal Medicine": ["Energy Root", "Energy Powder", "Heal Powder", "Revival Herb"],
    "Revives": ["Revive", "Max Revive"],
    "Energetic Drinks": ["Berry Juice", "Fresh Water", "Sodapop", "Lemonade", "MooMoo Milk"],
    "Pokéballs": ["Pokéball", "Greatball", "Ultraball", "Masterball"],
    "Food": ["Pokémon Dry Food Pack", "Gourmet Food Can", "High Performance Food Sack"],
    "Vitamins": ["Protein", "Iron", "Calcium", "Zinc", "Carbos", "PP Up", "HP Up", "Rare Candy"],
    "Grooming": ["Grooming Kit", "Pokémon Costume", "Piece of Accessory"],
    "Evolutionary Stones": ["Fire Stone", "Thunder Stone", "Water Stone", "Leaf Stone",
                            "Moon Stone", "Sun Stone", "Shiny Stone", "Dusk Stone", "Dawn Stone"],
    "Held Items": ["Black Belt", "Black Glasses", "Charcoal", "Dragon Fang", "Hard Stone",
                   "Magnet", "Metal Coat", "Miracle Seed", "Mystic Water", "Never-Melt Ice",
                   "Poison Barb", "Sharp Beak", "Silk Scarf", "Silver Powder", "Soft Sand",
                   "Spell Tag", "Twisted Spoon", "Light Ball", "Lucky Punch", "Stick",
                   "Thick Club", "Amulet Coin", "Eviolite", "Expert Belt", "Life Orb",
                   "King's Rock", "Lucky Egg", "Quick Claw", "Razor Claw", "Razor Fang",
                   "Rocky Helmet", "Wide Lens"],
}

MOVES_DB = {
    "Bug": ["Attack Order", "Bug Bite", "Bug Buzz", "Defend Order", "Fell Stinger",
            "First Impression", "Fury Cutter", "Heal Order", "Infestation", "Leech Life",
            "Lunge", "Megahorn", "Pin Missile", "Pollen Puff", "Powder", "Quiver Dance",
            "Rage Powder", "Signal Beam", "Silver Wind", "Spider Web", "Steamroller",
            "Sticky Web", "String Shot", "Struggle Bug", "Tail Glow", "Twineedle",
            "U-Turn", "X-Scissor"],
    "Dark": ["Assurance", "Baddy Bad", "Beat Up", "Bite", "Brutal Swing", "Crunch",
             "Dark Pulse", "Dark Void", "Darkest Lariat", "Embargo", "Fake Tears",
             "False Surrender", "Feint Attack", "Flatter", "Fling", "Foul Play",
             "Hone Claws", "Hyperspace Fury", "Jaw Lock", "Knock Off", "Memento",
             "Nasty Plot", "Night Daze", "Night Slash", "Obstruct", "Parting Shot",
             "Payback", "Power Trip", "Punishment", "Pursuit", "Quash", "Snarl",
             "Snatch", "Sucker Punch", "Switcheroo", "Taunt", "Thief", "Throat Chop",
             "Topsy-Turvy", "Torment"],
    "Dragon": ["Breaking Swipe", "Clanging Scales", "Clangorous Soul", "Core Enforcer",
               "Draco Meteor", "Dragon Breath", "Dragon Claw", "Dragon Dance",
               "Dragon Darts", "Dragon Hammer", "Dragon Pulse", "Dragon Rage",
               "Dragon Rush", "Dragon Tail", "Dual Chop", "Dynamax Cannon",
               "Eternabeam", "Outrage", "Roar of Time", "Spacial Rend", "Twister"],
    "Electric": ["Aura Wheel", "Bolt Beak", "Bolt Strike", "Buzzy Buzz", "Charge",
                 "Charge Beam", "Discharge", "Eerie Impulse", "Electric Terrain",
                 "Electrify", "Electro Ball", "Electroweb", "Fusion Bolt", "Ion Deluge",
                 "Magnet Rise", "Magnetic Flux", "Nuzzle", "Overdrive", "Parabolic Charge",
                 "Pika Papow", "Plasma Fists", "Shock Wave", "Spark", "Thunder",
                 "Thunder Fang", "Thunder Punch", "Thunder Shock", "Thunder Wave",
                 "Thunderbolt", "Volt Switch", "Volt Tackle", "Wild Charge", "Zap Cannon",
                 "Zing Zap", "Zippy Zap"],
    "Fairy": ["Aromatic Mist", "Baby-Doll Eyes", "Charm", "Crafty Shield",
              "Dazzling Gleam", "Decorate", "Disarming Voice", "Draining Kiss",
              "Fairy Lock", "Fairy Wind", "Fleur Cannon", "Floral Healing",
              "Flower Shield", "Geomancy", "Light of Ruin", "Misty Terrain",
              "Moonblast", "Moonlight", "Nature's Madness", "Play Rough",
              "Sparkly Swirl", "Spirit Break", "Strange Steam", "Sweet Kiss"],
    "Fighting": ["Arm Thrust", "Aura Sphere", "Body Press", "Brick Break", "Bulk Up",
                 "Circle Throw", "Close Combat", "Counter", "Cross Chop", "Detect",
                 "Double Kick", "Drain Punch", "Dynamic Punch", "Final Gambit",
                 "Flying Press", "Focus Blast", "Focus Punch", "Force Palm",
                 "Hammer Arm", "High Jump Kick", "Jump Kick", "Karate Chop",
                 "Low Kick", "Low Sweep", "Mach Punch", "Mat Block", "Meteor Assault",
                 "No Retreat", "Octolock", "Power-up Punch", "Quick Guard", "Revenge",
                 "Reversal", "Rock Smash", "Rolling Kick", "Sacred Sword", "Secret Sword",
                 "Seismic Toss", "Sky Uppercut", "Storm Throw", "Submission",
                 "Superpower", "Triple Kick", "Vacuum Wave", "Vital Throw", "Wake-up Slap"],
    "Fire": ["Blast Burn", "Blaze Kick", "Blue Flare", "Burn Up", "Ember", "Eruption",
             "Fiery Dance", "Fire Blast", "Fire Fang", "Fire Lash", "Fire Pledge",
             "Fire Punch", "Fire Spin", "Flame Burst", "Flame Charge", "Flame Wheel",
             "Flamethrower", "Flare Blitz", "Fusion Flare", "Heat Crash", "Heat Wave",
             "Incinerate", "Inferno", "Lava Plume", "Magma Storm", "Mind Blown",
             "Mystical Fire", "Overheat", "Pyro Ball", "Sacred Fire", "Searing Shot",
             "Shell Trap", "Sizzly Slide", "Sunny Day", "V-Create", "Will-o-Wisp"],
    "Flying": ["Acrobatics", "Aerial Ace", "Aeroblast", "Air Cutter", "Air Slash",
               "Beak Blast", "Bounce", "Brave Bird", "Chatter", "Defog",
               "Dragon Ascent", "Drill Peck", "Feather Dance", "Floaty Fall", "Fly",
               "Gust", "Hurricane", "Mirror Move", "Oblivion Wing", "Peck", "Pluck",
               "Roost", "Sky Attack", "Sky Drop", "Tailwind", "Wing Attack"],
    "Ghost": ["Astonish", "Confuse Ray", "Curse", "Destiny Bond", "Grudge", "Hex",
              "Lick", "Moongeist Beam", "Night Shade", "Nightmare", "Ominous Wind",
              "Phantom Force", "Shadow Ball", "Shadow Bone", "Shadow Claw",
              "Shadow Force", "Shadow Punch", "Shadow Sneak", "Spectral Thief",
              "Spirit Shackle", "Spite", "Trick-or-Treat"],
    "Grass": ["Absorb", "Apple Acid", "Aromatherapy", "Branch Poke", "Bullet Seed",
              "Cotton Guard", "Cotton Spore", "Drum Beating", "Energy Ball",
              "Forest's Curse", "Frenzy Plant", "Giga Drain", "Grav Apple",
              "Grass Knot", "Grass Pledge", "Grass Whistle", "Grassy Terrain",
              "Horn Leech", "Ingrain", "Leaf Blade", "Leaf Storm", "Leaf Tornado",
              "Leafage", "Leech Seed", "Magical Leaf", "Mega Drain", "Needle Arm",
              "Petal Blizzard", "Petal Dance", "Power Whip", "Razor Leaf", "Sappy Seed",
              "Seed Bomb", "Seed Flare", "Sleep Powder", "Snap Trap", "Solar Beam",
              "Solar Blade", "Spiky Shield", "Spore", "Strength Sap", "Stun Spore",
              "Synthesis", "Trop Kick", "Vine Whip", "Wood Hammer", "Worry Seed"],
    "Ground": ["Bone Club", "Bone Rush", "Bonemerang", "Bulldoze", "Dig", "Drill Run",
               "Earth Power", "Earthquake", "Fissure", "High Horsepower", "Land's Wrath",
               "Magnitude", "Mud Bomb", "Mud Shot", "Mud Slap", "Mud Sport",
               "Precipice Blades", "Rototiller", "Sand Attack", "Sand Tomb", "Shore Up",
               "Spikes", "Stomping Tantrum", "Thousand Arrows", "Thousand Waves"],
    "Ice": ["Aurora Beam", "Aurora Veil", "Avalanche", "Blizzard", "Freeze Dry",
            "Freeze Shock", "Freezy Frost", "Frost Breath", "Glaciate", "Hail",
            "Haze", "Ice Ball", "Ice Beam", "Ice Burn", "Ice Fang", "Ice Hammer",
            "Ice Punch", "Ice Shard", "Icicle Crash", "Icicle Spear", "Icy Wind",
            "Mist", "Powder Snow", "Sheer Cold"],
    "Normal": ["Acupressure", "After You", "Assist", "Attract", "Barrage", "Baton Pass",
               "Belly Drum", "Bestow", "Bide", "Bind", "Block", "Body Slam",
               "Boomburst", "Camouflage", "Captivate", "Chip Away", "Comet Punch",
               "Confide", "Constrict", "Conversion", "Conversion 2", "Copycat",
               "Court Change", "Covet", "Crush Claw", "Crush Grip", "Cut",
               "Defense Curl", "Disable", "Dizzy Punch", "Double Hit", "Double Slap",
               "Double Team", "Double-Edge", "Echoed Voice", "Egg Bomb", "Encore",
               "Endeavor", "Endure", "Entrainment", "Explosion", "Extreme Speed",
               "Facade", "Fake Out", "False Swipe", "Feint", "Flail", "Flash",
               "Focus Energy", "Follow Me", "Foresight", "Frustration", "Fury Attack",
               "Fury Swipes", "Giga Impact", "Glare", "Growl", "Growth", "Guillotine",
               "Harden", "Head Charge", "Headbutt", "Heal Bell", "Helping Hand",
               "Hidden Power", "Horn Attack", "Horn Drill", "Howl", "Hyper Beam",
               "Hyper Fang", "Hyper Voice", "Judgment", "Laser Focus", "Last Resort",
               "Leer", "Lock-On", "Lovely Kiss", "Lucky Chant", "Me First", "Mean Look",
               "Mega Kick", "Mega Punch", "Metronome", "Mimic", "Milk Drink",
               "Mind Reader", "Minimize", "Morning Sun", "Multi-Attack", "Natural Gift",
               "Nature Power", "Noble Roar", "Odor Sleuth", "Pain Split", "Pay Day",
               "Perish Song", "Play Nice", "Pound", "Present", "Protect", "Psych Up",
               "Quick Attack", "Rage", "Rapid Spin", "Razor Wind", "Recover", "Recycle",
               "Reflect Type", "Refresh", "Relic Song", "Retaliate", "Return",
               "Revelation Dance", "Rock Climb", "Roar", "Round", "Safeguard",
               "Scary Face", "Scratch", "Screech", "Secret Power", "Self Destruct",
               "Sharpen", "Shell Smash", "Simple Beam", "Sing", "Sketch", "Skull Bash",
               "Slack Off", "Slam", "Slash", "Sleep Talk", "Smelling Salts",
               "Smokescreen", "Snore", "Soft Boiled", "Sonic Boom", "Spike Cannon",
               "Spit Up", "Splash", "Spotlight", "Stockpile", "Stomp", "Strength",
               "Stuff Cheeks", "Substitute", "Super Fang", "Supersonic", "Swagger",
               "Swallow", "Sweet Scent", "Swift", "Swords Dance", "Tackle", "Tail Slap",
               "Tail Whip", "Take Down", "Tearful Look", "Teatime", "Techno Blast",
               "Teeter Dance", "Thrash", "Tickle", "Transform", "Tri Attack",
               "Trump Card", "Uproar", "Veevee Volley", "Vice Grip", "Weather Ball",
               "Whirlwind", "Wish", "Work Up", "Wrap", "Yawn"],
    "Poison": ["Acid", "Acid Armor", "Acid Spray", "Baneful Bunker", "Belch",
               "Clear Smog", "Coil", "Cross Poison", "Gastro Acid", "Gunk Shot",
               "Poison Fang", "Poison Gas", "Poison Jab", "Poison Powder", "Poison Sting",
               "Poison Tail", "Purify", "Sludge", "Sludge Bomb", "Sludge Wave", "Smog",
               "Toxic", "Toxic Spikes", "Toxic Thread", "Venom Drench", "Venoshock"],
    "Psychic": ["Agility", "Ally Switch", "Amnesia", "Barrier", "Calm Mind", "Confusion",
                "Cosmic Power", "Dream Eater", "Extrasensory", "Future Sight",
                "Glitzy Glow", "Gravity", "Guard Split", "Guard Swap", "Heal Block",
                "Heal Pulse", "Healing Wish", "Heart Stamp", "Heart Swap",
                "Hyperspace Hole", "Hypnosis", "Imprison", "Instruct", "Kinesis",
                "Light Screen", "Lunar Dance", "Luster Purge", "Magic Coat",
                "Magic Powder", "Magic Room", "Meditate", "Miracle Eye", "Mirror Coat",
                "Mist Ball", "Photon Geyser", "Power Split", "Power Swap", "Power Trick",
                "Prismatic Laser", "Psybeam", "Psychic", "Psychic Fangs",
                "Psychic Terrain", "Psycho Boost", "Psycho Cut", "Psycho Shift",
                "Psyshock", "Psystrike", "Psywave", "Reflect", "Rest", "Role Play",
                "Skill Swap", "Speed Swap", "Stored Power", "Synchronoise",
                "Telekinesis", "Teleport", "Trick", "Trick Room", "Wonder Room",
                "Zen Headbutt"],
    "Rock": ["Accelerock", "Ancient Power", "Diamond Storm", "Head Smash", "Power Gem",
             "Rock Blast", "Rock Polish", "Rock Slide", "Rock Throw", "Rock Tomb",
             "Rock Wrecker", "Rollout", "Sandstorm", "Smack Down", "Stealth Rock",
             "Stone Edge", "Tar Shot", "Wide Guard"],
    "Steel": ["Anchor Shot", "Autotomize", "Behemoth Bash", "Behemoth Blade",
              "Bullet Punch", "Doom Desire", "Double Iron Bash", "Flash Cannon",
              "Gear Grind", "Gear Up", "Gyro Ball", "Heavy Slam", "Iron Defense",
              "Iron Head", "Iron Tail", "King's Shield", "Magnet Bomb", "Metal Burst",
              "Metal Claw", "Metal Sound", "Meteor Mash", "Mirror Shot", "Shift Gear",
              "Smart Strike", "Steel Beam", "Steel Wing", "Sunsteel Strike"],
    "Water": ["Aqua Jet", "Aqua Ring", "Aqua Tail", "Bouncy Bubble", "Brine", "Bubble",
              "Bubble Beam", "Clamp", "Crabhammer", "Dive", "Fishious Rend",
              "Hydro Cannon", "Hydro Pump", "Life Dew", "Liquidation", "Muddy Water",
              "Octazooka", "Origin Pulse", "Rain Dance", "Razor Shell", "Scald",
              "Snipe Shot", "Soak", "Sparkling Aria", "Splishy Splash", "Steam Eruption",
              "Surf", "Water Gun", "Water Pledge", "Water Pulse", "Water Shuriken",
              "Water Sport", "Water Spout", "Waterfall", "Whirlpool", "Withdraw"],
}

NATURES = [
    "Hardy", "Lonely", "Brave", "Adamant", "Naughty",
    "Bold", "Docile", "Relaxed", "Impish", "Lax",
    "Timid", "Hasty", "Serious", "Jolly", "Naive",
    "Modest", "Mild", "Quiet", "Bashful", "Rash",
    "Calm", "Gentle", "Sassy", "Careful", "Quirky",
]


def default_trainer():
    return {
        "name": "", "age": "16", "player": "", "concept": "",
        "nature": "Hardy", "money": 1500, "confidence": 0, "rank": "Starter",
        "hp_current": 5, "hp_max": 5, "will_current": 3, "will_max": 3,
        "attributes": {"Strength": 1, "Dexterity": 1, "Vitality": 1, "Insight": 1},
        "social": {"Tough": 1, "Cool": 1, "Beauty": 1, "Clever": 1, "Cute": 1},
        "skills": {s: 0 for cat in TRAINER_SKILLS.values() for s in cat},
        "extra_skills": [],
        "achievements": ["", "", ""],
        "pokedex_caught": 0, "pokedex_seen": 0,
        "badges": [],
        "party": [],
        "bag": {cat: {} for cat in ITEMS_DB},
    }


def load_data():
    if SAVE_FILE.exists():
        try:
            with open(SAVE_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            base = default_trainer()
            for key in base:
                if key not in data:
                    data[key] = base[key]
            if "skills" in data:
                for s in {s for cat in TRAINER_SKILLS.values() for s in cat}:
                    if s not in data["skills"]:
                        data["skills"][s] = 0
            return data
        except Exception:
            pass
    return default_trainer()


def save_data(data):
    try:
        with open(SAVE_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    except Exception as e:
        print(f"Save error: {e}")


def load_pokemon_db():
    try:
        with open(DB_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


POKEMON_DB = load_pokemon_db()


class SpriteLoader(QThread):
    """Downloads a Pokémon sprite in background and caches it to disk."""
    sprite_ready = pyqtSignal(int, str, bytes)

    def __init__(self, number: int, sprite_type: str = "small"):
        super().__init__()
        self.number = number
        self.sprite_type = sprite_type

    def run(self):
        if self.sprite_type == "art":
            url = (f"https://raw.githubusercontent.com/PokeAPI/sprites/master"
                   f"/sprites/pokemon/other/official-artwork/{self.number}.png")
            cache_path = SPRITES_DIR / "art" / f"{self.number}.png"
        else:
            url = (f"https://raw.githubusercontent.com/PokeAPI/sprites/master"
                   f"/sprites/pokemon/{self.number}.png")
            cache_path = SPRITES_DIR / "small" / f"{self.number}.png"

        # Serve from cache if available
        if cache_path.exists() and cache_path.stat().st_size > 0:
            with open(cache_path, "rb") as f:
                self.sprite_ready.emit(self.number, self.sprite_type, f.read())
            return

        # Download
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "PokeroleApp/1.0"})
            with urllib.request.urlopen(req, timeout=8) as resp:
                data = resp.read()
            with open(cache_path, "wb") as f:
                f.write(data)
            self.sprite_ready.emit(self.number, self.sprite_type, data)
        except Exception:
            pass  # UI falls back to colored placeholder


class SpriteLabel(QLabel):
    """QLabel that shows a type-colored placeholder then loads the real sprite async."""

    def __init__(self, number, types, size=72, sprite_type="small", parent=None):
        super().__init__(parent)
        self.poke_number = number
        self.types = types or ["Normal"]
        self._size = size
        self._sprite_type = sprite_type
        self._loader = None
        self.setFixedSize(size, size)
        self._show_placeholder()
        if isinstance(number, int) and number > 0:
            self._start_load()

    def _show_placeholder(self):
        color = TYPE_COLORS.get(self.types[0], "#999")
        txt = f"#{self.poke_number:03d}" if isinstance(self.poke_number, int) else "?"
        self.setText(txt)
        self.setAlignment(Qt.AlignCenter)
        r = self._size // 2
        self.setStyleSheet(
            f"background:{color}; border-radius:{r}px; "
            f"color:white; font-weight:bold; font-size:{max(9, self._size // 6)}px;"
        )

    def _start_load(self):
        self._loader = SpriteLoader(self.poke_number, self._sprite_type)
        self._loader.sprite_ready.connect(self._on_ready)
        self._loader.start()

    def _on_ready(self, number, sprite_type, data):
        if number != self.poke_number or sprite_type != self._sprite_type:
            return
        px = QPixmap()
        px.loadFromData(data)
        if not px.isNull():
            px = px.scaled(self._size, self._size,
                           Qt.KeepAspectRatio, Qt.SmoothTransformation)
            self.setPixmap(px)
            self.setText("")
            self.setStyleSheet("background: transparent;")


APP_STYLE = """
QMainWindow, QDialog { background-color: #1a1a2e; color: #e0e0e0; }
QWidget { background-color: #1a1a2e; color: #e0e0e0; font-family: 'Segoe UI', Arial, sans-serif; font-size: 12px; }
QTabWidget::pane { border: 2px solid #e63946; border-radius: 8px; background-color: #16213e; }
QTabBar::tab { background-color: #0f3460; color: #a0c4ff; padding: 10px 22px; border-radius: 5px 5px 0 0; font-weight: bold; font-size: 13px; min-width: 110px; margin-right: 2px; }
QTabBar::tab:selected { background-color: #e63946; color: white; }
QTabBar::tab:hover:!selected { background-color: #533483; }
QPushButton { background-color: #e63946; color: white; border: none; padding: 7px 16px; border-radius: 5px; font-weight: bold; font-size: 12px; }
QPushButton:hover { background-color: #c1121f; }
QPushButton:pressed { background-color: #9d0208; }
QPushButton#blue { background-color: #0f3460; color: #a0c4ff; border: 1px solid #533483; }
QPushButton#blue:hover { background-color: #1a5276; }
QPushButton#green { background-color: #2d6a4f; color: white; }
QPushButton#green:hover { background-color: #1b4332; }
QPushButton#small { padding: 3px 8px; font-size: 11px; }
QLineEdit, QTextEdit, QSpinBox, QComboBox { background-color: #0f3460; color: #e0e0e0; border: 1px solid #533483; border-radius: 4px; padding: 5px; }
QLineEdit:focus, QSpinBox:focus, QComboBox:focus { border: 1px solid #e63946; }
QSpinBox::up-button, QSpinBox::down-button { background-color: #533483; width: 18px; border-radius: 2px; }
QLabel { color: #e0e0e0; }
QLabel#title { color: #e63946; font-size: 20px; font-weight: bold; letter-spacing: 1px; }
QLabel#section { color: #a0c4ff; font-size: 14px; font-weight: bold; }
QLabel#small { color: #aaa; font-size: 11px; }
QGroupBox {
    border: 1px solid #533483;
    border-radius: 8px;
    margin-top: 16px;
    padding-top: 14px;
    color: #a0c4ff;
    font-weight: bold;
    font-size: 12px;
    background-color: #16213e;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 12px;
    padding: 0 6px;
    color: #e0e0e0;
    background-color: #533483;
    border-radius: 4px;
}
QScrollArea { border: none; background-color: transparent; }
QScrollBar:vertical { background: #0d1b3e; width: 8px; border-radius: 4px; margin: 2px; }
QScrollBar::handle:vertical { background: #533483; border-radius: 4px; min-height: 24px; }
QScrollBar::handle:vertical:hover { background: #7b52b9; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QScrollBar:horizontal { background: #0d1b3e; height: 8px; border-radius: 4px; margin: 2px; }
QScrollBar::handle:horizontal { background: #533483; border-radius: 4px; min-width: 24px; }
QScrollBar::handle:horizontal:hover { background: #7b52b9; }
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal { width: 0; }
QListWidget { background-color: #0f3460; border: 1px solid #533483; border-radius: 6px; }
QListWidget::item { padding: 5px 8px; border-radius: 3px; }
QListWidget::item:selected { background-color: #e63946; color: white; }
QListWidget::item:hover { background-color: #533483; }
QComboBox::drop-down { border: none; background: #533483; width: 22px; border-radius: 2px; }
QComboBox QAbstractItemView { background-color: #0f3460; color: #e0e0e0; selection-background-color: #e63946; border: 1px solid #533483; }
QToolTip { background-color: #16213e; color: #e0e0e0; border: 1px solid #e63946; padding: 5px; border-radius: 4px; }
QFrame#card { background-color: #16213e; border: 1px solid #533483; border-radius: 8px; }
QFrame#divider { background-color: #533483; max-height: 1px; }
"""


class _DotPainter(QWidget):
    """Internal painter widget — draws filled/empty dots."""
    clicked_value = pyqtSignal(int)

    def __init__(self, max_val, value, color, read_only, parent=None):
        super().__init__(parent)
        self._max = max_val
        self._value = value
        self._color = color
        self._read_only = read_only
        self._dot_size = 14
        self._spacing = 4
        self._update_size()
        if not read_only:
            self.setCursor(Qt.PointingHandCursor)

    def _update_size(self):
        self.setFixedSize(self._max * (self._dot_size + self._spacing) + 2, self._dot_size + 6)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        for i in range(self._max):
            x = i * (self._dot_size + self._spacing) + 1
            y = 3
            if i < self._value:
                p.setBrush(QColor(self._color))
                p.setPen(Qt.NoPen)
            else:
                p.setBrush(QColor("#1a1a2e"))
                p.setPen(QColor("#555"))
            p.drawEllipse(x, y, self._dot_size, self._dot_size)

    def mousePressEvent(self, event):
        if self._read_only:
            return
        x = event.x() - 1
        clicked = int(x // (self._dot_size + self._spacing)) + 1
        clicked = max(0, min(clicked, self._max))
        if clicked == self._value:
            clicked = 0
        self._value = clicked
        self.clicked_value.emit(self._value)
        self.update()

    def setValue(self, v):
        self._value = max(0, min(v, self._max))
        self.update()

    def setMax(self, m):
        self._max = max(1, m)
        self._update_size()
        self.update()


_BTN_STYLE = (
    "QPushButton{background:#0f3460;color:#a0c4ff;border:1px solid #533483;"
    "border-radius:4px;font-size:11px;font-weight:bold;padding:0;}"
    "QPushButton:hover{background:#533483;color:white;}"
    "QPushButton:pressed{background:#e63946;color:white;}"
)


class DotWidget(QWidget):
    """Dot rating widget with ▼/▲ buttons to decrease/increase the value."""
    valueChanged = pyqtSignal(int)

    def __init__(self, max_val=5, value=1, color="#e63946", read_only=False, parent=None):
        super().__init__(parent)
        self._max = max_val
        self._value = value
        self._color = color
        self._read_only = read_only
        self._setup_ui()

    def _setup_ui(self):
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(3)

        if not self._read_only:
            self.btn_minus = QPushButton("▼")
            self.btn_minus.setFixedSize(22, 22)
            self.btn_minus.setStyleSheet(_BTN_STYLE)
            self.btn_minus.setToolTip("Decrease")
            self.btn_minus.clicked.connect(lambda: self._change(-1))
            lay.addWidget(self.btn_minus)

        self._painter = _DotPainter(self._max, self._value, self._color, self._read_only)
        self._painter.clicked_value.connect(self._on_click)
        lay.addWidget(self._painter)

        if not self._read_only:
            self.btn_plus = QPushButton("▲")
            self.btn_plus.setFixedSize(22, 22)
            self.btn_plus.setStyleSheet(_BTN_STYLE)
            self.btn_plus.setToolTip("Increase")
            self.btn_plus.clicked.connect(lambda: self._change(1))
            lay.addWidget(self.btn_plus)

    def _change(self, delta):
        new_val = max(0, min(self._value + delta, self._max))
        if new_val != self._value:
            self._value = new_val
            self._painter.setValue(new_val)
            self.valueChanged.emit(new_val)

    def _on_click(self, v):
        self._value = v
        self.valueChanged.emit(v)

    def setValue(self, v):
        self._value = max(0, min(v, self._max))
        self._painter.setValue(self._value)

    def value(self):
        return self._value

    def setMax(self, m):
        self._max = max(1, m)
        self._painter.setMax(m)


class HPBar(QWidget):
    """Animated HP/Will bar with +/- buttons."""
    def __init__(self, label="HP", color="#e63946", parent=None):
        super().__init__(parent)
        self._label = label
        self._color = color
        self._current = 5
        self._maximum = 5
        self._setup_ui()

    def _setup_ui(self):
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(6)

        lbl = QLabel(self._label)
        lbl.setFixedWidth(38)
        lbl.setStyleSheet(f"color: {self._color}; font-weight: bold; font-size: 13px;")
        lay.addWidget(lbl)

        self.btn_minus = QPushButton("−")
        self.btn_minus.setObjectName("blue")
        self.btn_minus.setFixedSize(26, 26)
        self.btn_minus.clicked.connect(lambda: self.adjust(-1))
        lay.addWidget(self.btn_minus)

        self.bar = QProgressBar()
        self.bar.setMinimum(0)
        self.bar.setMaximum(self._maximum)
        self.bar.setValue(self._current)
        self.bar.setTextVisible(False)
        self.bar.setFixedHeight(20)
        self.bar.setStyleSheet(f"""
            QProgressBar {{ background: #0f3460; border-radius: 10px; border: 1px solid #533483; }}
            QProgressBar::chunk {{ background: {self._color}; border-radius: 10px; }}
        """)
        lay.addWidget(self.bar, 1)

        self.lbl_val = QLabel(f"{self._current}/{self._maximum}")
        self.lbl_val.setFixedWidth(50)
        self.lbl_val.setAlignment(Qt.AlignCenter)
        self.lbl_val.setStyleSheet("color: white; font-weight: bold;")
        lay.addWidget(self.lbl_val)

        self.btn_plus = QPushButton("+")
        self.btn_plus.setObjectName("blue")
        self.btn_plus.setFixedSize(26, 26)
        self.btn_plus.clicked.connect(lambda: self.adjust(1))
        lay.addWidget(self.btn_plus)

        self.spin_max = QSpinBox()
        self.spin_max.setRange(1, 30)
        self.spin_max.setValue(self._maximum)
        self.spin_max.setFixedWidth(55)
        self.spin_max.setPrefix("Max:")
        self.spin_max.valueChanged.connect(self._on_max_changed)
        lay.addWidget(self.spin_max)

    def adjust(self, delta):
        self._current = max(0, min(self._current + delta, self._maximum))
        self._refresh()

    def _on_max_changed(self, val):
        self._maximum = val
        self._current = min(self._current, val)
        self.bar.setMaximum(val)
        self._refresh()

    def _refresh(self):
        self.bar.setValue(self._current)
        pct = self._current / max(1, self._maximum)
        if pct > 0.5:
            color = self._color
        elif pct > 0.25:
            color = "#F08030"
        else:
            color = "#e63946" if self._color != "#e63946" else "#FF0000"
        self.bar.setStyleSheet(f"""
            QProgressBar {{ background: #0f3460; border-radius: 10px; border: 1px solid #533483; }}
            QProgressBar::chunk {{ background: {color}; border-radius: 10px; }}
        """)
        self.lbl_val.setText(f"{self._current}/{self._maximum}")

    def setValues(self, current, maximum):
        self._maximum = maximum
        self._current = min(current, maximum)
        self.spin_max.blockSignals(True)
        self.spin_max.setValue(maximum)
        self.spin_max.blockSignals(False)
        self.bar.setMaximum(maximum)
        self._refresh()

    def getCurrent(self):
        return self._current

    def getMaximum(self):
        return self._maximum


class TypeBadge(QLabel):
    def __init__(self, type_name, parent=None):
        super().__init__(type_name, parent)
        color = TYPE_COLORS.get(type_name, "#999")
        self.setStyleSheet(f"""
            background-color: {color};
            color: {'#222' if type_name in ('Electric', 'Normal', 'Ice', 'Flying', 'Steel', 'Fairy') else 'white'};
            border-radius: 8px;
            padding: 2px 8px;
            font-weight: bold;
            font-size: 11px;
        """)
        self.setAlignment(Qt.AlignCenter)
        self.setFixedHeight(20)


class TrainerTab(QWidget):
    data_changed = pyqtSignal()

    def __init__(self, data, parent=None):
        super().__init__(parent)
        self.data = data
        self._setup_ui()
        self._load_from_data()

    def _setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(12, 12, 12, 12)
        main_layout.setSpacing(10)

        title = QLabel("Trainer Sheet")
        title.setObjectName("title")
        title.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(title)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        content = QWidget()
        scroll.setWidget(content)
        layout = QVBoxLayout(content)
        layout.setContentsMargins(4, 4, 4, 4)
        layout.setSpacing(10)
        main_layout.addWidget(scroll)

        # ── Card section ──────────────────────────────────────────────
        card_box = QGroupBox("Trainer Card")
        card_lay = QGridLayout(card_box)
        card_lay.setSpacing(8)

        card_lay.addWidget(QLabel("Name:"), 0, 0)
        self.e_name = QLineEdit()
        self.e_name.setPlaceholderText("Trainer name")
        card_lay.addWidget(self.e_name, 0, 1)

        card_lay.addWidget(QLabel("Age:"), 0, 2)
        self.e_age = QLineEdit()
        self.e_age.setFixedWidth(60)
        card_lay.addWidget(self.e_age, 0, 3)

        card_lay.addWidget(QLabel("Player:"), 1, 0)
        self.e_player = QLineEdit()
        self.e_player.setPlaceholderText("Your real name")
        card_lay.addWidget(self.e_player, 1, 1)

        card_lay.addWidget(QLabel("Concept:"), 1, 2)
        self.e_concept = QLineEdit()
        self.e_concept.setPlaceholderText("e.g. Aspiring Champion")
        card_lay.addWidget(self.e_concept, 1, 3)

        card_lay.addWidget(QLabel("Nature:"), 2, 0)
        self.cb_nature = QComboBox()
        self.cb_nature.addItems(NATURES)
        card_lay.addWidget(self.cb_nature, 2, 1)

        card_lay.addWidget(QLabel("Money (₽):"), 2, 2)
        self.sp_money = QSpinBox()
        self.sp_money.setRange(0, 9999999)
        self.sp_money.setSingleStep(100)
        card_lay.addWidget(self.sp_money, 2, 3)

        card_lay.addWidget(QLabel("Rank:"), 3, 0)
        self.cb_rank = QComboBox()
        self.cb_rank.addItems(RANK_ORDER)
        card_lay.addWidget(self.cb_rank, 3, 1)

        card_lay.addWidget(QLabel("Confidence:"), 3, 2)
        self.sp_conf = QSpinBox()
        self.sp_conf.setRange(0, 99)
        card_lay.addWidget(self.sp_conf, 3, 3)

        layout.addWidget(card_box)

        # ── HP / Will bars ────────────────────────────────────────────
        hpwill_box = QGroupBox("HP & Will Points")
        hpwill_lay = QVBoxLayout(hpwill_box)
        hpwill_lay.setSpacing(8)
        self.hp_bar = HPBar("HP", "#e63946")
        hpwill_lay.addWidget(self.hp_bar)
        self.will_bar = HPBar("WILL", "#6890F0")
        hpwill_lay.addWidget(self.will_bar)
        tip = QLabel("HP = Base HP (4) + Vitality  |  WILL = Insight + 2")
        tip.setObjectName("small")
        hpwill_lay.addWidget(tip)
        layout.addWidget(hpwill_box)

        # ── Attributes ────────────────────────────────────────────────
        attrs_box = QGroupBox("Physical Attributes")
        attrs_lay = QGridLayout(attrs_box)
        attrs_lay.setSpacing(8)
        self.attr_dots = {}
        for i, attr in enumerate(["Strength", "Dexterity", "Vitality", "Insight"]):
            attrs_lay.addWidget(QLabel(attr + ":"), i, 0)
            dot = DotWidget(5, 1, "#e63946")
            dot.valueChanged.connect(lambda v, a=attr: self._on_attr_changed(a, v))
            self.attr_dots[attr] = dot
            attrs_lay.addWidget(dot, i, 1)
            sp = QSpinBox()
            sp.setRange(1, 10)
            sp.setValue(1)
            sp.setFixedWidth(55)
            sp.setToolTip(f"{attr} value (editable)")
            sp.valueChanged.connect(lambda v, a=attr: self._on_attr_spinbox(a, v))
            setattr(self, f"sp_{attr.lower()}", sp)
            attrs_lay.addWidget(sp, i, 2)
        layout.addWidget(attrs_box)

        # ── Social Attributes ─────────────────────────────────────────
        social_box = QGroupBox("Social Attributes")
        social_lay = QGridLayout(social_box)
        social_colors = {"Tough": "#C03028", "Cool": "#2196F3", "Beauty": "#E91E63",
                         "Clever": "#4CAF50", "Cute": "#FF80AB"}
        self.social_dots = {}
        for i, soc in enumerate(["Tough", "Cool", "Beauty", "Clever", "Cute"]):
            social_lay.addWidget(QLabel(soc + ":"), i, 0)
            dot = DotWidget(5, 1, social_colors[soc])
            dot.valueChanged.connect(lambda v, s=soc: self._on_social_changed(s, v))
            self.social_dots[soc] = dot
            social_lay.addWidget(dot, i, 1)
            sp = QSpinBox()
            sp.setRange(1, 10)
            sp.setValue(1)
            sp.setFixedWidth(55)
            sp.valueChanged.connect(lambda v, s=soc: self._on_social_spinbox(s, v))
            setattr(self, f"sp_{soc.lower()}", sp)
            social_lay.addWidget(sp, i, 2)
        layout.addWidget(social_box)

        # ── Skills ────────────────────────────────────────────────────
        skills_box = QGroupBox("Skills")
        skills_lay = QGridLayout(skills_box)
        skills_lay.setSpacing(6)
        self.skill_spins = {}
        col_offset = 0
        for cat, skills in TRAINER_SKILLS.items():
            cat_lbl = QLabel(cat)
            cat_lbl.setObjectName("section")
            cat_lbl.setStyleSheet("color: #a0c4ff; font-weight: bold; font-size: 12px;")
            skills_lay.addWidget(cat_lbl, 0, col_offset, 1, 3)
            for row, skill in enumerate(skills, start=1):
                skills_lay.addWidget(QLabel(skill + ":"), row, col_offset)
                sp = QSpinBox()
                sp.setRange(0, 5)
                sp.setFixedWidth(55)
                sp.valueChanged.connect(self._on_skill_changed)
                self.skill_spins[skill] = sp
                skills_lay.addWidget(sp, row, col_offset + 1)
            col_offset += 3
        layout.addWidget(skills_box)

        # ── Achievements & Pokédex ────────────────────────────────────
        misc_box = QGroupBox("Achievements & Pokédex")
        misc_lay = QGridLayout(misc_box)
        misc_lay.addWidget(QLabel("Achievements:"), 0, 0)
        self.ach_edits = []
        for i in range(3):
            e = QLineEdit()
            e.setPlaceholderText(f"Achievement {i+1}")
            self.ach_edits.append(e)
            misc_lay.addWidget(e, i, 1)
        misc_lay.addWidget(QLabel("Pokédex Caught:"), 3, 0)
        self.sp_caught = QSpinBox()
        self.sp_caught.setRange(0, 9999)
        misc_lay.addWidget(self.sp_caught, 3, 1)
        misc_lay.addWidget(QLabel("Pokédex Seen:"), 4, 0)
        self.sp_seen = QSpinBox()
        self.sp_seen.setRange(0, 9999)
        misc_lay.addWidget(self.sp_seen, 4, 1)
        layout.addWidget(misc_box)

        # ── Gym Badges ────────────────────────────────────────────────
        badges_box = QGroupBox("Gym Badges")
        badges_lay = QHBoxLayout(badges_box)
        self.badge_checks = []
        badge_names = ["Badge 1", "Badge 2", "Badge 3", "Badge 4",
                       "Badge 5", "Badge 6", "Badge 7", "Badge 8"]
        for name in badge_names:
            chk = QCheckBox(name)
            chk.setStyleSheet("font-size: 11px;")
            self.badge_checks.append(chk)
            badges_lay.addWidget(chk)
        layout.addWidget(badges_box)

        # ── Save button ───────────────────────────────────────────────
        btn_save = QPushButton("💾  Save Character")
        btn_save.setObjectName("green")
        btn_save.clicked.connect(self._save)
        layout.addWidget(btn_save)

        layout.addStretch()

    def _on_attr_changed(self, attr, val):
        sp = getattr(self, f"sp_{attr.lower()}")
        sp.blockSignals(True)
        sp.setValue(max(val, 1))
        sp.blockSignals(False)
        self.data["attributes"][attr] = max(val, 1)

    def _on_attr_spinbox(self, attr, val):
        dot = self.attr_dots[attr]
        dot.setValue(min(val, 5))
        self.data["attributes"][attr] = val

    def _on_social_changed(self, soc, val):
        sp = getattr(self, f"sp_{soc.lower()}")
        sp.blockSignals(True)
        sp.setValue(max(val, 1))
        sp.blockSignals(False)
        self.data["social"][soc] = max(val, 1)

    def _on_social_spinbox(self, soc, val):
        dot = self.social_dots[soc]
        dot.setValue(min(val, 5))
        self.data["social"][soc] = val

    def _on_skill_changed(self):
        for skill, sp in self.skill_spins.items():
            self.data["skills"][skill] = sp.value()

    def _load_from_data(self):
        d = self.data
        self.e_name.setText(d.get("name", ""))
        self.e_age.setText(str(d.get("age", "16")))
        self.e_player.setText(d.get("player", ""))
        self.e_concept.setText(d.get("concept", ""))
        idx = self.cb_nature.findText(d.get("nature", "Hardy"))
        if idx >= 0:
            self.cb_nature.setCurrentIndex(idx)
        self.sp_money.setValue(d.get("money", 1500))
        rank_idx = self.cb_rank.findText(d.get("rank", "Starter"))
        if rank_idx >= 0:
            self.cb_rank.setCurrentIndex(rank_idx)
        self.sp_conf.setValue(d.get("confidence", 0))
        self.hp_bar.setValues(d.get("hp_current", 5), d.get("hp_max", 5))
        self.will_bar.setValues(d.get("will_current", 3), d.get("will_max", 3))
        for attr, dot in self.attr_dots.items():
            val = d["attributes"].get(attr, 1)
            dot.setValue(min(val, 5))
            getattr(self, f"sp_{attr.lower()}").setValue(val)
        for soc, dot in self.social_dots.items():
            val = d["social"].get(soc, 1)
            dot.setValue(min(val, 5))
            getattr(self, f"sp_{soc.lower()}").setValue(val)
        for skill, sp in self.skill_spins.items():
            sp.setValue(d["skills"].get(skill, 0))
        for i, e in enumerate(self.ach_edits):
            achs = d.get("achievements", [])
            e.setText(achs[i] if i < len(achs) else "")
        self.sp_caught.setValue(d.get("pokedex_caught", 0))
        self.sp_seen.setValue(d.get("pokedex_seen", 0))
        badges = d.get("badges", [])
        for i, chk in enumerate(self.badge_checks):
            chk.setChecked(i < len(badges) and badges[i])

    def _save(self):
        d = self.data
        d["name"] = self.e_name.text()
        d["age"] = self.e_age.text()
        d["player"] = self.e_player.text()
        d["concept"] = self.e_concept.text()
        d["nature"] = self.cb_nature.currentText()
        d["money"] = self.sp_money.value()
        d["rank"] = self.cb_rank.currentText()
        d["confidence"] = self.sp_conf.value()
        d["hp_current"] = self.hp_bar.getCurrent()
        d["hp_max"] = self.hp_bar.getMaximum()
        d["will_current"] = self.will_bar.getCurrent()
        d["will_max"] = self.will_bar.getMaximum()
        d["achievements"] = [e.text() for e in self.ach_edits]
        d["pokedex_caught"] = self.sp_caught.value()
        d["pokedex_seen"] = self.sp_seen.value()
        d["badges"] = [chk.isChecked() for chk in self.badge_checks]
        save_data(d)
        QMessageBox.information(self, "Saved", "Trainer data saved successfully!")


class PokemonDetailDialog(QDialog):
    """Full Pokémon sheet view."""
    def __init__(self, pokemon_save, parent=None):
        super().__init__(parent)
        self.pokemon = pokemon_save
        self.setWindowTitle(f"Pokémon Sheet — {pokemon_save.get('nickname', pokemon_save.get('species', ''))}")
        self.setMinimumSize(700, 650)
        self.setStyleSheet(APP_STYLE)
        self._setup_ui()

    def _setup_ui(self):
        lay = QVBoxLayout(self)
        lay.setContentsMargins(16, 16, 16, 16)
        lay.setSpacing(10)

        p = self.pokemon
        species = p.get("species", "Unknown")
        pdb = POKEMON_DB.get(species, {})

        # Header
        hdr = QWidget()
        hdr.setStyleSheet("background-color: #16213e; border-radius: 10px;")
        hdr_lay = QHBoxLayout(hdr)
        hdr_lay.setContentsMargins(16, 12, 16, 12)

        # Official artwork sprite (large, async)
        types = pdb.get("types", ["Normal"])
        num = pdb.get("number", 0)
        art_sprite = SpriteLabel(num, types, size=130, sprite_type="art")
        art_sprite.setStyleSheet("background: transparent;")
        hdr_lay.addWidget(art_sprite)

        info = QVBoxLayout()
        nickname = p.get("nickname", species)
        name_lbl = QLabel(nickname)
        name_lbl.setStyleSheet("color: white; font-size: 22px; font-weight: bold;")
        info.addWidget(name_lbl)
        if nickname != species:
            sp_lbl = QLabel(f"Species: {species}")
            sp_lbl.setStyleSheet("color: #aaa; font-size: 13px;")
            info.addWidget(sp_lbl)
        type_row = QHBoxLayout()
        for t in types:
            type_row.addWidget(TypeBadge(t))
        type_row.addStretch()
        info.addLayout(type_row)
        rank_color = RANK_COLORS.get(p.get("rank", "Starter"), "#fff")
        rank_lbl = QLabel(f"Rank: {p.get('rank', 'Starter')}  |  Ability: {p.get('ability', 'Unknown')}")
        rank_lbl.setStyleSheet(f"color: {rank_color}; font-size: 12px; font-weight: bold;")
        info.addWidget(rank_lbl)
        sz_wt = QLabel(f"Height: {pdb.get('height', '?')}  |  Weight: {pdb.get('weight', '?')}")
        sz_wt.setStyleSheet("color: #aaa; font-size: 11px;")
        info.addWidget(sz_wt)
        hdr_lay.addLayout(info, 1)
        lay.addWidget(hdr)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        content = QWidget()
        scroll.setWidget(content)
        cl = QVBoxLayout(content)
        cl.setSpacing(10)
        lay.addWidget(scroll)

        # HP / Will
        bars_box = QGroupBox("HP & Will")
        bars_lay = QVBoxLayout(bars_box)
        self.hp_bar = HPBar("HP", "#e63946")
        self.hp_bar.setValues(p.get("hp_current", 4), p.get("hp_max", 4))
        bars_lay.addWidget(self.hp_bar)
        self.will_bar = HPBar("WILL", "#6890F0")
        self.will_bar.setValues(p.get("will_current", 3), p.get("will_max", 3))
        bars_lay.addWidget(self.will_bar)
        cl.addWidget(bars_box)

        # Stats
        stats_box = QGroupBox("Attributes")
        stats_lay = QGridLayout(stats_box)
        self.stat_spins = {}
        stat_colors = {"Strength": "#e63946", "Dexterity": "#F08030",
                       "Vitality": "#78C850", "Special": "#9C27B0", "Insight": "#6890F0"}
        for i, stat in enumerate(["Strength", "Dexterity", "Vitality", "Special", "Insight"]):
            stats_lay.addWidget(QLabel(stat + ":"), i, 0)
            base = pdb.get(stat.lower(), 1) if stat != "Insight" else pdb.get("insight", 1)
            lim = pdb.get(f"{stat.lower()[:3]}_limit", 5)
            dot = DotWidget(min(lim, 10), p.get("attributes", {}).get(stat, base), stat_colors[stat])
            stats_lay.addWidget(dot, i, 1)
            sp = QSpinBox()
            sp.setRange(0, 12)
            sp.setValue(p.get("attributes", {}).get(stat, base))
            sp.setFixedWidth(60)
            self.stat_spins[stat] = sp
            stats_lay.addWidget(sp, i, 2)
            lim_lbl = QLabel(f"(Limit: {lim})")
            lim_lbl.setObjectName("small")
            stats_lay.addWidget(lim_lbl, i, 3)
        cl.addWidget(stats_box)

        # Quick references
        qr_box = QGroupBox("Quick References")
        qr_lay = QGridLayout(qr_box)
        refs = [
            ("Item:", p.get("held_item", "None")),
            ("Status:", p.get("status", "Healthy")),
            ("Initiative:", f"Dex + Alert = {p.get('attributes',{}).get('Dexterity',1)}"),
            ("DEF/SP.DEF:", f"{p.get('attributes',{}).get('Vitality',1)} / {p.get('attributes',{}).get('Insight',1)}"),
        ]
        for i, (lbl, val) in enumerate(refs):
            qr_lay.addWidget(QLabel(lbl), i, 0)
            e = QLineEdit(str(val))
            qr_lay.addWidget(e, i, 1)
        cl.addWidget(qr_box)

        # Skills
        skl_box = QGroupBox("Skills")
        skl_lay = QGridLayout(skl_box)
        self.poke_skill_spins = {}
        col = 0
        for cat, skills in POKEMON_SKILLS.items():
            lbl = QLabel(cat)
            lbl.setStyleSheet("color: #a0c4ff; font-weight: bold;")
            skl_lay.addWidget(lbl, 0, col, 1, 2)
            for row, skill in enumerate(skills, 1):
                skl_lay.addWidget(QLabel(skill + ":"), row, col)
                sp = QSpinBox()
                sp.setRange(0, 5)
                sp.setValue(p.get("skills", {}).get(skill, 0))
                sp.setFixedWidth(55)
                self.poke_skill_spins[skill] = sp
                skl_lay.addWidget(sp, row, col + 1)
            col += 3
        cl.addWidget(skl_box)

        # Social & Happiness
        soc_box = QGroupBox("Social & Happiness")
        soc_lay = QGridLayout(soc_box)
        self.soc_spins = {}
        for i, soc in enumerate(["Tough", "Cool", "Beauty", "Clever", "Cute"]):
            soc_lay.addWidget(QLabel(soc + ":"), i, 0)
            sp = QSpinBox()
            sp.setRange(0, 5)
            sp.setValue(p.get("social", {}).get(soc, 1))
            sp.setFixedWidth(55)
            self.soc_spins[soc] = sp
            soc_lay.addWidget(sp, i, 1)
        soc_lay.addWidget(QLabel("Happiness (0-5):"), 0, 3)
        self.sp_happy = QSpinBox()
        self.sp_happy.setRange(0, 5)
        self.sp_happy.setValue(p.get("happiness", 2))
        soc_lay.addWidget(self.sp_happy, 0, 4)
        soc_lay.addWidget(QLabel("Loyalty (0-5):"), 1, 3)
        self.sp_loyal = QSpinBox()
        self.sp_loyal.setRange(0, 5)
        self.sp_loyal.setValue(p.get("loyalty", 2))
        soc_lay.addWidget(self.sp_loyal, 1, 4)
        soc_lay.addWidget(QLabel("Battles:"), 2, 3)
        self.sp_battles = QSpinBox()
        self.sp_battles.setRange(0, 9999)
        self.sp_battles.setValue(p.get("battles", 0))
        soc_lay.addWidget(self.sp_battles, 2, 4)
        soc_lay.addWidget(QLabel("Victories:"), 3, 3)
        self.sp_victories = QSpinBox()
        self.sp_victories.setRange(0, 9999)
        self.sp_victories.setValue(p.get("victories", 0))
        soc_lay.addWidget(self.sp_victories, 3, 4)
        cl.addWidget(soc_box)

        # Moves
        moves_box = QGroupBox("Moves")
        moves_lay = QVBoxLayout(moves_box)

        # Build pool: species-specific moves (with rank) + all MOVES_DB moves for types
        _types_for_moves = pdb.get("types", ["Normal"])
        _species_map = {m["name"]: m for m in pdb.get("moves", [])}
        _pool = {}
        for _t in _types_for_moves:
            for _mn in MOVES_DB.get(_t, []):
                if _mn not in _pool:
                    _pool[_mn] = _species_map.get(_mn, {"name": _mn, "type": _t, "rank": "—"})
        for _mn, _md in _species_map.items():
            if _mn not in _pool:
                _pool[_mn] = _md
        self._move_pool = _pool

        learned = p.get("learned_moves", [])

        learned_lbl = QLabel("Learned Moves:")
        learned_lbl.setStyleSheet("color: #a0c4ff; font-weight: bold;")
        moves_lay.addWidget(learned_lbl)

        self.learned_list = QListWidget()
        self.learned_list.setFixedHeight(140)
        self.learned_list.setVerticalScrollMode(QAbstractItemView.ScrollPerPixel)
        self.learned_list.setStyleSheet(
            "QListWidget{background:#0f3460;border:1px solid #533483;border-radius:6px;}"
            "QListWidget::item{padding:4px 8px;}"
            "QListWidget::item:selected{background:#e63946;color:white;}"
            "QListWidget::item:hover{background:#533483;}"
        )
        for _mn in learned:
            _md = _pool.get(_mn, {"name": _mn, "type": "Normal", "rank": "—"})
            _tc = TYPE_COLORS.get(_md["type"], "#999")
            item = QListWidgetItem(f"{_md['type']:8}  {_mn}  [{_md['rank']}]")
            item.setData(Qt.UserRole, _mn)
            item.setForeground(QColor("white"))
            item.setBackground(QColor(_tc).darker(220))
            self.learned_list.addItem(item)
        moves_lay.addWidget(self.learned_list)

        add_row = QHBoxLayout()
        self.move_combo = QComboBox()
        self.move_combo.setEditable(True)
        self.move_combo.lineEdit().setPlaceholderText("Search move to add…")
        for _mn in sorted(_pool.keys()):
            self.move_combo.addItem(_mn)
        self.move_combo.setMinimumWidth(230)
        add_row.addWidget(self.move_combo)
        btn_add_move = QPushButton("＋ Learn")
        btn_add_move.setObjectName("green")
        btn_add_move.clicked.connect(self._add_move)
        add_row.addWidget(btn_add_move)
        btn_rem_move = QPushButton("✕ Forget")
        btn_rem_move.clicked.connect(self._remove_move)
        add_row.addWidget(btn_rem_move)
        add_row.addStretch()
        moves_lay.addLayout(add_row)
        cl.addWidget(moves_box)

        # Description
        if pdb.get("description"):
            desc_box = QGroupBox("Pokédex Entry")
            desc_lay = QVBoxLayout(desc_box)
            desc_lbl = QLabel(pdb["description"])
            desc_lbl.setWordWrap(True)
            desc_lbl.setStyleSheet("color: #ccc; font-style: italic;")
            desc_lay.addWidget(desc_lbl)
            cl.addWidget(desc_box)

        # Buttons
        btn_row = QHBoxLayout()
        btn_save = QPushButton("💾  Save Changes")
        btn_save.setObjectName("green")
        btn_save.clicked.connect(self._save_changes)
        btn_row.addWidget(btn_save)
        btn_close = QPushButton("Close")
        btn_close.setObjectName("blue")
        btn_close.clicked.connect(self.accept)
        btn_row.addWidget(btn_close)
        lay.addLayout(btn_row)

    def _save_changes(self):
        p = self.pokemon
        p["hp_current"] = self.hp_bar.getCurrent()
        p["hp_max"] = self.hp_bar.getMaximum()
        p["will_current"] = self.will_bar.getCurrent()
        p["will_max"] = self.will_bar.getMaximum()
        if "attributes" not in p:
            p["attributes"] = {}
        for stat, sp in self.stat_spins.items():
            p["attributes"][stat] = sp.value()
        if "skills" not in p:
            p["skills"] = {}
        for skill, sp in self.poke_skill_spins.items():
            p["skills"][skill] = sp.value()
        if "social" not in p:
            p["social"] = {}
        for soc, sp in self.soc_spins.items():
            p["social"][soc] = sp.value()
        p["happiness"] = self.sp_happy.value()
        p["loyalty"] = self.sp_loyal.value()
        p["battles"] = self.sp_battles.value()
        p["victories"] = self.sp_victories.value()
        p["learned_moves"] = [
            self.learned_list.item(i).data(Qt.UserRole)
            for i in range(self.learned_list.count())
        ]
        QMessageBox.information(self, "Saved", "Pokémon data updated!")

    def _add_move(self):
        mn = self.move_combo.currentText().strip()
        if not mn:
            return
        for i in range(self.learned_list.count()):
            if self.learned_list.item(i).data(Qt.UserRole) == mn:
                return
        md = self._move_pool.get(mn, {"name": mn, "type": "Normal", "rank": "—"})
        tc = TYPE_COLORS.get(md["type"], "#999")
        item = QListWidgetItem(f"{md['type']:8}  {mn}  [{md['rank']}]")
        item.setData(Qt.UserRole, mn)
        item.setForeground(QColor("white"))
        item.setBackground(QColor(tc).darker(220))
        self.learned_list.addItem(item)

    def _remove_move(self):
        row = self.learned_list.currentRow()
        if row >= 0:
            self.learned_list.takeItem(row)


class AddPokemonDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Add Pokémon to Party")
        self.setMinimumSize(500, 450)
        self.setStyleSheet(APP_STYLE)
        self.selected_species = None
        self._setup_ui()

    def _setup_ui(self):
        lay = QVBoxLayout(self)
        lay.setContentsMargins(16, 16, 16, 16)

        lay.addWidget(QLabel("Search Pokémon:"))
        self.search = QLineEdit()
        self.search.setPlaceholderText("Type Pokémon name...")
        self.search.textChanged.connect(self._filter)
        lay.addWidget(self.search)

        self.list_widget = QListWidget()
        self.list_widget.itemClicked.connect(self._on_select)
        self._all_names = sorted(POKEMON_DB.keys())
        self.list_widget.addItems(self._all_names)
        lay.addWidget(self.list_widget, 1)

        info_box = QGroupBox("Preview")
        info_lay = QGridLayout(info_box)

        # Preview sprite (column 0, spans 4 rows)
        self.prev_sprite = SpriteLabel(0, ["Normal"], size=100, sprite_type="small")
        info_lay.addWidget(self.prev_sprite, 0, 0, 4, 1, Qt.AlignCenter)

        self.prev_type = QLabel("—")
        self.prev_rank = QLabel("—")
        self.prev_hp = QLabel("—")
        self.prev_abil = QLabel("—")
        info_lay.addWidget(QLabel("Type:"), 0, 1)
        info_lay.addWidget(self.prev_type, 0, 2)
        info_lay.addWidget(QLabel("Rank:"), 1, 1)
        info_lay.addWidget(self.prev_rank, 1, 2)
        info_lay.addWidget(QLabel("Base HP:"), 2, 1)
        info_lay.addWidget(self.prev_hp, 2, 2)
        info_lay.addWidget(QLabel("Abilities:"), 3, 1)
        info_lay.addWidget(self.prev_abil, 3, 2)
        lay.addWidget(info_box)

        lay.addWidget(QLabel("Nickname (optional):"))
        self.e_nickname = QLineEdit()
        self.e_nickname.setPlaceholderText("Leave empty to use species name")
        lay.addWidget(self.e_nickname)

        btn_row = QHBoxLayout()
        self.btn_add = QPushButton("Add to Party")
        self.btn_add.setObjectName("green")
        self.btn_add.clicked.connect(self.accept)
        self.btn_add.setEnabled(False)
        btn_row.addWidget(self.btn_add)
        btn_cancel = QPushButton("Cancel")
        btn_cancel.setObjectName("blue")
        btn_cancel.clicked.connect(self.reject)
        btn_row.addWidget(btn_cancel)
        lay.addLayout(btn_row)

    def _filter(self, text):
        self.list_widget.clear()
        matches = [n for n in self._all_names if text.lower() in n.lower()]
        self.list_widget.addItems(matches)

    def _on_select(self, item):
        name = item.text()
        self.selected_species = name
        pdb = POKEMON_DB.get(name, {})
        types = pdb.get("types", ["Normal"])
        num = pdb.get("number", 0)

        # Swap out old sprite widget with new one
        old = self.prev_sprite
        self.prev_sprite = SpriteLabel(num, types, size=100, sprite_type="small")
        info_lay = old.parent().layout()
        if info_lay:
            info_lay.replaceWidget(old, self.prev_sprite)
            old.deleteLater()

        self.prev_type.setText(" / ".join(types))
        self.prev_rank.setText(pdb.get("suggested_rank", "?"))
        self.prev_hp.setText(str(pdb.get("base_hp", "?")))
        self.prev_abil.setText(", ".join(pdb.get("abilities", ["?"])))
        self.btn_add.setEnabled(True)

    def get_result(self):
        if not self.selected_species:
            return None
        species = self.selected_species
        pdb = POKEMON_DB.get(species, {})
        nickname = self.e_nickname.text().strip() or species
        base_hp = pdb.get("base_hp", 4)
        insight = pdb.get("insight", 1)
        abilities = pdb.get("abilities", ["—"])
        return {
            "species": species,
            "nickname": nickname,
            "rank": pdb.get("suggested_rank", "Starter"),
            "ability": abilities[0] if abilities else "—",
            "hp_current": base_hp + pdb.get("vitality", 1),
            "hp_max": base_hp + pdb.get("vitality", 1),
            "will_current": insight + 2,
            "will_max": insight + 2,
            "held_item": "None",
            "status": "Healthy",
            "happiness": 2,
            "loyalty": 2,
            "battles": 0,
            "victories": 0,
            "attributes": {
                "Strength": pdb.get("strength", 1),
                "Dexterity": pdb.get("dexterity", 1),
                "Vitality": pdb.get("vitality", 1),
                "Special": pdb.get("special", 1),
                "Insight": pdb.get("insight", 1),
            },
            "skills": {},
            "social": {"Tough": 1, "Cool": 1, "Beauty": 1, "Clever": 1, "Cute": 1},
            "learned_moves": [],
        }


class PokemonCard(QFrame):
    remove_requested = pyqtSignal(int)
    view_requested = pyqtSignal(int)

    def __init__(self, index, pokemon, parent=None):
        super().__init__(parent)
        self.index = index
        self.pokemon = pokemon
        self.setObjectName("card")
        self.setFixedHeight(130)
        self.setCursor(Qt.PointingHandCursor)
        self._setup_ui()

    def _setup_ui(self):
        lay = QHBoxLayout(self)
        lay.setContentsMargins(12, 8, 12, 8)
        lay.setSpacing(12)

        # Sprite (async, fallback to colored placeholder)
        species = self.pokemon.get("species", "")
        pdb = POKEMON_DB.get(species, {})
        types = pdb.get("types", ["Normal"])
        num = pdb.get("number", 0)

        sprite = SpriteLabel(num, types, size=80, sprite_type="small")
        lay.addWidget(sprite)

        # Info
        info = QVBoxLayout()
        info.setSpacing(3)

        name_row = QHBoxLayout()
        nickname = self.pokemon.get("nickname", species)
        name_lbl = QLabel(nickname)
        name_lbl.setStyleSheet("color: white; font-size: 16px; font-weight: bold;")
        name_row.addWidget(name_lbl)
        if nickname != species:
            sp_lbl = QLabel(f"({species})")
            sp_lbl.setStyleSheet("color: #aaa; font-size: 11px;")
            name_row.addWidget(sp_lbl)
        name_row.addStretch()
        info.addLayout(name_row)

        type_row = QHBoxLayout()
        for t in types:
            type_row.addWidget(TypeBadge(t))
        rank_color = RANK_COLORS.get(self.pokemon.get("rank", "Starter"), "#fff")
        rank_lbl = QLabel(self.pokemon.get("rank", "Starter"))
        rank_lbl.setStyleSheet(f"color: {rank_color}; font-weight: bold; font-size: 11px; padding: 2px 8px; border: 1px solid {rank_color}; border-radius: 4px;")
        type_row.addWidget(rank_lbl)
        type_row.addStretch()
        info.addLayout(type_row)

        # HP bar
        hp_row = QHBoxLayout()
        hp_lbl = QLabel("HP:")
        hp_lbl.setStyleSheet("color: #e63946; font-weight: bold; font-size: 11px;")
        hp_lbl.setFixedWidth(25)
        hp_row.addWidget(hp_lbl)
        hp_cur = self.pokemon.get("hp_current", 4)
        hp_max = self.pokemon.get("hp_max", 4)
        hp_bar = QProgressBar()
        hp_bar.setMinimum(0)
        hp_bar.setMaximum(hp_max)
        hp_bar.setValue(hp_cur)
        hp_bar.setTextVisible(False)
        hp_bar.setFixedHeight(12)
        pct = hp_cur / max(1, hp_max)
        bar_color = "#78C850" if pct > 0.5 else "#F08030" if pct > 0.25 else "#e63946"
        hp_bar.setStyleSheet(f"QProgressBar {{background:#0f3460; border-radius:6px;}} QProgressBar::chunk {{background:{bar_color}; border-radius:6px;}}")
        hp_row.addWidget(hp_bar, 1)
        hp_val = QLabel(f"{hp_cur}/{hp_max}")
        hp_val.setStyleSheet("color: white; font-size: 11px;")
        hp_row.addWidget(hp_val)
        info.addLayout(hp_row)

        # Ability
        abil_lbl = QLabel(f"Ability: {self.pokemon.get('ability', '—')}")
        abil_lbl.setStyleSheet("color: #aaa; font-size: 11px;")
        info.addWidget(abil_lbl)

        lay.addLayout(info, 1)

        # Buttons
        btn_col = QVBoxLayout()
        btn_view = QPushButton("📋 View")
        btn_view.setObjectName("blue")
        btn_view.setObjectName("small")
        btn_view.setFixedWidth(75)
        btn_view.clicked.connect(lambda: self.view_requested.emit(self.index))
        btn_col.addWidget(btn_view)
        btn_remove = QPushButton("✕ Remove")
        btn_remove.setFixedWidth(75)
        btn_remove.setStyleSheet("background: #4a0000; color: #ff6666; border: 1px solid #800000; padding: 4px 8px; border-radius: 4px; font-size: 11px;")
        btn_remove.clicked.connect(lambda: self.remove_requested.emit(self.index))
        btn_col.addWidget(btn_remove)
        btn_col.addStretch()
        lay.addLayout(btn_col)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.view_requested.emit(self.index)


class PartyTab(QWidget):
    def __init__(self, data, parent=None):
        super().__init__(parent)
        self.data = data
        self._setup_ui()
        self._refresh_party()

    def _setup_ui(self):
        lay = QVBoxLayout(self)
        lay.setContentsMargins(12, 12, 12, 12)
        lay.setSpacing(10)

        hdr = QHBoxLayout()
        title = QLabel("Pokémon Party")
        title.setObjectName("title")
        hdr.addWidget(title)
        hdr.addStretch()
        count_lbl = QLabel("(max 6 Pokémon)")
        count_lbl.setStyleSheet("color: #aaa; font-size: 12px;")
        hdr.addWidget(count_lbl)
        lay.addLayout(hdr)

        btn_row = QHBoxLayout()
        btn_add = QPushButton("＋ Add Pokémon")
        btn_add.setObjectName("green")
        btn_add.clicked.connect(self._add_pokemon)
        btn_row.addWidget(btn_add)
        btn_row.addStretch()
        lay.addLayout(btn_row)

        self.party_container = QWidget()
        self.party_layout = QVBoxLayout(self.party_container)
        self.party_layout.setContentsMargins(0, 0, 0, 0)
        self.party_layout.setSpacing(8)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(self.party_container)
        lay.addWidget(scroll)

    def _refresh_party(self):
        while self.party_layout.count():
            item = self.party_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        party = self.data.get("party", [])
        for i, pokemon in enumerate(party):
            card = PokemonCard(i, pokemon)
            card.remove_requested.connect(self._remove_pokemon)
            card.view_requested.connect(self._view_pokemon)
            self.party_layout.addWidget(card)

        if len(party) < 6:
            empty_slots = 6 - len(party)
            for _ in range(empty_slots):
                slot = QFrame()
                slot.setObjectName("card")
                slot.setFixedHeight(130)
                slot_lay = QHBoxLayout(slot)
                empty_lbl = QLabel("Empty Slot — Click '+' to add a Pokémon")
                empty_lbl.setAlignment(Qt.AlignCenter)
                empty_lbl.setStyleSheet("color: #555; font-size: 13px; font-style: italic;")
                slot_lay.addWidget(empty_lbl)
                self.party_layout.addWidget(slot)

        self.party_layout.addStretch()

    def _add_pokemon(self):
        if len(self.data.get("party", [])) >= 6:
            QMessageBox.warning(self, "Party Full", "You can only carry up to 6 Pokémon!")
            return
        dlg = AddPokemonDialog(self)
        if dlg.exec_() == QDialog.Accepted:
            result = dlg.get_result()
            if result:
                if "party" not in self.data:
                    self.data["party"] = []
                self.data["party"].append(result)
                save_data(self.data)
                self._refresh_party()

    def _remove_pokemon(self, index):
        party = self.data.get("party", [])
        if 0 <= index < len(party):
            name = party[index].get("nickname", party[index].get("species", "Pokémon"))
            reply = QMessageBox.question(self, "Remove Pokémon",
                                         f"Remove {name} from your party?",
                                         QMessageBox.Yes | QMessageBox.No)
            if reply == QMessageBox.Yes:
                party.pop(index)
                save_data(self.data)
                self._refresh_party()

    def _view_pokemon(self, index):
        party = self.data.get("party", [])
        if 0 <= index < len(party):
            dlg = PokemonDetailDialog(party[index], self)
            dlg.exec_()
            save_data(self.data)
            self._refresh_party()


class BagTab(QWidget):
    def __init__(self, data, parent=None):
        super().__init__(parent)
        self.data = data
        self._setup_ui()
        self._load_from_data()

    def _setup_ui(self):
        lay = QVBoxLayout(self)
        lay.setContentsMargins(12, 12, 12, 12)
        lay.setSpacing(10)

        title = QLabel("Bag & Inventory")
        title.setObjectName("title")
        title.setAlignment(Qt.AlignCenter)
        lay.addWidget(title)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.verticalScrollBar().setSingleStep(20)
        content = QWidget()
        scroll.setWidget(content)
        cl = QVBoxLayout(content)
        cl.setSpacing(12)
        lay.addWidget(scroll)

        # Potions Pocket (special)
        potion_box = QGroupBox("🧪 Potions Pocket (usable in battle)")
        potion_lay = QGridLayout(potion_box)
        self.potion_spins = {}
        for i, (name, max_uses) in enumerate([("Potion", 4), ("Super Potion", 4), ("Hyper Potion", 4)]):
            potion_lay.addWidget(QLabel(f"{name}:"), i, 0)
            qty_sp = QSpinBox()
            qty_sp.setRange(0, 99)
            qty_sp.setFixedWidth(65)
            self.potion_spins[name] = qty_sp
            potion_lay.addWidget(QLabel("Qty:"), i, 1)
            potion_lay.addWidget(qty_sp, i, 2)
            uses_sp = QSpinBox()
            uses_sp.setRange(0, max_uses)
            uses_sp.setFixedWidth(65)
            uses_sp.setPrefix("Uses:")
            self.potion_spins[name + "_uses"] = uses_sp
            potion_lay.addWidget(uses_sp, i, 3)
        cl.addWidget(potion_box)

        # Dynamic pocket sections
        self.pocket_lists = {}
        pocket_icons = {
            "Trainer Gear": "🎒", "Travel Items": "🚲", "Protection": "🛡️",
            "Potions": "💊", "Heals": "💉", "Berries": "🍇",
            "Herbal Medicine": "🌿", "Revives": "✨", "Energetic Drinks": "🥤",
            "Pokéballs": "⚾", "Food": "🍖", "Vitamins": "💊",
            "Grooming": "✂️", "Evolutionary Stones": "💎", "Held Items": "💍",
        }
        for category in ITEMS_DB:
            if category == "Potions":
                continue
            box = QGroupBox(f"{pocket_icons.get(category, '📦')} {category}")
            box_lay = QVBoxLayout(box)

            # Current items list
            item_list = QListWidget()
            item_list.setVerticalScrollMode(QAbstractItemView.ScrollPerPixel)
            self.pocket_lists[category] = item_list
            box_lay.addWidget(item_list)

            # Add item row
            add_row = QHBoxLayout()
            combo = QComboBox()
            combo.setEditable(True)
            combo.addItem("— select item —")
            combo.addItems(ITEMS_DB.get(category, []))
            combo.setMinimumWidth(200)
            add_row.addWidget(combo)
            qty = QSpinBox()
            qty.setRange(1, 99)
            qty.setValue(1)
            qty.setFixedWidth(65)
            qty.setPrefix("x")
            add_row.addWidget(qty)
            btn_add = QPushButton("＋ Add")
            btn_add.setObjectName("green")
            btn_add.clicked.connect(lambda _, cat=category, c=combo, q=qty, lst=item_list: self._add_item(cat, c, q, lst))
            add_row.addWidget(btn_add)
            btn_remove = QPushButton("✕ Remove")
            btn_remove.clicked.connect(lambda _, cat=category, lst=item_list: self._remove_item(cat, lst))
            add_row.addWidget(btn_remove)
            add_row.addStretch()
            box_lay.addLayout(add_row)
            cl.addWidget(box)

        btn_save = QPushButton("💾  Save Bag")
        btn_save.setObjectName("green")
        btn_save.clicked.connect(self._save)
        cl.addWidget(btn_save)

    def _load_from_data(self):
        bag = self.data.get("bag", {})
        # Potions
        potions = bag.get("Potions", {})
        for name in ["Potion", "Super Potion", "Hyper Potion"]:
            entry = potions.get(name, {"qty": 0, "uses": 0})
            if isinstance(entry, dict):
                self.potion_spins[name].setValue(entry.get("qty", 0))
                self.potion_spins[name + "_uses"].setValue(entry.get("uses", 0))
            else:
                self.potion_spins[name].setValue(int(entry))

        # Other pockets
        for category, lst in self.pocket_lists.items():
            lst.clear()
            items = bag.get(category, {})
            if isinstance(items, dict):
                for item_name, qty in items.items():
                    lst.addItem(f"{item_name} x{qty}")
            elif isinstance(items, list):
                for item in items:
                    lst.addItem(str(item))

    def _add_item(self, category, combo, qty_spin, lst):
        name = combo.currentText().strip()
        if not name or name == "— select item —":
            QMessageBox.warning(self, "No Item", "Please select or type an item name.")
            return
        qty = qty_spin.value()
        bag = self.data.setdefault("bag", {})
        pocket = bag.setdefault(category, {})
        if isinstance(pocket, dict):
            current = pocket.get(name, 0)
            pocket[name] = current + qty
        lst.clear()
        for item_name, q in pocket.items():
            lst.addItem(f"{item_name} x{q}")

    def _remove_item(self, category, lst):
        selected = lst.currentItem()
        if not selected:
            QMessageBox.information(self, "No Selection", "Select an item to remove.")
            return
        text = selected.text()
        item_name = text.rsplit(" x", 1)[0]
        bag = self.data.get("bag", {})
        pocket = bag.get(category, {})
        if isinstance(pocket, dict) and item_name in pocket:
            del pocket[item_name]
        lst.clear()
        for n, q in pocket.items():
            lst.addItem(f"{n} x{q}")

    def _save(self):
        bag = self.data.setdefault("bag", {})
        potions = bag.setdefault("Potions", {})
        for name in ["Potion", "Super Potion", "Hyper Potion"]:
            potions[name] = {
                "qty": self.potion_spins[name].value(),
                "uses": self.potion_spins[name + "_uses"].value()
            }
        save_data(self.data)
        QMessageBox.information(self, "Saved", "Bag saved!")


class DiceTab(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._results = []
        self._setup_ui()

    def _setup_ui(self):
        lay = QVBoxLayout(self)
        lay.setContentsMargins(20, 20, 20, 20)
        lay.setSpacing(15)

        title = QLabel("Dice Roller")
        title.setObjectName("title")
        title.setAlignment(Qt.AlignCenter)
        lay.addWidget(title)

        rule = QLabel("Pokerole uses D6 dice. A result of 4, 5, or 6 counts as a SUCCESS.")
        rule.setAlignment(Qt.AlignCenter)
        rule.setStyleSheet("color: #a0c4ff; font-size: 13px; font-style: italic;")
        rule.setWordWrap(True)
        lay.addWidget(rule)

        frm = QFrame()
        frm.setObjectName("card")
        frm_lay = QVBoxLayout(frm)
        frm_lay.setContentsMargins(24, 24, 24, 24)
        frm_lay.setSpacing(16)

        dice_row = QHBoxLayout()
        dice_row.addStretch()
        lbl_n = QLabel("Number of dice:")
        lbl_n.setStyleSheet("font-size: 15px; font-weight: bold;")
        dice_row.addWidget(lbl_n)
        self.sp_dice = QSpinBox()
        self.sp_dice.setRange(1, 20)
        self.sp_dice.setValue(3)
        self.sp_dice.setFixedSize(80, 40)
        self.sp_dice.setStyleSheet("font-size: 18px; font-weight: bold;")
        dice_row.addWidget(self.sp_dice)
        dice_row.addStretch()
        frm_lay.addLayout(dice_row)

        btn_roll = QPushButton("🎲  ROLL THE DICE!")
        btn_roll.setMinimumHeight(55)
        btn_roll.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #e63946, stop:1 #c1121f);
                color: white; font-size: 20px; font-weight: bold;
                border-radius: 10px; letter-spacing: 2px;
            }
            QPushButton:hover { background: #c1121f; }
            QPushButton:pressed { background: #9d0208; }
        """)
        btn_roll.clicked.connect(self._roll)
        frm_lay.addWidget(btn_roll)

        self.dice_display = QWidget()
        self.dice_display_lay = QHBoxLayout(self.dice_display)
        self.dice_display_lay.setAlignment(Qt.AlignCenter)
        self.dice_display_lay.setSpacing(10)
        frm_lay.addWidget(self.dice_display)

        self.lbl_result = QLabel("")
        self.lbl_result.setAlignment(Qt.AlignCenter)
        self.lbl_result.setStyleSheet("font-size: 28px; font-weight: bold; color: white;")
        frm_lay.addWidget(self.lbl_result)

        self.lbl_successes = QLabel("")
        self.lbl_successes.setAlignment(Qt.AlignCenter)
        self.lbl_successes.setStyleSheet("font-size: 18px; font-weight: bold;")
        frm_lay.addWidget(self.lbl_successes)

        self.lbl_difficulty = QLabel("")
        self.lbl_difficulty.setAlignment(Qt.AlignCenter)
        self.lbl_difficulty.setStyleSheet("font-size: 14px; color: #a0c4ff;")
        frm_lay.addWidget(self.lbl_difficulty)

        lay.addWidget(frm)

        # Difficulty reference
        diff_box = QGroupBox("Difficulty Reference")
        diff_lay = QGridLayout(diff_box)
        difficulties = [
            ("1 success", "Troublesome", "#78C850"),
            ("2 successes", "Challenging", "#F8D030"),
            ("3 successes", "Hard", "#F08030"),
            ("4 successes", "Insane", "#e63946"),
            ("5+ successes", "Almost Impossible", "#9C27B0"),
        ]
        for i, (req, name, color) in enumerate(difficulties):
            req_lbl = QLabel(req)
            req_lbl.setStyleSheet(f"color: {color}; font-weight: bold; font-size: 12px;")
            req_lbl.setAlignment(Qt.AlignCenter)
            diff_lay.addWidget(req_lbl, 0, i)
            name_lbl = QLabel(name)
            name_lbl.setStyleSheet(f"color: {color}; font-size: 11px;")
            name_lbl.setAlignment(Qt.AlignCenter)
            name_lbl.setWordWrap(True)
            diff_lay.addWidget(name_lbl, 1, i)
        lay.addWidget(diff_box)

        # History
        hist_box = QGroupBox("Roll History")
        hist_lay = QVBoxLayout(hist_box)
        self.history_list = QListWidget()
        self.history_list.setMaximumHeight(150)
        hist_lay.addWidget(self.history_list)
        btn_clear = QPushButton("Clear History")
        btn_clear.setObjectName("blue")
        btn_clear.clicked.connect(self.history_list.clear)
        hist_lay.addWidget(btn_clear)
        lay.addWidget(hist_box)

        lay.addStretch()

    def _roll(self):
        n = self.sp_dice.value()
        results = [random.randint(1, 6) for _ in range(n)]
        self._results = results
        successes = sum(1 for r in results if r >= 4)

        # Clear dice display
        while self.dice_display_lay.count():
            item = self.dice_display_lay.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        # Draw dice
        dice_faces = {1: "⚀", 2: "⚁", 3: "⚂", 4: "⚃", 5: "⚄", 6: "⚅"}
        for r in results:
            die = QLabel(dice_faces.get(r, str(r)))
            is_success = r >= 4
            die.setStyleSheet(f"""
                font-size: 42px;
                color: {'#78C850' if is_success else '#e63946'};
                background: {'#1a3a1a' if is_success else '#3a1a1a'};
                border: 2px solid {'#78C850' if is_success else '#e63946'};
                border-radius: 8px;
                padding: 4px;
                min-width: 50px;
                min-height: 50px;
            """)
            die.setAlignment(Qt.AlignCenter)
            die.setToolTip(f"Rolled {r} — {'SUCCESS' if is_success else 'fail'}")
            self.dice_display_lay.addWidget(die)

        self.lbl_result.setText(f"Rolled: {', '.join(str(r) for r in results)}")

        if successes == 0:
            suc_color = "#e63946"
            suc_text = "0 Successes — CRITICAL FAILURE!"
        elif successes == 1:
            suc_color = "#78C850"
            suc_text = f"✅ {successes} Success — Troublesome task cleared"
        elif successes == 2:
            suc_color = "#F8D030"
            suc_text = f"✅✅ {successes} Successes — Challenging task cleared"
        elif successes == 3:
            suc_color = "#F08030"
            suc_text = f"✅✅✅ {successes} Successes — Hard task cleared!"
        elif successes == 4:
            suc_color = "#9C27B0"
            suc_text = f"✅✅✅✅ {successes} Successes — Insane task cleared!!"
        else:
            suc_color = "#FFD700"
            suc_text = f"✅×{successes} — ALMOST IMPOSSIBLE cleared!!!"

        self.lbl_successes.setText(suc_text)
        self.lbl_successes.setStyleSheet(f"font-size: 16px; font-weight: bold; color: {suc_color};")

        if successes == 0 and n >= 3:
            self.lbl_difficulty.setText("⚠️ Less than 3 successes required for a Hard task — something bad may happen!")
        else:
            self.lbl_difficulty.setText("")

        hist_entry = f"🎲 {n}d6 → [{', '.join(str(r) for r in results)}] = {successes} success{'es' if successes != 1 else ''}"
        self.history_list.insertItem(0, hist_entry)
        if self.history_list.count() > 20:
            self.history_list.takeItem(20)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.data = load_data()
        self.setWindowTitle("Pokérole Trainer Dashboard")
        self.setMinimumSize(900, 700)
        self.resize(1050, 780)
        self.setStyleSheet(APP_STYLE)
        self._setup_ui()

    def _setup_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        main_lay = QVBoxLayout(central)
        main_lay.setContentsMargins(8, 8, 8, 8)
        main_lay.setSpacing(0)

        # Top banner
        banner = QFrame()
        banner.setStyleSheet("background: qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #e63946,stop:0.5 #533483,stop:1 #0f3460); border-radius: 8px 8px 0 0;")
        banner.setFixedHeight(48)
        banner_lay = QHBoxLayout(banner)
        banner_lay.setContentsMargins(16, 4, 16, 4)
        pokeball_lbl = QLabel("⬤")
        pokeball_lbl.setStyleSheet(
            "color: white; font-size: 28px; background: #e63946; border-radius: 14px;"
            "min-width:28px; max-width:28px; min-height:28px; max-height:28px;"
            "padding:0; margin-right:6px;"
        )
        pokeball_lbl.setAlignment(Qt.AlignCenter)
        banner_lay.addWidget(pokeball_lbl)
        banner_title = QLabel("Pokérole Trainer Dashboard")
        banner_title.setStyleSheet("color: white; font-size: 18px; font-weight: bold; letter-spacing: 1px;")
        banner_lay.addWidget(banner_title)
        banner_lay.addStretch()
        deco = QLabel("★  Pokémon Role Playing Game  ★")
        deco.setStyleSheet("color: rgba(255,220,100,0.85); font-size: 11px; font-style: italic;")
        banner_lay.addWidget(deco)
        banner_lay.addSpacing(12)
        version = QLabel("Pokerole 2.0")
        version.setStyleSheet("color: rgba(255,255,255,0.55); font-size: 11px;")
        banner_lay.addWidget(version)
        main_lay.addWidget(banner)

        # Tabs
        self.tabs = QTabWidget()
        self.tabs.setTabPosition(QTabWidget.North)

        self.trainer_tab = TrainerTab(self.data)
        self.tabs.addTab(self.trainer_tab, "🧑  Trainer")

        self.party_tab = PartyTab(self.data)
        self.tabs.addTab(self.party_tab, "🔴  Party")

        self.bag_tab = BagTab(self.data)
        self.tabs.addTab(self.bag_tab, "🎒  Bag")

        self.dice_tab = DiceTab()
        self.tabs.addTab(self.dice_tab, "🎲  Dice")

        main_lay.addWidget(self.tabs)

        # Status bar
        self.statusBar().setStyleSheet("background: #0f3460; color: #a0c4ff; font-size: 11px;")
        self.statusBar().showMessage("Ready — Pokérole Trainer Dashboard v1.0")

    def closeEvent(self, event):
        # Auto-save on close
        self.trainer_tab._save()
        self.bag_tab._save()
        event.accept()


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Pokerole Trainer Dashboard")
    app.setOrganizationName("Pokerole")
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
