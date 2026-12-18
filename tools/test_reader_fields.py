"""Run with python3 -m unittest discover -s tools."""
import unittest

import check


class ReaderFields(unittest.TestCase):
    def setUp(self):
        check.errors.clear()
        self.addCleanup(check.errors.clear)
        self.label = {"he": "טקסט", "en": "Text"}

    def test_either_visual_mode(self):
        check.check_visual("test", {"textOnly": True})
        check.check_visual("test", {"image": {"src": "assets/images/example.jpg"}})
        self.assertEqual(check.errors, [])

    def test_missing_or_ambiguous_visual(self):
        for obj in [{}, {"textOnly": False}, {"textOnly": 1}, {"image": {}},
                    {"textOnly": True, "image": None},
                    {"image": {"src": "example.jpg"}, "textOnly": True}]:
            with self.subTest(card=obj):
                check.errors.clear()
                check.check_visual("test", obj)
                self.assertTrue(check.errors)

    def test_optional_fields(self):
        for kind in ("news", "ai", "driver", "catalyst"):
            check.check_reader_fields("test", {}, kind)
            check.check_reader_fields("test", {"detailQuestion": self.label, "facts": [self.label]}, kind)
        check.check_reader_fields("test", {"availability": self.label, "examplePrompt": self.label}, "ai")
        self.assertEqual(check.errors, [])

    def test_reject_empty_unsafe_or_misplaced_fields(self):
        for obj, kind in [
            ({"detailQuestion": self.label, "facts": []}, "news"),
            ({"availability": self.label}, "driver"),
            ({"examplePrompt": self.label}, "news"),
            ({"examplePrompt": {"en": "Only English"}}, "ai"),
            ({"availability": {"en": " ", "he": "עוד"}}, "ai"),
            ({"examplePrompt": {"en": "<a>", "he": "עוד"}}, "ai"),
        ]:
            with self.subTest(card=obj):
                check.errors.clear()
                check.check_reader_fields("test", obj, kind)
                self.assertTrue(check.errors)
