"""Сквозные проверки bash-скрипта, файлов и XML."""

import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from xml.etree import ElementTree as Et

PROJECT = Path(__file__).resolve().parents[1]


class CliTests(unittest.TestCase):
    """Запускает программу из отдельного рабочего каталога."""

    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.cwd = Path(directory.name)
        self.result = self.cwd / "result.xml"

    def run_cli(self, *args):
        return subprocess.run(
            [str(PROJECT / "run.sh"), *args], cwd=self.cwd, text=True,
            capture_output=True, env=dict(os.environ, PYTHON=sys.executable),
            timeout=10,
        )

    def convert(self, path):
        return self.run_cli("--input", path, "--output", self.result)

    def test_examples(self):
        expected = {
            "server": {"Host": "localhost", "Limits/Timeout": ".5"},
            "greenhouse": {
                "Zone1/Temperature": "23.50", "Zone1/Humidity": "65.0",
                "Zone2/Temperature": "23.50", "Zone2/Humidity": "65.0",
            },
            "game": {"Title": "Ключ & дверь <I>", "Sound/Volume": ".75",
                     "Inventory": ""},
        }
        for name, fields in expected.items():
            with self.subTest(name=name):
                path = PROJECT / "examples" / f"{name}.conf"
                process = self.convert(path)
                self.assertEqual(process.returncode, 0, process.stderr)
                root = Et.parse(self.result).getroot()
                self.assertEqual(root.tag, "config")
                for key, value in fields.items():
                    self.assertEqual(root.findtext(key), value)

    def test_failure_preserves_output(self):
        self.result.write_bytes(b"previous")
        for source, message in [
            (b"begin\n A := ; end", "строка 2, столбец 7"),
            (b"$Missing$", "неизвестная константа"),
            (b"[[a\x00b]]", "недопустимый символ XML"),
            (b"\xff", "Ошибка"),
        ]:
            with self.subTest(source=source):
                (self.cwd / "in.conf").write_bytes(source)
                process = self.convert("in.conf")
                self.assertNotEqual(process.returncode, 0)
                self.assertIn(message, process.stderr)
                self.assertEqual(self.result.read_bytes(), b"previous")

    def test_missing_input_and_output(self):
        for args in [(), ("--input", "in.conf"), ("--output", "result.xml")]:
            with self.subTest(args=args):
                self.assertNotEqual(self.run_cli(*args).returncode, 0)
        self.assertNotEqual(self.convert("absent.conf").returncode, 0)
        self.assertFalse(self.result.exists())

    def test_output_directory_missing(self):
        process = self.run_cli(
            "--input", PROJECT / "examples/server.conf",
            "--output", "absent/result.xml",
        )
        self.assertNotEqual(process.returncode, 0)
        self.assertIn("Ошибка", process.stderr)
