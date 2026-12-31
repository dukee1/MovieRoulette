"""Shared by the tests."""
import tempfile
import unittest
from pathlib import Path


class FolderTestCase(unittest.TestCase):
    """Gives every test its own empty data folder."""

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.folder = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()
