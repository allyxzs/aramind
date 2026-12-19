"""Limites de documentos e histórico local, sem rede e sem API."""
import sys
import tempfile
import types
import unittest
from pathlib import Path

# Stubs: os testes de limite não precisam de PyMuPDF/python-docx reais.
sys.modules.setdefault("fitz", types.ModuleType("fitz"))
docx_stub = types.ModuleType("docx")
docx_stub.Document = object
sys.modules.setdefault("docx", docx_stub)
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from aramind import documents, storage  # noqa: E402


class DocumentLimitsTest(unittest.TestCase):
    def test_unsupported_extension_rejected(self):
        with self.assertRaises(documents.DocumentReadError):
            documents.extract_text("material.exe", b"abc")

    def test_oversized_file_rejected(self):
        with self.assertRaises(documents.DocumentReadError):
            documents.extract_text("material.txt", b"a" * (documents.MAX_FILE_BYTES + 1))

    def test_empty_text_rejected(self):
        with self.assertRaises(documents.DocumentReadError):
            documents.extract_text("material.txt", b"   \n  ")

    def test_non_utf8_rejected(self):
        with self.assertRaises(documents.DocumentReadError):
            documents.extract_text("material.txt", b"\xff\xfe\x00bad")

    def test_too_many_chars_rejected(self):
        with self.assertRaises(documents.DocumentReadError):
            documents.extract_text("material.md", ("a" * (documents.MAX_TEXT_CHARS + 1)).encode())

    def test_plain_text_roundtrip_trims_lines(self):
        self.assertEqual(documents.extract_text("notas.txt", "linha um  \nlinha dois\n".encode()), "linha um\nlinha dois")


class StorageTest(unittest.TestCase):
    def test_history_roundtrip_search_and_clear(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "history.sqlite3"
            storage.initialize(path=db)
            storage.save_entry("resumo", "Fotossíntese", "fonte", "saída", "modelo", path=db)
            storage.save_entry("quiz", "Geometria", "fonte", "outra", "modelo", path=db)
            self.assertEqual(len(storage.list_entries(path=db)), 2)
            found = storage.list_entries(search="foto", path=db)
            self.assertEqual(len(found), 1)
            self.assertEqual(found[0]["title"], "Fotossíntese")
            storage.clear_history(path=db)
            self.assertEqual(storage.list_entries(path=db), [])

    def test_title_is_capped(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "history.sqlite3"
            storage.initialize(path=db)
            storage.save_entry("resumo", "x" * 500, "f", "o", "m", path=db)
            self.assertEqual(len(storage.list_entries(path=db)[0]["title"]), 140)


if __name__ == "__main__":
    unittest.main()
