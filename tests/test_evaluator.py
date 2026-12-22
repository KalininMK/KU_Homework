"""Тесты трансляции констант и составных значений."""

import unittest

from src.evaluator import translate


class EvaluationTests(unittest.TestCase):
    """Сопоставление конфигураций с вычисленными значениями."""

    def test_constants(self):
        """Ссылки на числа, строки и массивы сохраняют тип."""
        source = (
            "(def count 0O10); (def text q(данные %)); "
            "(def items {text. $+ count 1$.}); {items. {}.}"
        )
        self.assertEqual(
            translate(source)[-1], (None, [["данные %", 9], []])
        )

    def test_nested_expressions(self):
        """Проверить порядок операндов и обе формы sqrt."""
        source = "(def a 0o11); $- $* $sqrt a$ 4$ $+ 2 3$$"
        self.assertEqual(translate(source), [("a", 9), (None, 7)])
        self.assertAlmostEqual(translate("$sqrt(2)$")[0][1], 2 ** 0.5)

    def test_values(self):
        """Поддержать ноль, пустую строку и отрицательную разность."""
        source = "{q(). 0o0. $- 2 5$. $sqrt 0$.}"
        self.assertEqual(translate(source), [(None, ["", 0, -3, 0])])

    def test_semantic_errors(self):
        """Неверные ссылки, типы и корни дают диагностику с позицией."""
        for source in (
            "x", "(def a a);", "(def a 0o1); (def a 0o2);",
            "$sqrt $- 0 1$$", "$+ q(а) 1$", "$* {} 1$",
        ):
            with self.subTest(source=source):
                with self.assertRaisesRegex(ValueError, "строка .*столбец"):
                    translate(source)
