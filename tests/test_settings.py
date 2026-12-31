"""Settings and translations."""
import re

from app.core.i18n import ORDER, Translator
from app.core.settings import Settings
from tests.helpers import FolderTestCase


class SettingsTests(FolderTestCase):
    def test_defaults_and_persistence(self):
        settings = Settings(self.folder)
        self.assertEqual(settings["language"], "en")
        settings["language"] = "pl"
        settings.save()
        self.assertEqual(Settings(self.folder)["language"], "pl")

    def test_locales_are_complete(self):
        languages = Translator().languages
        self.assertEqual(list(languages), ORDER)
        for code, texts in languages.items():
            self.assertEqual(texts.keys(), languages["en"].keys(), code)

    def test_locales_keep_placeholders(self):
        """{n}, {title} and others must not get lost in a translation."""
        languages = Translator().languages
        for code, texts in languages.items():
            for key, text in texts.items():
                self.assertEqual(sorted(re.findall(r"{\w+}", text)),
                                 sorted(re.findall(r"{\w+}", languages["en"][key])), (code, key))
