import tempfile
import unittest
from pathlib import Path

from jeb.bank import search, storage
from jeb.core import JebError


class BankSearchTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name) / "bank"
        storage.initialize(self.root, "Probna baza pretrage")
        storage.save_record(
            self.root,
            {
                "kind": "source",
                "title": "Aleksandar probni izvor",
                "data": {
                    "source_type": "document",
                    "creator": "Probni autor",
                    "translator": None,
                    "edition": "Probno izdanje",
                    "url": None,
                    "accessed_at": None,
                    "limitations": "Samo sintetički test.",
                },
                "visibility": "private",
                "processing_state": "inbox",
            },
            "test",
            "tool",
            "Dodaj probni izvor",
            "svjet vrjeme covik razumit",
        )

    def tearDown(self):
        self.temp.cleanup()

    def test_search_returns_exact_current_revision_and_match_fields(self):
        result = search.search(self.root, "svjet")
        self.assertEqual(len(result["results"]), 1)
        self.assertIn("body", result["results"][0]["matches"])
        self.assertEqual(result["approvals_created"], 0)

    def test_search_is_casefolded_and_blank_is_rejected(self):
        self.assertEqual(len(search.search(self.root, "ALEKSANDAR")["results"]), 1)
        with self.assertRaises(JebError):
            search.search(self.root, " ")

    def test_search_ignores_dict_repr_handles_quotes_folds_diacritics_and_validates_bounds(self):
        storage.save_record(
            self.root,
            {
                "kind": "source",
                "title": 'Đakovo "c\u030citat"',
                "data": {
                    "source_type": "document",
                    "creator": "Probni autor",
                    "translator": None,
                    "edition": "Drugo izdanje",
                    "url": None,
                    "accessed_at": None,
                    "limitations": 'He said "don\'t" leave',
                },
                "visibility": "private",
                "processing_state": "inbox",
            },
            "test",
            "tool",
            "Dodaj testni zapis",
        )
        for non_value in ("source_type", "limitations", "None", "{'", "translator"):
            with self.subTest(non_value=non_value):
                self.assertEqual(search.search(self.root, non_value)["results"], [])

        self.assertEqual(len(search.search(self.root, "don't")["results"]), 1)
        self.assertEqual(len(search.search(self.root, "sinteticki")["results"]), 1)
        self.assertEqual(len(search.search(self.root, "SINTETIC\u030cKI")["results"]), 1)
        self.assertEqual(len(search.search(self.root, "dakovo")["results"]), 1)
        self.assertEqual(len(search.search(self.root, "citat")["results"]), 1)
        self.assertEqual(len(search.search(self.root, "probni", limit=1)["results"]), 1)

        for bad in (None, 123, "a" * 501):
            with self.subTest(bad=bad), self.assertRaises(JebError):
                search.search(self.root, bad)  # type: ignore[arg-type]
        for bad_limit in (0, 501, True):
            with self.subTest(bad_limit=bad_limit), self.assertRaises(JebError):
                search.search(self.root, "svjet", limit=bad_limit)  # type: ignore[arg-type]


if __name__ == "__main__":
    unittest.main()
