"""List, history and saving."""
from unittest import mock

from app.core.library import Library, make_movie
from tests.helpers import FolderTestCase


class LibraryTests(FolderTestCase):
    def test_merge_keeps_different_years_and_fills_missing_data(self):
        library = Library(self.folder)
        library.add([make_movie("Beautiful Boy", 2010), make_movie("Coco")])
        added = library.add([make_movie("Beautiful Boy", 2018), make_movie("coco", 2017)])
        self.assertEqual(added, 1)
        self.assertEqual(Library(self.folder).movies[1]["year"], 2017)

    def test_remove_and_restore(self):
        library = Library(self.folder)
        library.add([make_movie("A"), make_movie("B")])
        library.remove(0)
        self.assertEqual([m["title"] for m in Library(self.folder).movies], ["B"])
        library.restore(0)
        self.assertEqual(len(library.movies), 2)

    def test_clear_history_and_purge(self):
        library = Library(self.folder)
        library.add([make_movie("A"), make_movie("B")])
        library.remember(library.movies[0])
        library.remove(1)
        library.clear_history()
        library.purge(0)
        saved = Library(self.folder)
        self.assertEqual((saved.history, saved.deleted, len(saved.movies)), ([], [], 1))

    def test_failed_save_is_kept_for_retry(self):
        library = Library(self.folder)
        with mock.patch("app.core.library.save_json", side_effect=PermissionError("locked")):
            library.add([make_movie("A")])
        self.assertTrue(library.unsaved)
        library.save()
        self.assertFalse(library.unsaved)
        self.assertEqual(len(Library(self.folder).movies), 1)
