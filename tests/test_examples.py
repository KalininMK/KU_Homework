"""Полные примеры из двух предметных областей."""

import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree as element_tree

from src.__main__ import convert

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


class ExampleTests(unittest.TestCase):
    """Проверить структуру XML и результаты вычислений."""

    def render(self, name):
        """Прочитать XML после преобразования примера."""
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / "config.xml"
            convert(EXAMPLES / name, output)
            return element_tree.parse(output).getroot()

    def test_server(self):
        """Сервер использует порты 80 и 81."""
        root = self.render("server.conf")
        self.assertEqual(root[0].findtext("string"), "localhost")
        self.assertEqual(root[1].findtext("number"), "80")
        self.assertEqual(root[2].get("name"), "ports")
        ports = root.findall("./constant/array/number")
        self.assertEqual([port.text for port in ports], ["80", "81"])

    def test_greenhouse(self):
        """Проверить площадь, длину стороны и вложенный массив."""
        root = self.render("greenhouse.conf")
        self.assertEqual(root[0].findtext("number"), "100")
        self.assertEqual(root[1].findtext("number"), "10")
        beds = root.find("./constant[@name='beds']/array")
        self.assertEqual(beds.findtext("string"), "Томаты & зелень")
        values = beds.findall("array/number")
        self.assertEqual([item.text for item in values], ["8", "22"])
