"""Контроль синтаксиса варианта 8."""

import unittest

from src.parser import parse


class ParserTests(unittest.TestCase):
    """Проверка токенов, вложенности и диагностики."""

    def test_definitions_and_comment(self):
        """Комментарий заканчивается на границе строки."""
        tree = parse("% пример\n(def a_2 0O17); % ещё\nq(100% & текст)")
        self.assertEqual(len(tree.children), 2)
        self.assertEqual(tree.children[0].data, "definition")

    def test_nested_arrays(self):
        """Внутренний массив сам является элементом."""
        tree = parse("{ 0o7. { q(а.б). {}. }. }")
        self.assertEqual(tree.children[0].data, "array")

    def test_expressions(self):
        """Доллары ограничивают каждую вложенную операцию."""
        tree = parse("$+ $- 0o7 1$ $* 2 $sqrt(0o20)$$$")
        self.assertEqual(tree.children[0].data, "binary")

    def test_invalid_input(self):
        """Повреждённые конструкции должны указывать позицию."""
        samples = (
            "", "% только комментарий", "0o8", "0O", "23", "0o17x",
            "(defx 0o2);", "$sqrtx$",
            "q(нет конца", "{0o1}", "{0o1..}", "{0o2. ", "(def A 0o1);",
            "(def _x 0o1);", "(def x 0o1)", "(def n 3);", "$/ 1 2$",
            "$+ 1$", "$* 1 2", "$sqrt 1 2$", "$+ 0o8 1$", "q(a) !",
        )
        for sample in samples:
            with self.subTest(sample=sample):
                with self.assertRaisesRegex(ValueError, "строка .*столбец"):
                    parse(sample)
