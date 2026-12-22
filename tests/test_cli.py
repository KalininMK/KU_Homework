"""Проверка файлового интерфейса и XML."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree as element_tree

ROOT = Path(__file__).resolve().parents[1]


def run_cli(*args):
    """Вызвать приложение с путями и получить вывод процесса."""
    return subprocess.run(
        [sys.executable, "-X", "utf8", ROOT / "main.py", *args],
        capture_output=True, encoding="utf-8",
    )


class CliTests(unittest.TestCase):
    """Проверка интерфейса в изолированном каталоге."""

    def setUp(self):
        """Создать пути с пробелами и кириллицей."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.source = Path(folder.name) / "мой файл.conf"
        self.output = Path(folder.name) / "итог.xml"

    def test_xml(self):
        """Проверить имена, UTF-8, порядок и экранирование."""
        text = "(def a 0O17); {a. q(А & Б < 10). {q().}.}"
        self.source.write_text(text, encoding="utf-8-sig")
        proc = run_cli("--input", self.source, "--output", self.output)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        root = element_tree.parse(self.output).getroot()
        self.assertEqual(root.tag, "config")
        self.assertEqual(root[0].get("name"), "a")
        self.assertEqual(root[1][0].text, "15")
        self.assertEqual(root[1][1].text, "А & Б < 10")
        self.assertEqual(root[1][2][0].tag, "string")

    def test_preserve_output(self):
        """При ошибке ранее сохранённый результат остаётся целым."""
        self.output.write_bytes(b"old")
        for sample in ("{0o7}", "wrong", "q(\x00)", "$sqrt $- 1 2$$"):
            self.source.write_text(sample, encoding="utf-8")
            proc = run_cli("-i", self.source, "-o", self.output)
            self.assertEqual(proc.returncode, 1)
            self.assertIn("Ошибка", proc.stderr)
            self.assertEqual(self.output.read_bytes(), b"old")

    def test_paths_and_options(self):
        """Проверить отсутствующие файлы, ключи и совпадающие пути."""
        self.assertEqual(run_cli().returncode, 2)
        proc = run_cli("-i", self.source, "-o", self.output)
        self.assertEqual(proc.returncode, 1)
        self.source.write_bytes(b"0o7")
        proc = run_cli("-i", self.source, "-o", self.source)
        self.assertEqual(proc.returncode, 1)
        self.assertEqual(self.source.read_bytes(), b"0o7")
