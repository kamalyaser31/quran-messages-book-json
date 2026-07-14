import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).parent


def load_converter():
    script_path = ROOT / "scripts" / "convert_book_to_json.py"
    spec = importlib.util.spec_from_file_location(script_path.stem, script_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class ExtractionCleanupTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.converter = load_converter()
        cls.messages = cls.load_json("data/messages.json")
        cls.report = cls.load_json("data/messages_verification.json")

    @classmethod
    def load_json(cls, relative_path: str):
        return json.loads((ROOT / relative_path).read_text(encoding="utf-8-sig"))

    def test_known_full_line_annotations_are_removed(self):
        pages = [
            (page, f"قبل\n{annotation}\nبعد")
            for page, annotation in enumerate(
                sorted(self.converter.EXTRACTION_ANNOTATIONS), start=1
            )
        ]

        cleaned_pages, removed = self.converter.clean_extraction_annotations(pages)

        self.assertTrue(all(text == "قبل\nبعد" for _, text in cleaned_pages))
        self.assertEqual(len(removed), len(self.converter.EXTRACTION_ANNOTATIONS))

    def test_annotation_text_inside_author_line_is_preserved(self):
        page_text = "قال المؤلف: No description available. ليست عبارة مستقلة."

        cleaned_pages, removed = self.converter.clean_extraction_annotations(
            [(1, page_text)]
        )

        self.assertEqual(cleaned_pages, [(1, page_text)])
        self.assertEqual(removed, [])

    def test_final_messages_preserve_schema_and_exclude_annotations(self):
        self.assertEqual(len(self.messages), 173)
        self.assertEqual([entry["id"] for entry in self.messages], list(range(1, 174)))
        self.assertTrue(
            all(
                set(entry) == {"id", "verse", "reflection", "reference"}
                for entry in self.messages
            )
        )
        self.assertEqual(
            self.converter.remaining_extraction_annotations(self.messages), []
        )

    def test_verification_reports_all_source_annotations(self):
        self.assertTrue(self.report["verification_passed"])
        self.assertEqual(len(self.report["removed_extraction_annotations"]), 11)
        self.assertEqual(self.report["forbidden_annotations_remaining"], [])

    def test_full_rebuild_matches_canonical_file_byte_for_byte(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            output = Path(temporary_directory)
            rebuilt_imlaei = output / "messages.imlaei.json"
            rebuilt_messages = output / "messages.json"
            rebuilt_report = output / "messages_verification.json"
            subprocess.run(
                [
                    sys.executable,
                    "scripts/convert_book_to_json.py",
                    "book/messages.md",
                    "data/quran_imlaei.json",
                    rebuilt_imlaei,
                    rebuilt_report,
                ],
                cwd=ROOT,
                check=True,
                capture_output=True,
            )
            subprocess.run(
                [
                    sys.executable,
                    "scripts/convert_quran_to_uthmani.py",
                    rebuilt_imlaei,
                    "data/quran_imlaei.json",
                    "data/quran_uthmani.json",
                    rebuilt_messages,
                ],
                cwd=ROOT,
                check=True,
                capture_output=True,
            )

            self.assertEqual(
                rebuilt_messages.read_bytes(),
                (ROOT / "data/messages.json").read_bytes(),
            )
            self.assertEqual(
                rebuilt_report.read_bytes(),
                (ROOT / "data/messages_verification.json").read_bytes(),
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
