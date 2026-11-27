"""Проверки конструкций варианта 7 и их вложенности."""

from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from language import ConfigError, translate


class LanguageTests(unittest.TestCase):
    """Проверяет значения, область имён и ошибки грамматики."""

    def test_scalar_values(self):
        for source, expected in [
            (".5", ".5"), ("001.2300", "001.2300"), ("[[]]", ""),
            ("[[текст\n$A$ {{!--x--}}]]", "текст\n$A$ {{!--x--}}"),
            ("begin end", {}),
        ]:
            with self.subTest(source=source):
                self.assertEqual(translate(source), expected)

    def test_bindings_and_comments(self):
        source = """
        _A1 := .25; {{!-- first
        comment --}} B := $_A1$;
        C := begin Num := $B$; Text := [[abc]]; end;
        begin {{!-- second --}} Nested := begin _C := $C$; end; end
        """
        expected = {"Nested": {"_C": {"Num": ".25", "Text": "abc"}}}
        self.assertEqual(translate(source), expected)

    def test_field_with_constant_name(self):
        source = "A := [[first]]; begin A := [[second]]; B := $A$; end"
        self.assertEqual(translate(source), {"A": "second", "B": "first"})

    def test_invalid_syntax(self):
        for source in [
            "", "A := .0;", "1", "2.", "-1.0", "1.0e3", "[[missing",
            "{{!-- missing", "a := .5; $a$", "Я := .5; .1", "begin",
            "begin A := .5 end", "A = .5; $A$", "$ A $", ".5 .6",
        ]:
            with self.subTest(source=source):
                with self.assertRaisesRegex(ConfigError, "синтаксическая"):
                    translate(source)

    def test_invalid_bindings(self):
        for source, message in [
            ("$A$", "неизвестная константа A"),
            ("A := $B$; B := .2; $A$", "неизвестная константа B"),
            ("A := .2; A := .3; $A$", "повторное имя A"),
            ("begin A := .2; A := .3; end", "повторное имя A"),
            ("begin A := .2; B := $A$; end", "неизвестная константа A"),
        ]:
            with self.subTest(source=source):
                with self.assertRaisesRegex(ConfigError, message):
                    translate(source)
