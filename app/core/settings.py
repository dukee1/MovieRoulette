"""Language, volume, confetti and the TMDB key."""
from app.core.storage import load_json, save_json

DEFAULTS = {"language": "en", "level": 0.5, "muted": False, "confetti": True,
            "tmdb_key": ""}


class Settings:
    def __init__(self, folder):
        self.path = folder / "settings.json"
        saved = load_json(self.path, {})
        self.data = {**DEFAULTS, **(saved if isinstance(saved, dict) else {})}

    def __getitem__(self, key):
        return self.data[key]

    def __setitem__(self, key, value):
        self.data[key] = value

    def save(self):
        save_json(self.path, self.data)
