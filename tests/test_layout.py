"""Проверка комплекта файлов в распакованном проекте."""

import unittest
from pathlib import Path


class LayoutTests(unittest.TestCase):
    """Проверка структуры репозитория."""

    def test_required_files(self):
        """Обнаружить пропуск скрытых файлов при ручной загрузке."""
        root = Path(__file__).resolve().parents[1]
        for name in (
            ".gitignore", "run.sh", "README.md", "requirements.txt",
            "src/config.lark", "src/parser.py", "tests/test_parser.py",
        ):
            with self.subTest(name=name):
                self.assertTrue((root / name).is_file(), name)
