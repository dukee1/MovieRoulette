"""Translations from the locales folder. A missing text falls back to English."""
import json

from app.paths import LOCALES

# English, Ukrainian, then by native name: Latin script first, Cyrillic after it
ORDER = ["en", "uk", "cs", "de", "pl", "kk", "tg"]


class Translator:
    def __init__(self, language="en"):
        self.languages = {}
        for code in ORDER:
            try:
                self.languages[code] = json.loads(
                    (LOCALES / f"{code}.json").read_text(encoding="utf-8-sig"))
            except (OSError, ValueError) as error:
                if code == "en":
                    raise
                print(f"locales/{code}.json: {error}")
        self.language = language if language in self.languages else "en"

    def __call__(self, key, **values):
        text = self.languages[self.language].get(key) or self.languages["en"].get(key, key)
        for name, value in values.items():
            text = text.replace("{" + name + "}", str(value))
        return text
