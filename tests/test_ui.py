"""Interface logic that needs no window."""
import unittest

from app.ui.switch import Switch
from app.ui.textbox import TextBox
from app.ui.wheel import block_color


class InterfaceTests(unittest.TestCase):
    def test_wheel_neighbours_have_different_colors(self):
        for blocks in range(2, 13):
            colors = [block_color(i, blocks) for i in range(blocks)]
            for i in range(blocks):
                self.assertNotEqual(colors[i], colors[i - 1], blocks)

    def test_text_selection(self):
        box = TextBox()
        box.set("one two")
        box.select_word(5)
        self.assertEqual(box.selection(), (4, 7))
        box.insert("three")
        self.assertEqual(box.text, "one three")
        box.select_all()
        box.insert("x")
        self.assertEqual((box.text, box.cursor), ("x", 1))
        box.masked = True
        box.select_all()
        self.assertFalse(box.copy())

    def test_switch_moves_gradually(self):
        switch = Switch(None)
        switch.update(True, 0.05)
        self.assertTrue(0 < switch.position < 1)
        switch.update(True, 1)
        self.assertEqual(switch.position, 1)
        switch.update(False, 1)
        self.assertEqual(switch.position, 0)
