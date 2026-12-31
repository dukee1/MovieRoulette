"""Reading lists from files."""
import json

from app.core import importer
from tests.helpers import FolderTestCase


class ImporterTests(FolderTestCase):
    def test_import_formats(self):
        csv = self.folder / "w.csv"
        csv.write_text('Date,Name,Year,Letterboxd URI\n2025-01-01,"Paris, Texas",1984,https://boxd.it/x\n',
                       encoding="utf-8")
        self.assertEqual(importer.load_file(csv)[0],
                         {"title": "Paris, Texas", "year": 1984, "url": "https://boxd.it/x"})
        data = self.folder / "w.json"
        data.write_text(json.dumps(["A", {"title": "B", "year": "2001"}]), encoding="utf-8")
        self.assertEqual(importer.load_file(data), [{"title": "A"}, {"title": "B", "year": 2001}])
        self.assertEqual(importer.parse_lines("X (2014)\n\n Y "),
                         [{"title": "X", "year": 2014}, {"title": "Y"}])
        data.write_text('{"a": 1}', encoding="utf-8")
        with self.assertRaises(ValueError):
            importer.load_file(data)
