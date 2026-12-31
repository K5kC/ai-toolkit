# /// script
# requires-python = ">=3.9"
# dependencies = []
# ///
"""Tests: uv run test_memory.py"""

import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from memory import TOOLS, Memory


class MemoryTest(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.file = Path(self.folder.name) / "memory.db"
        self.memory = Memory(self.file)

    def facts(self, person, *question, **more):
        return [n["fact"] for n in self.memory.recall(person, *question, **more)]

    def test_new_beats_old_and_survives_a_restart(self):
        self.memory.remember("anna", "City", "Berlin")
        self.memory.remember("anna", " city ", "Hamburg")
        self.memory = Memory(self.file)
        self.assertEqual(self.facts("anna", "Which city?"), ["Hamburg"])

    def test_people_are_kept_apart(self):
        self.memory.remember("ben", "food", "Loves nut cake")
        self.assertEqual(self.facts("anna", "food"), [])
        answer = self.memory.run_tool("anna", "recall", {"question": "food", "person": "ben"})
        self.assertEqual(answer, "Nothing noted.")
        self.assertNotIn("person", str([t["input_schema"] for t in TOOLS]))

    def test_only_what_fits_best_first(self):
        self.memory.remember("anna", "food", "Can't eat nuts")
        self.memory.remember("anna", "sport", "Plays chess after good food")
        self.assertEqual(self.facts("anna", "food?"), ["Can't eat nuts", "Plays chess after good food"])
        self.assertEqual(self.facts("anna", "food?", limit=1), ["Can't eat nuts"])
        self.assertEqual(self.facts("anna", "What time is it?"), [])

    def test_forget(self):
        for person in ("anna", "ben"):
            self.memory.remember(person, "food", "Cake")
            self.memory.remember(person, "city", "Berlin")
        self.assertEqual(self.memory.forget("anna", "Food"), 1)
        self.assertEqual(self.memory.forget("anna"), 1)
        self.assertEqual(len(self.memory.everything("ben")), 2)

    def test_secrets_and_bad_calls_are_refused(self):
        for fact in ("4111 1111 1111 1111", "My password is hunter2", "", "x" * 301):
            with self.assertRaises(ValueError):
                self.memory.remember("anna", "note", fact)
        self.memory.remember("anna", "order", "Order 1234567890123 is late")
        self.assertIn("Not done", self.memory.run_tool("anna", "remember", {"topic": "a"}))

    def test_odd_text_is_only_text(self):
        self.memory.remember("a'; DROP TABLE notes; --", "x", "it's fine")
        self.assertEqual(self.facts("a'; DROP TABLE notes; --", "x"), ["it's fine"])

    def test_many_at_once(self):
        with ThreadPoolExecutor(8) as pool:
            list(pool.map(lambda i: self.memory.remember("anna", f"t{i}", "fact"), range(60)))
        self.assertEqual(len(self.memory.everything("anna")), 60)


if __name__ == "__main__":
    unittest.main()
